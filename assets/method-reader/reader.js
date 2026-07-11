const data = JSON.parse(document.getElementById("paper-data").textContent);
const $ = (selector, root=document) => root.querySelector(selector);
const list = value => Array.isArray(value) ? value : [value].filter(Boolean);
const esc = value => String(value ?? "").replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"})[char]);
const valueHtml = value => {
  if (Array.isArray(value)) return value.map(esc).join("；");
  if (value && typeof value === "object") return Object.entries(value).map(([key,item]) => `<strong>${esc(key)}：</strong>${valueHtml(item)}`).join("<br>");
  return esc(value);
};
const evidenceHtml = evidence => list(evidence).map(item => `<div class="evidence">证据：${esc(item.locator)}${item.note ? ` · ${esc(item.note)}` : ""}${item.source_type && item.source_type !== "paper" ? ` · ${esc(item.source_type)}` : ""}</div>`).join("");
const section = (id,title,body) => `<section class="section" id="${id}"><h2>${title}</h2>${body}</section>`;

document.title = `${data.paper?.title || "论文"}｜方法阅读器`;
$("#paper-title").textContent = data.paper?.title || "论文方法阅读器";
$("#paper-meta").textContent = [data.paper?.authors, data.paper?.venue, data.paper?.year].filter(Boolean).join(" · ");

const coordinates = Object.entries(data.task_coordinates || {}).map(([key,value]) => `<div class="card"><div class="label">${esc(key)}</div><div>${valueHtml(value)}</div></div>`).join("");
const preview = Object.entries(data.abstract_preview || {}).map(([key,value]) => `<div class="card"><div class="label">${esc(key)}</div><div>${valueHtml(value)}</div></div>`).join("");
const chain = list(data.intro_chain).map((node,index) => `<div class="chain-item"><div class="chain-index">${index+1}</div><div class="card"><div class="label">${esc(node.type || "因果节点")}</div><div>${esc(node.statement)}</div>${evidenceHtml(node.evidence)}</div></div>`).join("");
const modules = list(data.method_graph?.modules).map((module,index) => `<details class="module" ${index === 0 ? "open" : ""}><summary>${index+1}. ${esc(module.name)}</summary><div class="module-body"><div class="why"><strong>为什么需要：</strong>${esc(module.need)}<br><strong>对应问题：</strong>${esc(module.problem)}</div><p><strong>作者的思考：</strong>${esc(module.author_idea)}</p><div class="grid"><div class="card"><div class="label">输入</div>${valueHtml(module.input)}</div><div class="card"><div class="label">内部处理</div>${valueHtml(module.process)}</div><div class="card"><div class="label">输出</div>${valueHtml(module.output)}</div><div class="card"><div class="label">交给下一步</div>${valueHtml(module.next)}</div></div><div class="tabs"><button class="tab active" data-tab="formal">正式解释</button><button class="tab" data-tab="plain">通俗解释</button><button class="tab" data-tab="example">具体示例</button></div><div class="tab-panel active" data-panel="formal">${valueHtml(module.formal || module.process)}</div><div class="tab-panel" data-panel="plain">${valueHtml(module.plain || module.why_effective)}</div><div class="tab-panel" data-panel="example">${valueHtml(module.example || "该模块未构造独立示例。")}</div><p><strong>为什么可能有效：</strong>${esc(module.why_effective)}</p><p><strong>整体作用：</strong>${esc(module.role)}</p>${module.uncertainty ? `<div class="notice">不确定性：${esc(module.uncertainty)}</div>` : ""}${evidenceHtml(module.evidence)}</div></details>`).join("");
const formulas = list(data.formulas).map(formula => `<div class="formula"><h3>${esc(formula.name || formula.id)}</h3><div class="equation">${esc(formula.expression || "")}</div><p><strong>为什么出现：</strong>${esc(formula.why_here)}</p><p><strong>变量来源：</strong><br>${valueHtml(formula.variables)}</p><p><strong>计算与后续作用：</strong>${valueHtml(formula.process)} → ${valueHtml(formula.next)}</p>${list(formula.examples).map(example => `<div class="notice"><strong>辅助示例</strong><br>${valueHtml(example.steps || example.explanation)}<br><small>${esc(example.disclaimer || "")}</small></div>`).join("")}${evidenceHtml(formula.evidence)}</div>`).join("");
const flowSteps = list(data.sample_flow?.steps).map((step,index) => `<div class="flow-step"><div class="label">步骤 ${index+1}${step.name ? ` · ${esc(step.name)}` : ""}</div><div>${esc(step.action || step)}</div>${step.result ? `<div><strong>得到：</strong>${esc(step.result)}</div>` : ""}${step.why ? `<div><strong>为什么需要：</strong>${esc(step.why)}</div>` : ""}</div>`).join("");
const uncertainties = list(data.uncertainties).map(item => `<div class="notice"><strong>${esc(item.title || item.type || "不确定项")}</strong><br>${esc(item.description || item.statement || item)}${evidenceHtml(item.evidence)}</div>`).join("");
const related = list(data.related_reading).map(item => `<div class="reading"><h3><a href="${esc(item.url)}">${esc(item.title)}</a> <small>(${esc(item.year)})</small></h3><p>${esc(item.what)}</p><p><strong>为什么相关：</strong>${esc(item.relation)}<br><strong>主要不同：</strong>${esc(item.difference)}</p></div>`).join("");
const parts = [
  ["coordinates","任务坐标",`<div class="grid">${coordinates}</div>`],
  ["abstract","摘要预览",`<div class="grid">${preview}</div>`],
  ["intro","问题因果链",`<div class="chain">${chain}</div>`],
  ["method","方法拆解",modules],
  ["formula","公式与例子",formulas || `<p class="muted">没有需要单独展开的公式。</p>`],
  ["flow","具体样本流程",`<div class="notice">${esc(data.sample_flow?.disclaimer || "")}</div><div class="flow">${flowSteps}</div>`],
  ["uncertainty","原文疑点",uncertainties || `<p class="muted">未记录重要疑点。</p>`],
  ["reading","相关阅读",`<div class="card">${related || `<p class="muted">尚未检索相关论文。</p>`}</div>`]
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
