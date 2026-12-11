"use strict";

const el = id => document.getElementById(id);
const pick = (record, language) => record?.[language] ?? record?.en ?? "";
const words = {
  en: {
    banner: "Taiwan enterprise research", inputs: "Decision inputs", company: "Company", workflow: "Workflow",
    variant: "Evidence scenario", action: "Action date", knowledge: "Knowledge date", language: "Language",
    run: "Assess decision", download: "Download decision brief", working: "Evaluating scoped requirements…",
    done: "Assessment complete", contexts: "Legal contexts and coverage", alternatives: "Alternatives",
    requirements: "Scoped requirements", reporting: "Reporting evidence", sources: "Sources and versions",
    actions: "Preparation actions and evidence gaps", change: "Regulatory change evidence", network: "Business and comparison network",
    pending: "Practitioner review pending", processor: "Processor evidence", finding: "Finding",
    assurance: "Common assurance scope", assuranceEvidenced: "Evidence on file", assuranceRequired: "Evidence required",
    period: "Reporting period", boundary: "Reporting boundary", method: "Measurement method", evidenceType: "Evidence type",
    companyDisclosed: "Company disclosure", analystDerived: "Analyst calculation from disclosed values",
    acquisitionHypothetical: "Hypothetical transaction",
    acquisitionContext: "The selected company supplies issuer context. The proposed transaction and its internal records are fictional.",
    acquisitionInputs: "Transaction and issuer inputs", acquisitionThresholds: "Thresholds by rule",
    acquisitionTiming: "Timing and evidence", acquisitionSource: "Source", acquisitionTrace: "Evaluator trace",
    acquisitionTerms: "Transaction terms", acquisitionInputHash: "Lean input SHA-256", acquisitionBinaryHash: "Lean binary SHA-256",
    acquisitionPublic: "Public evidence", acquisitionAssumed: "Hypothetical", acquisitionMissing: "Missing evidence",
    acquisitionDerived: "Derived from recorded inputs", acquisitionYes: "Yes", acquisitionNo: "No", acquisitionUnknown: "Unresolved",
    acquisitionPeriod: "Period end", acquisitionPrecision: "Reported increment", acquisitionCalculation: "Comparison details",
    acquisitionArticles: "Articles", acquisitionMinimum: "Minimum-side comparison", acquisitionMaximum: "Maximum-side comparison",
  },
  "zh-Hant": {
    banner: "臺灣企業研究", inputs: "決策輸入", company: "公司", workflow: "工作流程",
    variant: "證據情境", action: "行動日期", knowledge: "知悉日期", language: "語言",
    run: "執行評估", download: "下載決策摘要", working: "正在評估範圍內的要求…",
    done: "評估完成", contexts: "法律情境與涵蓋範圍", alternatives: "方案",
    requirements: "範圍內的要求", reporting: "申報證據", sources: "來源與版本",
    actions: "準備工作與證據缺口", change: "法規變動證據", network: "營運與比較法規網絡",
    pending: "待專業審查", processor: "驗證程式證據", finding: "判定",
    assurance: "共同確信範圍", assuranceEvidenced: "已有證據", assuranceRequired: "待補證據",
    period: "報導期間", boundary: "報導邊界", method: "衡量方法", evidenceType: "證據類型",
    companyDisclosed: "公司揭露", analystDerived: "分析者依公司揭露數值計算",
    acquisitionHypothetical: "假設交易",
    acquisitionContext: "所選公司僅提供發行人背景。擬議交易及其內部文件均為假設。",
    acquisitionInputs: "交易與發行人資料", acquisitionThresholds: "各條文的門檻",
    acquisitionTiming: "時序與證據", acquisitionSource: "來源", acquisitionTrace: "評估器追溯資料",
    acquisitionTerms: "交易條件", acquisitionInputHash: "Lean 輸入 SHA-256", acquisitionBinaryHash: "Lean 執行檔 SHA-256",
    acquisitionPublic: "公開證據", acquisitionAssumed: "假設", acquisitionMissing: "缺少證據",
    acquisitionDerived: "依已記錄資料推得", acquisitionYes: "是", acquisitionNo: "否", acquisitionUnknown: "待釐清",
    acquisitionPeriod: "期末日", acquisitionPrecision: "報導精度", acquisitionCalculation: "比較計算明細",
    acquisitionArticles: "條文", acquisitionMinimum: "下限比較", acquisitionMaximum: "上限比較",
  },
};
const statuses = {
  "ready-within-assessed-scope": ["Ready within assessed scope", "在評估範圍內已就緒"],
  "review-required": ["Review required", "待審查"], conditional: ["Conditional", "須符合條件"],
  "blocked-under-assessed-rules": ["Blocked under assessed rules", "依本次評估規則不可執行"],
  "not-applicable": ["Does not apply", "不適用"], satisfied: ["Satisfied", "已符合"],
  "condition-unmet": ["Prerequisite unmet", "前提未符合"], unresolved: ["Unresolved", "待釐清"],
  blocked: ["Blocked", "目前不可執行"],
};
let metadata, result, controller, requestId = 0;

