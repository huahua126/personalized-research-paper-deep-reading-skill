const data = JSON.parse(document.getElementById("paper-data").textContent);
const $ = (selector, root = document) => root.querySelector(selector);
const list = value => Array.isArray(value) ? value : [value].filter(Boolean);
const esc = value => String(value ?? "").replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"})[char]);
const hasValue = value => value !== undefined && value !== null && value !== "" && (!Array.isArray(value) || value.length > 0);
const statusLabels = {explicit:"论文明确说明", not_stated:"论文未说明", not_applicable:"不适用"};
const stageNames = {
  task_coordinates:"任务坐标",
  abstract_preview:"摘要初步理解",
  intro_chain:"Introduction 问题链",
  method_graph:"整体方法",
  formulas:"关键公式",
  sample_flow:"具体样本流程",
  uncertainties:"不确定项"
};
const stageStatusLabels = {
  completed:"已根据原文完成",
  not_stated:"论文未明确说明",
  unresolved:"当前系统未能确认",
  not_applicable:"该项不适用"
};
const statusOf = (owner, field, legacyField) => {
  const value = owner?.[field];
  if (value && typeof value === "object" && !Array.isArray(value) && value.status) return value.status;
  return owner?.[legacyField || `${field}_status`];
};
const statusHtml = (label, status) => status ? `<span class="status status-${esc(status)}">${esc(label)}：${esc(statusLabels[status] || status)}</span>` : "";
const valueHtml = value => {
  if (!hasValue(value)) return "<span class=\"not-stated\">论文未说明。</span>";
  if (Array.isArray(value)) return value.length ? value.map(item => valueHtml(item)).join("；") : "<span class=\"not-stated\">论文未说明。</span>";
  if (value && typeof value === "object") {
    if (value.status) {
      const content = value.value ?? value.content ?? value.description ?? value.text ?? value.statement ?? value.steps;
      const note = value.note ? `<div class="muted">${esc(value.note)}</div>` : "";
      if (value.status === "not_applicable" && !hasValue(content)) return `${statusHtml("状态", value.status)}${note}`;
      if (value.status === "not_stated" && !hasValue(content)) return `${statusHtml("状态", value.status)}<span class="not-stated">论文未说明。</span>${note}`;
      return `${statusHtml("状态", value.status)}${hasValue(content) ? valueHtml(content) : ""}${note}`;
    }
    return Object.entries(value).map(([key, item]) => `<strong>${esc(key)}：</strong>${valueHtml(item)}`).join("<br>");
  }
  return esc(value);
};
const sourceHtml = item => {
  if (!item || typeof item !== "object") return "";
  const entries = [];
  if (item.locator) entries.push({locator:item.locator, note:item.source_note});
  for (const containerName of ["evidence", "sources", "source_locations"]) {
    for (const entry of list(item[containerName])) {
      if (entry && typeof entry === "object" && (entry.locator || entry.url)) entries.push(entry);
    }
  }
  const unique = entries.filter((entry, index, all) => index === all.findIndex(other => (other.locator || other.url) === (entry.locator || entry.url)));
  const locations = unique.map(entry => `<div class="evidence">原文位置：${esc(entry.locator || entry.url)}${entry.note ? ` · ${esc(entry.note)}` : ""}</div>`).join("");
  const missing = list(item.missing_information).filter(Boolean);
  const uncertainty = item.uncertainty ? `<div class="notice">不确定性：${esc(item.uncertainty)}</div>` : "";
  const missingHtml = missing.length ? `<div class="notice">当前未确认：${missing.map(esc).join("；")}</div>` : "";
  return locations || uncertainty || missingHtml ? `<div class="evidence-meta">${locations}${uncertainty}${missingHtml}</div>` : "";
};
const claimHtml = claim => `<div>${valueHtml(claim?.value ?? claim?.statement ?? claim)}</div>${claim && typeof claim === "object" ? sourceHtml(claim) : ""}`;
const section = (id, title, body) => `<section class="section" id="${id}"><h2>${title}</h2>${body}</section>`;

