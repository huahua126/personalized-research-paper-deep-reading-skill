const data = JSON.parse(document.getElementById("paper-data").textContent);
const $ = (selector, root = document) => root.querySelector(selector);
const list = value => Array.isArray(value) ? value : [value].filter(Boolean);
const esc = value => String(value ?? "").replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"})[char]);
const hasValue = value => value !== undefined && value !== null && value !== "";
const valueHtml = value => {
  if (!hasValue(value)) return "<span class=\"not-stated\">论文未说明。</span>";
  if (Array.isArray(value)) return value.length ? value.map(item => valueHtml(item)).join("；") : "<span class=\"not-stated\">论文未说明。</span>";
  if (value && typeof value === "object") return Object.entries(value).map(([key, item]) => `<strong>${esc(key)}：</strong>${valueHtml(item)}`).join("<br>");
  return esc(value);
};
const typeLabels = {
  direct_statement: "论文明确说明",
  supported_interpretation: "谨慎理解",
  constructed_example: "辅助示例",
  not_stated: "论文未说明",
  external: "外部来源"
};
const statusHtml = (label, status) => status ? `<span class="status status-${esc(status)}">${esc(label)}：${esc(status)}</span>` : "";
const evidenceHtml = item => {
  const type = item?.evidence_type;
  const entries = list(item?.evidence).map(entry => `<div class="evidence">原文位置：${esc(entry.locator || entry.url || "未提供")}${entry.note ? ` · ${esc(entry.note)}` : ""}</div>`).join("");
  const missing = list(item?.missing_information).filter(Boolean);
  return `<div class="evidence-meta"><span class="evidence-type evidence-${esc(type || "unknown")}">${esc(typeLabels[type] || type || "证据类型未标注")}</span>${entries}${item?.uncertainty ? `<div class="notice">不确定性：${esc(item.uncertainty)}</div>` : ""}${missing.length ? `<div class="notice">论文没有说明：${missing.map(esc).join("；")}</div>` : ""}</div>`;
};
const claimHtml = claim => `<div>${valueHtml(claim?.value ?? claim?.statement ?? claim)}</div>${claim && typeof claim === "object" ? evidenceHtml(claim) : ""}`;
const section = (id, title, body) => `<section class="section" id="${id}"><h2>${title}</h2>${body}</section>`;

document.title = `${data.paper?.title || "论文"}｜方法阅读器`;
$("#paper-title").textContent = data.paper?.title || "论文方法阅读器";
$("#paper-meta").textContent = [data.paper?.authors, data.paper?.venue, data.paper?.year].filter(Boolean).join(" · ");