function node(tag, value, className) {
  const element = document.createElement(tag);
  if (value !== undefined) element.textContent = value;
  if (className) element.className = className;
  return element;
}

function language() { return el("tw-language").value; }
function chinese() { return language() === "zh-Hant"; }
function term(key) { return words[language()][key]; }
function status(value) { return statuses[value]?.[Number(chinese())] ?? value; }
function label(value) { return metadata.labels[value]?.[Number(chinese())] ?? value; }

function options(select, records, value, name) {
  const saved = select.value;
  select.replaceChildren(...records.map(record => {
    const item = node("option", name(record));
    item.value = value(record);
    return item;
  }));
  if (Array.from(select.options).some(item => item.value === saved)) select.value = saved;
}

function controls() {
  document.documentElement.lang = language();
  for (const [id, key] of Object.entries({
    banner: "banner", "input-heading": "inputs", "company-label": "company", "workflow-label": "workflow",
    "variant-label": "variant", "action-label": "action", "knowledge-label": "knowledge",
    "language-label": "language", run: "run", download: "download",
  })) el("tw-" + id).textContent = term(key);
  if (metadata) {
    options(el("tw-company"), metadata.companies, row => row.id,
      row => chinese() ? ({tsmc: "台積電", umc: "聯電"}[row.id]) : row.id.toUpperCase());
    options(el("tw-workflow"), metadata.workflows, row => row.id, row => pick(row, language()));
    const workflow = metadata.workflows.find(row => row.id === el("tw-workflow").value);
    options(el("tw-variant"), workflow.variants, row => row, label);
  }
}

function badge(value) {
  const tag = node("span", status(value), "badge");
  tag.dataset.state = value;
  return tag;
}

function section(title) {
  const area = node("section", undefined, "panel");
  area.append(node("h2", title));
  return area;
}

function list(values) {
  return values.reduce((element, item) => {
    element.append(node("li", item));
    return element;
  }, node("ul"));
}

function disclosure(title) {
  const details = node("details");
  details.append(node("summary", title));
  return details;
}

function sourceLink(source, label) {
  const name = (chinese() && source.titleZh) || source.title;
  const use = source.decisionUse === "bound-evidence" ? (chinese() ? "已連結的證據" : "Bound evidence")
    : (chinese() ? "登錄參考" : "Registry reference");
  const text = label || `${name} · ${source.version} · ${use}`;
  let url;
  try { url = new URL(source.url); } catch { return node("span", text); }
  if (!["http:", "https:"].includes(url.protocol)) return node("span", text);
  const link = node("a", text);
  link.href = url.href;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  if (label) link.title = [name, source.version].filter(Boolean).join(" · ");
  return link;
}

function readingTitle(reading) {
  const jp = {
    "jp.wpca.art5.new-installation-notice": "第5條　特定設施裝設申報",
    "jp.wpca.art9.installation-wait": "第9條　裝設等待期與縮短核准",
  };
  return (chinese() && (reading.titleZh || jp[reading.ruleId])) || reading.title;
}