const stageOrder = Object.keys(stageNames);
const stageStatuses = data.stage_status && typeof data.stage_status === "object" ? data.stage_status : {};
const stageStatusCards = stageOrder.map(stageName => {
  const stage = stageStatuses[stageName];
  if (!stage || typeof stage !== "object") {
    return `<div class="card"><div class="label">${esc(stageNames[stageName])}</div><div class="notice">未提供阶段状态。</div></div>`;
  }
  const status = stage.status;
  const note = hasValue(stage.note) ? `<div class="muted">${esc(stage.note)}</div>` : "";
  const locations = list(stage.checked_locations).filter(Boolean);
  const locationsHtml = locations.length ? `<div class="evidence">已核对位置：${locations.map(esc).join("；")}</div>` : "";
  const unresolvedNotice = status === "unresolved" ? `<div class="notice"><strong>当前系统未能从现有原文或解析结果中确认这一内容。</strong><br>这不代表论文一定没有说明，需要重新核对对应页面。</div>` : "";
  return `<div class="card"><div class="label">${esc(stageNames[stageName])}</div><div class="status status-${esc(status || "missing")}">${esc(stageStatusLabels[status] || status || "未提供状态")}</div>${note}${locationsHtml}${unresolvedNotice}</div>`;
}).join("");

document.title = `${data.paper?.title || "论文"}｜方法阅读器`;
$("#paper-title").textContent = data.paper?.title || "论文方法阅读器";
$("#paper-meta").textContent = [data.paper?.authors, data.paper?.venue, data.paper?.year].filter(Boolean).join(" · ");