const coordinates = Object.entries(data.task_coordinates || {}).map(([key, claim]) => `<div class="card"><div class="label">${esc(key)}</div>${claimHtml(claim)}</div>`).join("");
const preview = Object.entries(data.abstract_preview || {}).map(([key, claim]) => `<div class="card"><div class="label">${esc(key)}</div>${claimHtml(claim)}</div>`).join("");
const chain = list(data.intro_chain).map((node, index) => `<div class="chain-item"><div class="chain-index">${index + 1}</div><div class="card"><div class="label">${esc(node.type || "因果节点")}</div><div>${valueHtml(node.statement)}</div>${evidenceHtml(node)}</div></div>`).join("");
const modules = list(data.method_graph?.modules).map((module, index) => `<details class="module" ${index === 0 ? "open" : ""}><summary>${index + 1}. ${esc(module.name)}</summary><div class="module-body"><div class="status-row">${statusHtml("设计原因", module.reason_status)}${statusHtml("有效性解释", module.effectiveness_status)}</div><div class="why"><strong>整体位置：</strong>${valueHtml(module.position)}<br><strong>为什么需要：</strong>${valueHtml(module.reason ?? module.need)}<br><strong>作者思路：</strong>${valueHtml(module.author_idea)}</div><div class="grid"><div class="card"><div class="label">输入</div>${valueHtml(module.input)}</div><div class="card"><div class="label">内部处理</div>${valueHtml(module.process)}</div><div class="card"><div class="label">输出</div>${valueHtml(module.output)}</div><div class="card"><div class="label">交给下一步</div>${valueHtml(module.next)}</div></div><div class="tabs"><button class="tab active" data-tab="formal">正式解释</button><button class="tab" data-tab="plain">通俗解释</button><button class="tab" data-tab="example">具体示例</button></div><div class="tab-panel active" data-panel="formal">${valueHtml(module.formal || module.process)}</div><div class="tab-panel" data-panel="plain">${valueHtml(module.plain)}</div><div class="tab-panel" data-panel="example">${valueHtml(module.example || "该模块没有构造独立示例。")}</div><p><strong>为什么可能有效：</strong>${valueHtml(module.why_effective)}</p><p><strong>整体作用：</strong>${valueHtml(module.role)}</p>${evidenceHtml(module)}</div></details>`).join("");
const formulas = list(data.formulas).map(formula => `<div class="formula"><h3>${esc(formula.name || formula.id)}</h3><div class="status-row">${statusHtml("公式设计原因", formula.reason_status)}</div><div class="equation">${esc(formula.expression || "")}</div><p><strong>方法位置：</strong>${valueHtml(formula.position)}</p><p><strong>为什么出现：</strong>${valueHtml(formula.why_here)}</p><p><strong>变量来源：</strong><br>${valueHtml(formula.variables)}</p><p><strong>计算、输出与后续：</strong>${valueHtml(formula.process)} → ${valueHtml(formula.output)} → ${valueHtml(formula.next)}</p>${list(formula.examples).map(example => `<div class="notice"><strong>辅助示例</strong><br>${valueHtml(example.steps || example.explanation)}<br><small>${esc(example.disclaimer || "")}</small>${evidenceHtml(example)}</div>`).join("")}${evidenceHtml(formula)}</div>`).join("");
const flowSteps = list(data.sample_flow?.steps).map((step, index) => `<div class="flow-step"><div class="label">步骤 ${index + 1}${step.name ? ` · ${esc(step.name)}` : ""}</div><div>${valueHtml(step.value || step.action || step.statement)}</div>${step.result ? `<div><strong>得到：</strong>${valueHtml(step.result)}</div>` : ""}${evidenceHtml(step)}</div>`).join("");
const uncertainties = list(data.uncertainties).map(item => `<div class="notice"><strong>${esc(item.title || item.type || "不确定项")}</strong><br>${valueHtml(item.description || item.statement || item)}${item && typeof item === "object" ? evidenceHtml(item) : ""}</div>`).join("");
const related = list(data.related_reading).map(item => `<div class="reading"><h3><a href="${esc(item.url)}">${esc(item.title)}</a> <small>(${esc(item.year)})</small></h3><p>${esc(item.what)}</p><p><strong>为什么相关：</strong>${esc(item.relation)}<br><strong>主要不同：</strong>${esc(item.difference)}</p><span class="evidence-type evidence-external">外部来源</span></div>`).join("");
const parts = [
  ["coordinates", "任务坐标", `<div class="grid">${coordinates}</div>`],
  ["abstract", "摘要的通俗理解", `<div class="grid">${preview}</div>`],
  ["intro", "Introduction 问题因果链", `<div class="chain">${chain || "<p class=\"muted\">论文未提供足够信息形成问题链。</p>"}</div>`],
  ["method", "方法拆解", modules],
  ["formula", "公式与例子", formulas || `<p class="muted">没有需要单独展开的公式，或原文信息不足以安全举例。</p>`],
  ["flow", "具体样本流程", flowSteps ? `<div class="notice">${esc(data.sample_flow?.disclaimer || "")}</div><div class="flow">${flowSteps}</div>` : `<p class="muted">当前原文不足以构造可靠的具体样本流程。</p>`],
  ["uncertainty", "论文未说明与不确定项", uncertainties || `<p class="muted">未记录重要疑点。</p>`],
  ["reading", "相关阅读", `<div class="card">${related || `<p class="muted">仅在用户明确要求后检索。</p>`}</div>`]
];
$("#app").innerHTML = parts.map(part => section(...part)).join("");
$("#nav").innerHTML = parts.map(part => `<a href="#${part[0]}">${part[1]}</a>`).join("");
document.addEventListener("click", event => {
  if (!event.target.matches(".tab")) return;
  const wrapper = event.target.closest(".module-body");
  wrapper.querySelectorAll(".tab").forEach(item => item.classList.remove("active"));
  wrapper.querySelectorAll(".tab-panel").forEach(item => item.classList.remove("active"));
  event.target.classList.add("active");
  wrapper.querySelector(`[data-panel="${event.target.dataset.tab}"]`).classList.add("active");
});