function addSustainabilityComparison(panel, comparison) {
  const locale = chinese() ? "zh-TW" : "en";
  const dimension = comparison.changedDimension === "boundary"
    ? (chinese() ? "邊界變更，須補充可比基礎" : "Reporting boundary changed. A comparable bridge is required.")
    : (chinese() ? "方法變更，須補充可比基礎" : "Measurement method changed. A comparable bridge is required.");
  const assurance = comparison.commonAssuranceScopeEvidenced === true ? "assuranceEvidenced" : "assuranceRequired";
  panel.append(node("h3", comparison.metricLabel?.[locale] ?? comparison.metric), node("p", dimension));
  panel.append(node("p", `${term("assurance")} · ${term(assurance)}`));
  if (comparison.assuranceNote?.[locale]) panel.append(node("p", comparison.assuranceNote[locale]));

  const evidenceKinds = {
    "company-disclosed": term("companyDisclosed"),
    "analyst-derived-from-disclosed-components": term("analystDerived"),
  };
  const observations = node("ul");
  for (const fact of comparison.observations) {
    const boundary = comparison.boundaryLabels?.[fact.boundaryId]?.[locale] ?? fact.boundaryId;
    const method = comparison.methodLabels?.[fact.methodId]?.[locale] ?? fact.methodId;
    const row = node("li");
    row.append(node("strong", `${fact.value} ${fact.unit}`));
    row.append(list([
      `${term("period")} · ${fact.period.start} – ${fact.period.end}`,
      `${term("boundary")} · ${boundary}`,
      `${term("method")} · ${method}`,
      `${term("evidenceType")} · ${evidenceKinds[fact.kind] ?? fact.kind}`,
    ]));
    observations.append(row);
  }
  panel.append(observations);
}

const acquisitionKinds = {
  "public-evidence": "acquisitionPublic",
  hypothetical: "acquisitionAssumed",
  missing: "acquisitionMissing",
  derived: "acquisitionDerived",
};
const acquisitionStates = {yes: "acquisitionYes", no: "acquisitionNo", unknown: "acquisitionUnknown"};

function acquisitionComparison(row) {
  const details = disclosure(term("acquisitionCalculation"));
  details.className = "acquisition-comparison";
  for (const [label, comparison] of [
    ["acquisitionMinimum", row.comparison.minimumTest],
    ["acquisitionMaximum", row.comparison.maximumTest],
  ]) {
    const text = comparison ? `${comparison.left} ≥ ${comparison.right}?` : term("acquisitionUnknown");
    details.append(node("p", `${term(label)} · ${text}`));
  }
  return details;
}

function acquisitionGroup(name, termKey, rows, sources, open) {
  const details = disclosure(term(termKey));
  details.className = "acquisition-group";
  details.dataset.acquisitionGroup = name;
  details.open = open;
  const entries = node("dl", undefined, "acquisition-rows");
  for (const row of rows) {
    const entry = node("div", undefined, "acquisition-row");
    entry.dataset.acquisitionRow = row.id;
    entry.dataset.acquisitionKind = row.kind;
    if (row.state) entry.dataset.acquisitionState = row.state;
    entry.append(node("dt", pick(row.label, language())));
    const value = node("dd", pick(row.value, language()), "acquisition-value");
    const context = node("dd", undefined, "acquisition-row-context");
    context.append(node("span", term(acquisitionKinds[row.kind]), "acquisition-kind"));
    if (row.state) context.append(node("span", term(acquisitionStates[row.state]), "acquisition-state"));
    if (row.sourceId && sources[row.sourceId]) {
      context.append(sourceLink(sources[row.sourceId], term("acquisitionSource")));
    } else if (row.source?.url && row.source.articles?.length) {
      const reference = `${term("acquisitionArticles")} ${row.source.articles.join(" · ")}`;
      context.append(sourceLink({title: reference, url: row.source.url}, reference));
    }
    if (row.periodEnd) context.append(node("span", `${term("acquisitionPeriod")} ${row.periodEnd}`));
    if (row.precisionTwd) context.append(node("span", `${term("acquisitionPrecision")} ${row.precisionTwd} TWD`));
    if (row.locator) context.append(node("span", row.locator));
    if (row.comparison) {
      const comparison = node("dd");
      comparison.append(acquisitionComparison(row));
      entry.append(value, context, comparison);
    } else {
      entry.append(value, context);
    }
    entries.append(entry);
  }
  details.append(entries);
  return details;
}