const coordinates = Object.entries(data.task_coordinates || {}).map(([key, claim]) => `<div class="card"><div class="label">${esc(key)}</div>${claimHtml(claim)}</div>`).join("");
const preview = Object.entries(data.abstract_preview || {}).map(([key, claim]) => `<div class="card"><div class="label">${esc(key)}</div>${claimHtml(claim)}</div>`).join("");
const chain = list(data.intro_chain).map((node, index) => `<div class="chain-item"><div class="chain-index">${index + 1}</div><div class="card"><div class="label">${esc(node.type || "因果节点")}</div><div>${valueHtml(node.statement ?? node.value ?? node.description)}</div>${sourceHtml(node)}</div></div>`).join("");
const modules = list(data.method_graph?.modules).map((module, index) => {
  const mainDescription = module.description ?? module.formal ?? module.process ?? module.plain ?? module.summary ?? module.role;
  const reasonStatus = statusOf(module, "reason", "reason_status");
  const effectivenessStatus = statusOf(module, "why_effective", "effectiveness_status");
  return `<details class="module" ${index === 0 ? "open" : ""}><summary>${index + 1}. ${esc(module.name || module.id || "未命名模块")}</summary><div class="module-body"><div class="status-row">${statusHtml("设计原因", reasonStatus)}${statusHtml("有效性解释", effectivenessStatus)}</div><div class="why"><strong>主要说明：</strong>${valueHtml(mainDescription)}<br><strong>整体位置：</strong>${valueHtml(module.position)}<br><strong>为什么需要：</strong>${valueHtml(module.reason ?? module.need)}<br><strong>作者思路：</strong>${valueHtml(module.author_idea)}</div><div class="grid"><div class="card"><div class="label">输入</div>${valueHtml(module.input)}</div><div class="card"><div class="label">内部处理</div>${valueHtml(module.process)}</div><div class="card"><div class="label">输出</div>${valueHtml(module.output)}</div><div class="card"><div class="label">交给下一步</div>${valueHtml(module.next)}</div></div><div class="tabs"><button class="tab active" data-tab="formal">正式解释</button><button class="tab" data-tab="plain">通俗解释</button><button class="tab" data-tab="example">具体示例</button></div><div class="tab-panel active" data-panel="formal">${valueHtml(module.formal ?? mainDescription)}</div><div class="tab-panel" data-panel="plain">${valueHtml(module.plain)}</div><div class="tab-panel" data-panel="example">${valueHtml(module.example || "该模块没有构造独立示例。")}</div><p><strong>为什么可能有效：</strong>${valueHtml(module.why_effective)}</p><p><strong>整体作用：</strong>${valueHtml(module.role)}</p>${sourceHtml(module)}</div></details>`;
}).join("");
const formulas = list(data.formulas).map(formula => `<div class="formula"><h3>${esc(formula.name || formula.id || "公式")}</h3><div class="status-row">${statusHtml("公式设计原因", statusOf(formula, "reason", "reason_status"))}</div><div class="equation">${esc(formula.expression || "")}</div><p><strong>方法位置：</strong>${valueHtml(formula.position)}</p><p><strong>为什么出现：</strong>${valueHtml(formula.why_here)}</p><p><strong>变量来源：</strong><br>${valueHtml(formula.variables)}</p><p><strong>计算、输出与后续：</strong>${valueHtml(formula.process)} → ${valueHtml(formula.output)} → ${valueHtml(formula.next)}</p>${list(formula.examples).map(example => `<div class="notice"><strong>辅助示例</strong><br>${valueHtml(example.steps || example.explanation)}<br><small>${esc(example.disclaimer || "")}</small>${sourceHtml(example)}</div>`).join("")}${sourceHtml(formula)}</div>`).join("");
const flowSteps = list(data.sample_flow?.steps).map((step, index) => `<div class="flow-step"><div class="label">步骤 ${index + 1}${step.name ? ` · ${esc(step.name)}` : ""}</div><div>${valueHtml(step.value || step.action || step.statement || step.description)}</div>${step.result ? `<div><strong>得到：</strong>${valueHtml(step.result)}</div>` : ""}${sourceHtml(step)}</div>`).join("");
const uncertainties = list(data.uncertainties).map(item => `<div class="notice"><strong>${esc(item.title || item.type || "不确定项")}</strong><br>${valueHtml(item.description || item.statement || item)}${item && typeof item === "object" ? sourceHtml(item) : ""}</div>`).join("");
const related = list(data.related_reading).map(item => `<div class="reading"><h3>${item.url ? `<a href="${esc(item.url)}">${esc(item.title)}</a>` : esc(item.title)} <small>(${esc(item.year || "")})</small></h3><p>${esc(item.what || "")}</p><p><strong>为什么相关：</strong>${esc(item.relation || "论文未说明")}${item.difference ? `<br><strong>主要不同：</strong>${esc(item.difference)}` : ""}</p></div>`).join("");
const parts = [
  ["stage-status", "阅读阶段状态", `<div class="grid">${stageStatusCards}</div>`],
  ["coordinates", "任务坐标", coordinates ? `<div class="grid">${coordinates}</div>` : `<p class="muted">当前分析结果未提供任务坐标。</p>`],
  ["abstract", "摘要的通俗理解", preview ? `<div class="grid">${preview}</div>` : `<p class="muted">当前分析结果未提供摘要解释。</p>`],
  ["intro", "Introduction 问题因果链", `<div class="chain">${chain || "<p class=\"muted\">当前分析结果未提供 Introduction 问题链。</p>"}</div>`],
  ["method", "方法拆解", modules || `<p class="muted">当前分析结果未提供可展示的方法模块。</p>`],
  ["formula", "公式与例子", formulas || `<p class="muted">当前分析结果未提供需要单独展开的公式。</p>`],
  ["flow", "具体样本流程", flowSteps ? `<div class="notice">${esc(data.sample_flow?.disclaimer || "")}</div><div class="flow">${flowSteps}</div>` : `<p class="muted">当前分析结果未提供具体样本流程。</p>`],
  ["uncertainty", "论文未说明与不确定项", uncertainties || `<p class="muted">未记录重要疑点。</p>`],
  ["reading", "相关阅读", `<div class="card">${related || `<p class="muted">当前未提供相关阅读。</p>`}</div>`]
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