function acquisitionEvidence(evidence, sources, evaluator) {
  const panel = section(pick(evidence.title, language()));
  panel.id = "tw-acquisition";
  panel.append(
    acquisitionGroup("inputs", "acquisitionInputs", evidence.inputs, sources, true),
    acquisitionGroup("thresholds", "acquisitionThresholds", evidence.thresholds, sources, true),
    acquisitionGroup("timing", "acquisitionTiming", evidence.timing, sources, true),
  );
  const trace = disclosure(term("acquisitionTrace"));
  trace.id = "tw-evaluator-trace";
  const records = node("dl", undefined, "acquisition-trace");
  for (const [key, value] of [
    ["acquisitionTerms", evidence.termsId],
    ["acquisitionInputHash", evaluator.inputSha256],
    ["acquisitionBinaryHash", evaluator.binarySha256],
  ]) records.append(node("dt", term(key)), node("dd", value));
  trace.append(records);
  panel.append(trace);
  return panel;
}

function acquisitionCitations(reading, sources) {
  const citations = node("ul", undefined, "acquisition-citations");
  for (const reference of reading.sourceRefs || []) {
    const source = sources[reference.sourceId];
    if (!source) continue;
    const item = node("li");
    item.append(sourceLink(source));
    if (reference.provisions?.length) item.append(node("small", reference.provisions.join(" · "), "trace"));
    citations.append(item);
  }
  return citations.childElementCount ? citations : null;
}

function render() {
  if (!result) return;
  const out = el("tw-result");
  out.dataset.status = result.status;
  const acquisition = result.evidence.acquisition;
  const hero = node("section", undefined, "hero");
  hero.append(node("p", pick(result.company, language())), node("h1", pick(result.workflow, language())));
  hero.append(node("p", `${term("action")} ${result.actionDate} · ${term("knowledge")} ${result.knowledgeDate}`), badge(result.status));
  if (acquisition && result.hypothetical) {
    hero.append(node("strong", term("acquisitionHypothetical"), "acquisition-hypothetical"),
      node("p", term("acquisitionContext"), "acquisition-context"));
  }
  const contexts = section(term("contexts"));
  contexts.append(node("p", pick(result.workflow.gaps, language())));
  contexts.append(list(result.scope.legalContexts.map(scope =>
    `${scope.jurisdiction} · ${scope.facility ? pick(scope.facility.facilityName, language()) : scope.actor}`
  )));
  if (result.coverageGaps.length) contexts.append(list(result.coverageGaps.map(gap => chinese()
    ? "所選日期的法規或證據涵蓋範圍待確認。" : gap)));
  const alternatives = section(term("alternatives"));
  const rows = node("div", undefined, "options");
  for (const option of result.alternatives) {
    const card = node("article", undefined, "option");
    card.dataset.alternative = option.id;
    card.append(node("h3", label(option.id)), badge(option.status));
    if (option.evidenceMode === "hypothetical") card.append(node("p", chinese() ? "使用假設證據" : "Uses hypothetical evidence", "trace"));
    const details = disclosure(term("requirements"));
    if (option.id === result.proposedAlternativeId) details.open = true;
    for (const finding of option.findings) {
      const reading = result.provenance.interpretations[finding.interpretationId];
      const item = node("p");
      item.append(node("strong", `${finding.jurisdiction} · ${readingTitle(reading)} `), badge(finding.evaluation));
      details.append(item);
      if (finding.evaluation !== "not-applicable") {
        details.append(node("small", finding.ruleId, "trace"));
        if (acquisition) {
          const citations = acquisitionCitations(reading, result.provenance.sources);
          if (citations) details.append(citations);
        }
      }
    }
    card.append(details);
    rows.append(card);
  }
  alternatives.append(rows);
  out.replaceChildren(hero, contexts, alternatives);
  if (acquisition) out.append(acquisitionEvidence(acquisition, result.provenance.sources, result.evaluator));
  const evidence = result.evidence.comparison;
  if (evidence) {
    const reports = section(term("reporting"));
    const validation = result.evidence.report.validation;
    reports.append(node("p", `${term("processor")} · Arelle ${validation?.processor?.version ?? ""} · ${validation?.evidenceMode ?? result.evidence.report.state}`));
    reports.append(list(evidence.reportedFacts.map(fact =>
      `${fact.concept.localName} · ${fact.value} ${fact.unit.localName} · ${fact.period} · ${fact.factId}`
    )));
    if (evidence.sustainabilityComparison) addSustainabilityComparison(reports, evidence.sustainabilityComparison);
    out.append(reports);
  }
  const next = section(term("actions"));
  next.append(node("p", term("pending")), node("p", pick(result.costAssessment, language())));
  if (result.actions?.length) next.append(list(result.actions.map(action => pick(action, language()))));
  out.append(next);
  if (result.changeImpact?.length) {
    const changes = section(term("change"));
    changes.append(list(result.changeImpact.map(change => pick(change.summary, language()))));
    out.append(changes);
  }
  const sources = section(term("sources"));
  const details = disclosure(term("sources"));
  const references = node("ul");
  for (const source of Object.values(result.provenance.sources)) {
    const item = node("li");
    item.append(sourceLink(source));
    references.append(item);
  }
  details.append(references);
  sources.append(details);
  out.append(sources);
  const network = section(term("network"));
  const links = disclosure(term("network"));
  links.append(list(metadata.network.jurisdictions.map(row =>
    `${(chinese() ? row.label["zh-TW"] : row.label.en)} · ${(chinese() ? row.scopeBoundary["zh-TW"] : row.scopeBoundary.en)}`
  )));
  network.append(links);
  out.append(network);
}

async function run() {
  if (!metadata) return;
  const id = ++requestId;
  controller?.abort();
  controller = new AbortController();
  const out = el("tw-result");
  out.setAttribute("aria-busy", "true");
  delete out.dataset.status;
  out.replaceChildren();
  el("tw-error").hidden = true;
  el("tw-progress").textContent = term("working");
  el("tw-download").disabled = true;
  result = null;
  try {
    const response = await fetch("/api/taiwan/assess", {
      method: "POST", headers: {"Content-Type": "application/json"}, signal: controller.signal,
      body: JSON.stringify({
        companyId: el("tw-company").value, workflowId: el("tw-workflow").value, variant: el("tw-variant").value,
        actionDate: el("tw-action-date").value, knowledgeDate: el("tw-knowledge-date").value,
      }),
    });
    const payload = await response.json();
    if (id !== requestId) return;
    if (!response.ok) throw new Error(payload.error);
    result = payload;
    render();
    el("tw-download").disabled = false;
    el("tw-progress").textContent = `${term("done")} · ${status(result.status)}`;
  } catch (error) {
    if (id !== requestId || error.name === "AbortError") return;
    el("tw-error").hidden = false;
    el("tw-error").textContent = error.message;
    el("tw-progress").textContent = "";
  } finally {
    if (id === requestId) out.setAttribute("aria-busy", "false");
  }
}

el("tw-form").addEventListener("submit", event => { event.preventDefault(); run(); });
el("tw-form").addEventListener("change", event => {
  controls();
  if (event.target.id === "tw-variant" && el("tw-variant").value === "next-cycle") {
    el("tw-action-date").value = metadata.nextCycleDate;
  }
  if (event.target.id === "tw-language") {
    render();
    if (result) el("tw-progress").textContent = `${term("done")} · ${status(result.status)}`;
  } else if (el("tw-form").checkValidity()) {
    run();
  }
});
el("tw-download").addEventListener("click", () => {
  if (!result) return;
  const uri = URL.createObjectURL(new Blob([result.briefs[language()]], {type: "text/markdown;charset=utf-8"}));
  const link = node("a");
  link.href = uri;
  link.download = `wse-${result.companyId}-${result.workflowId}-${language()}.md`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(uri), 1000);
});

fetch("/api/taiwan/meta").then(response => response.json()).then(data => {
  metadata = data;
  el("tw-action-date").value = data.baselineDate;
  el("tw-knowledge-date").value = data.baselineDate;
  controls();
  run();
}).catch(error => {
  el("tw-error").hidden = false;
  el("tw-error").textContent = error.message;
  el("tw-result").setAttribute("aria-busy", "false");
});
