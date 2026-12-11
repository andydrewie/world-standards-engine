"use strict";

const byId = id => document.getElementById(id);
const assessment = byId("assessment");
const activity = byId("activity");
const failure = byId("failure");
const form = byId("assessment-form");
const scenarioInput = byId("scenario");
const scopeInput = byId("question-scope");
const inputs = {
  profile: byId("profile"),
  configuration: byId("configuration"),
  actionDate: byId("action-date"),
  knowledgeDate: byId("knowledge-date"),
  includeBom: byId("include-bom"),
  includeReport: byId("include-report"),
};

const statusLabels = {
  "ready-within-assessed-scope": ["Ready within assessed scope", "ready"],
  "review-required": ["Review required", "review"],
  "blocked-under-assessed-rules": ["Blocked under assessed rules", "blocked"],
  conditional: ["Conditional", "conditional"],
  satisfied: ["Satisfied", "ready"],
  unresolved: ["Unresolved", "review"],
  blocked: ["Blocked", "blocked"],
  "condition-unmet": ["Prerequisite unmet", "conditional"],
  "not-applicable": ["Does not apply", "neutral"],
};

const reasonLabels = {
  "outside-profile": "The rule is outside the chosen jurisdiction profile.",
  "outside-action-window": "The action date is outside the encoded rule window.",
  "applicability-condition-false": "The evidence establishes that an applicability condition is false.",
  "applicability-evidence-missing": "Evidence needed to determine whether the rule applies is missing.",
  "applicability-evidence-conflicting": "Evidence needed to determine applicability is conflicting.",
  "interpretation-unresolved": "An open interpretation prevents a determination.",
  "requirement-evidence-missing": "The rule applies under the recorded interpretation. Evidence needed to evaluate it is missing.",
  "requirement-evidence-conflicting": "The rule applies under the recorded interpretation. The relevant evidence conflicts.",
  "requirement-satisfied": "The supplied facts satisfy the modeled requirement.",
  "prerequisite-unmet": "The supplied facts establish an unmet prerequisite.",
  "mandatory-constraint-unmet": "The supplied facts violate a modeled mandatory constraint.",
};

let metadata;
let requestNumber = 0;
let running;
let timer;
let previous;

function node(tag, className, content) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (content !== undefined) element.textContent = content;
  return element;
}

function options(select, entries, selected) {
  select.replaceChildren(...entries.map(({id, label, fullLabel}) => {
    const option = node("option", "", label || id);
    option.value = id;
    if (fullLabel) option.title = fullLabel;
    return option;
  }));
  select.value = selected;
}

function sentenceCase(value) {
  const text = String(value ?? "").replace(/([a-z])([A-Z])/g, "$1 $2").replace(/[._-]+/g, " ");
  return text ? text[0].toUpperCase() + text.slice(1) : "Unavailable";
}

function statusText(value) {
  return statusLabels[value]?.[0] || sentenceCase(value);
}

function badge(status) {
  const element = node("span", "status", statusText(status));
  element.dataset.tone = statusLabels[status]?.[1] || "neutral";
  return element;
}

function formatDate(iso) {
  return new Intl.DateTimeFormat(undefined, {dateStyle: "medium", timeZone: "UTC"}).format(new Date(`${iso}T00:00:00Z`));
}

function money(record) {
  if (!Number.isSafeInteger(record.minorUnits)) return "Amount unresolved";
  const format = new Intl.NumberFormat(undefined, {style: "currency", currency: record.currency});
  return format.format(record.minorUnits / (10 ** format.resolvedOptions().maximumFractionDigits));
}

function linkedParagraph(label, url) {
  const paragraph = node("p");
  try {
    const parsed = new URL(url);
    if (parsed.protocol === "https:" || parsed.protocol === "http:") {
      const link = node("a", "", label);
      link.href = parsed.href;
      link.rel = "noopener noreferrer";
      link.target = "_blank";
      paragraph.append(link);
      return paragraph;
    }
  } catch {
    // The source label remains visible even if an external link is malformed.
  }
  paragraph.textContent = label;
  return paragraph;
}

function section(title) {
  const wrapper = node("section", "section");
  const heading = node("div", "section-heading");
  heading.append(node("h2", "", title));
  wrapper.append(heading);
  return wrapper;
}

function disclosure(label, className = "record") {
  const element = node("details", className);
  element.append(node("summary", "", label));
  return element;
}

function bulletList(values) {
  const list = node("ul", "details-list");
  for (const value of values) list.append(node("li", "", typeof value === "string" ? value : JSON.stringify(value)));
  return list;
}

function recordFields(records, className) {
  const list = node("dl", className);
  for (const [key, value] of records) {
    const item = node("div");
    item.append(node("dt", "", key), node("dd", "", value));
    list.append(item);
  }
  return list;
}

function pretty(value) {
  return node("pre", "", JSON.stringify(value, null, 2));
}

function domainTitle(id) {
  return metadata.domains.find(domain => domain.id === id)?.name || sentenceCase(id);
}

function renderCoverage() {
  const list = byId("domain-list");
  list.replaceChildren(...metadata.domains.map(domain => {
    const card = node("article", "panel domain");
    card.append(node("h3", "", domain.name), node("p", "", sentenceCase(domain.implementationStatus)));
    return card;
  }));
  byId("coverage").hidden = false;
}

function comparison(previousResult, result) {
  if (!previousResult || result.decisionId !== previousResult.decisionId) return [];
  const changes = [];
  const previousAlternatives = new Map(previousResult.alternatives.map(item => [item.id, item]));
  for (const option of result.alternatives) {
    const last = previousAlternatives.get(option.id);
    if (!last) continue;
    if (last.status !== option.status) changes.push(`${option.label} moved from ${statusText(last.status)} to ${statusText(option.status)}.`);
    if (JSON.stringify(last.costs) !== JSON.stringify(option.costs)) {
      changes.push(`${option.label} has a different cost basis or amount in this run.`);
    }
    const previousFindings = new Map(last.findings.map(finding => [finding.ruleId, finding]));
    for (const finding of option.findings) {
      const prior = previousFindings.get(finding.ruleId);
      if (!prior || finding.reason !== prior.reason) {
        const label = ruleLabel(result, finding);
        changes.push(`${option.label} · ${label}. ${reasonLabels[finding.reason] || sentenceCase(finding.reason)}`);
      }
      previousFindings.delete(finding.ruleId);
    }
    for (const finding of previousFindings.values()) {
      changes.push(`${option.label} · ${ruleLabel(previousResult, finding)} is outside the current knowledge window.`);
    }
  }
  return changes;
}

function renderHero(result) {
  const hero = node("section", "hero");
  hero.append(node("p", "hero-kicker", "Proposed decision"), node("h1", "", result.question), badge(result.status));
  const meta = node("div", "hero-meta");
  meta.append(node("span", "", result.profileLabel || result.profile),
    node("span", "", `Action ${formatDate(result.actionDate)}`),
    node("span", "", `Known by ${formatDate(result.knowledgeDate)}`));
  hero.append(meta);
  return hero;
}

function renderContext(result, changes) {
  const container = node("div", "result-context");
  const coverage = node("section", "panel context-box");
  const omissions = result.questionCoverage?.materialOmissions || result.coverageGaps || [];
  const domains = result.questionCoverage?.consideredDomains || [];
  coverage.append(node("h2", "", "Scope of this answer"));
  if (domains.length) coverage.append(node("p", "", domains.map(domainTitle).join(" · ")));
  for (const note of result.questionCoverage?.editionNotes || []) {
    coverage.append(node("p", "", note));
  }
  if (omissions.length) {
    const gaps = disclosure(`Material gaps (${omissions.length})`);
    gaps.open = true;
    gaps.append(bulletList(omissions.map(domainTitle)));
    coverage.append(gaps);
  }
  if (result.outsideKnowledgeWindow?.length) {
    const excluded = disclosure(`Rules outside the knowledge window (${result.outsideKnowledgeWindow.length})`);
    excluded.append(bulletList(result.outsideKnowledgeWindow));
    coverage.append(excluded);
  }
  container.append(coverage);
  if (changes.length) {
    const change = disclosure("What changed", "panel provenance result-context");
    change.open = true;
    change.append(bulletList(changes));
    container.append(change);
  }
  return container;
}

function renderRecommendation(result) {
  const recommendation = result.recommendation || {};
  const selected = result.alternatives.find(option => option.id === recommendation.alternativeId);
  const section = node("div", "panel recommendation");
  const status = {
    "no-eligible-alternative": "No eligible alternative within the assessed scope.",
    "policy-required": "A selection policy is required to rank the eligible alternatives.",
    "insufficient-comparable-costs": "Comparable costs are missing for one or more eligible options.",
    tied: "Eligible alternatives tie under the selected policy.",
  };
  section.append(node("h3", "", "Recommendation"),
    node("p", "", selected?.label || status[recommendation.status] || sentenceCase(recommendation.status)));
  return section;
}

function renderEvidence(label, evidence, payload, detail) {
  const wrapper = node("div", "evidence-block");
  wrapper.append(node("h4", "", label), node("p", "", sentenceCase(evidence.state)));
  if (evidence.detail) wrapper.append(node("p", "error-text", evidence.detail));
  if (detail) wrapper.append(node("p", "", detail));
  if (evidence.path) wrapper.append(node("p", "hash", evidence.path));
  const digest = evidence.sourceSha256 || evidence.digest;
  if (digest) wrapper.append(node("p", "hash", `SHA-256 ${digest}`));
  if (evidence.reasonCodes?.length) wrapper.append(bulletList(evidence.reasonCodes.map(sentenceCase)));
  if (payload !== undefined) {
    const raw = disclosure("Inspect evidence record");
    raw.append(pretty(payload));
    wrapper.append(raw);
  }
  return wrapper;
}

function renderXbrlEvidence(report) {
  const evidence = renderEvidence("XBRL report", report, report.assertions, report.limitations);
  if (report.approvalReason) evidence.append(node("p", "", sentenceCase(report.approvalReason)));
  if (report.approvalEvidence) {
    const approval = report.approvalEvidence;
    const supporting = disclosure("Supporting supplier approval record");
    supporting.append(recordFields([
      ["Supplier", approval.supplierId],
      ["Report fact", approval.factId],
      ["Configuration", approval.configuration],
      ["Effective date", approval.effectiveDate],
      ["Recorded date", approval.recordedAt],
      ["Review status", sentenceCase(approval.reviewStatus)],
      ["Report digest", approval.reportSha256],
    ], "mapped-fields"), node("p", "", approval.reviewLimit));
    evidence.append(supporting);
  }
  if (report.financialStatementReview) {
    const record = disclosure("Statement presentation and audit scope");
    record.append(pretty(report.financialStatementReview));
    evidence.append(record);
  }
  if (report.validation) {
    const validation = report.validation;
    const processor = validation.processor || {};
    const validator = disclosure("Processor validation");
    validator.open = !validation.valid;
    validator.append(recordFields([
      ["Processor", [processor.name, processor.version].filter(Boolean).join(" ")],
      ["Profile", validation.profile],
      ["Required taxonomy", validation.taxonomy?.entryPoints?.join(", ") || validation.taxonomy?.entryPoint],
      ["Taxonomy resolved", validation.taxonomyResolved ? "Yes" : "No"],
      ["Processor completed", validation.processorCompleted ? "Yes" : "No"],
      ["Validation", validation.valid ? "Passed" : "Failed"],
    ], "mapped-fields"));
    const diagnostics = (validation.diagnostics || []).map(item =>
      `${sentenceCase(item.severity)} · ${item.code}. ${item.message}`);
    if (diagnostics.length) validator.append(bulletList(diagnostics));
    const raw = disclosure("Full validation record and taxonomy digests");
    raw.append(pretty(validation));
    validator.append(raw);
    evidence.append(validator);
  }
  return evidence;
}

function renderOption(option, result) {
  const isProposed = option.id === result.proposedAlternativeId;
  const card = node("article", `panel option${isProposed ? " proposed" : ""}`);
  card.dataset.alternative = option.id;
  if (isProposed) card.append(node("p", "option-role", "Proposed option"));
  card.append(node("h3", "", option.label), badge(option.status));
  const score = result.recommendation?.scores?.find(entry => entry.alternativeId === option.id);
  if (score) {
    const figures = node("p", "option-cost", "Comparable cost ");
    figures.append(node("strong", "", money(score)));
    card.append(figures);
  }
  const outcomes = option.findings.filter(finding => ["blocked", "unresolved", "condition-unmet"].includes(finding.evaluation));
  if (outcomes.length) {
    const prerequisites = disclosure(`Open requirements (${outcomes.length})`);
    prerequisites.append(bulletList(outcomes.map(finding => `${ruleLabel(result, finding)}. ${reasonLabels[finding.reason] || statusText(finding.evaluation)}`)));
    card.append(prerequisites);
  }
  if (option.costs?.length) {
    const costs = disclosure("Costs and assumptions");
    const list = node("ul", "details-list");
    for (const cost of option.costs) {
      const item = node("li");
      item.append(node("strong", "", `${sentenceCase(cost.category)} · ${money(cost)}`),
        node("p", "", [cost.basis, cost.uncertainty].filter(Boolean).join(" ")),
        node("p", "", [cost.priceDate && `Price date ${cost.priceDate}.`, cost.calibrationStatus && `Calibration ${cost.calibrationStatus}.`].filter(Boolean).join(" ")));
      list.append(item);
    }
    costs.append(list);
    card.append(costs);
  }
  const evidence = result.evidence?.[option.id] || {};
  const evidencePanel = disclosure("XBRL and native evidence");
  if (Object.keys(evidence.mappedFacts || {}).length) {
    const mapped = disclosure("Mapped rule inputs");
    mapped.append(recordFields(Object.entries(evidence.mappedFacts).map(([key, value]) =>
      [key, sentenceCase(value)]), "mapped-fields"));
    evidencePanel.append(mapped);
  }
  if (evidence.xbrl) evidencePanel.append(renderXbrlEvidence(evidence.xbrl));
  if (evidence.facilityReporting) {
    const facility = evidence.facilityReporting;
    const {record} = facility;
    const detail = renderEvidence("Facility greenhouse-gas reporting", facility, record, facility.limitations);
    if (record) {
      const {aggregateMaximumRatedHeatInput: rated, annualStationaryCombustion: measured} = record;
      detail.append(recordFields([
        ["Facility", record.facilityId],
        ["Reporting year", record.reportingYear],
        ["Maximum rated heat input", rated ? `${rated.value} ${rated.unit}` : undefined],
        ["Combustion emissions", measured ? `${measured.value} ${measured.unit}` : undefined],
        ["Measurement interval", measured ? `${measured.lower}–${measured.upper} ${measured.unit}` : undefined],
        ["Planned submission", record.plannedSubmissionDate],
      ], "mapped-fields"));
    }
    evidencePanel.append(detail);
  }
  if (evidence.native) evidencePanel.append(renderEvidence("CycloneDX inventory", evidence.native,
    evidence.native.nativeDocument, evidence.native.mappingId));
  if (evidence.scenarioAssertions?.length) {
    const scenarios = disclosure("Scenario assertions");
    scenarios.append(pretty(evidence.scenarioAssertions));
    evidencePanel.append(scenarios);
  }
  if (evidence.xbrl?.state === "rejected" || evidence.native?.state === "rejected") {
    evidencePanel.open = true;
    evidencePanel.querySelector("summary").textContent = "XBRL and native evidence · validator rejected input";
  }
  card.append(evidencePanel);
  return card;
}

function ruleLabel(result, finding) {
  const interpretation = result.provenance?.interpretations?.[finding.interpretationId];
  return interpretation?.title || sentenceCase(finding.ruleId);
}

function factKeys(expression) {
  if (!expression) return [];
  if (expression.op === "fact") return [expression.key];
  const children = expression.args || (expression.arg ? [expression.arg] : []);
  return children.flatMap(factKeys);
}

function renderFinding(finding, result, evidence) {
  const interpretation = result.provenance?.interpretations?.[finding.interpretationId];
  const review = result.provenance?.interpretationReviews?.[finding.interpretationId];
  const rule = result.provenance?.rules?.[finding.ruleId];
  const details = disclosure(ruleLabel(result, finding), "finding");
  details.querySelector("summary").append(badge(finding.evaluation));
  const body = node("div", "finding-body");
  const requirementEvidence = finding.reason === "interpretation-unresolved"
    ? "Evaluation deferred until review is resolved" : statusText(finding.evidence);
  body.append(node("p", "", reasonLabels[finding.reason] || sentenceCase(finding.reason)),
    recordFields([["Applicability", statusText(finding.applicability)],
      ["Applicability evidence", statusText(finding.applicabilityEvidence)],
      ["Requirement evidence", requirementEvidence],
      ["Interpretation review", statusText(finding.interpretationReview)]], "finding-fields"));
  if (review) {
    body.append(recordFields([
      ["Review version", review.version],
      ["Recorded review status", statusText(review.status)],
      ["Review recorded", review.recordedAt],
      ["Effective for actions from", review.effectiveFrom],
      ["Practitioner review", statusText(review.practitionerStatus)],
      ["Practitioner", review.practitionerReviewer],
    ].filter(([, value]) => value), "finding-fields"));
    if (review.reason) body.append(node("p", "", review.reason));
  }
  if (interpretation) {
    body.append(node("h4", "", "Source and interpretation"), node("p", "", interpretation.proposition));
    for (const reference of interpretation.sourceRefs || []) {
      const source = result.provenance.sources[typeof reference === "string" ? reference : (reference.sourceId || reference.id)];
      if (!source) continue;
      const provisions = reference.provisions || [];
      if (provisions.length) body.append(node("p", "", provisions.join(" · ")));
      body.append(linkedParagraph(source.title, source.url));
    }
    const scope = [
      ["Conditions", interpretation.conditions || []],
      ["Exceptions", interpretation.exceptions || []],
      ["Alternative readings and paths", interpretation.alternatives || []],
    ].filter(([, entries]) => entries.length);
    if (scope.length) {
      const boundaries = disclosure("Interpretation conditions and exceptions");
      for (const [heading, entries] of scope) boundaries.append(node("h4", "", heading), bulletList(entries));
      body.append(boundaries);
    }
    if (interpretation.unresolvedQuestions?.length) {
      body.append(node("h4", "", "Unresolved judgments"), bulletList(interpretation.unresolvedQuestions));
    }
  }
  const usedFacts = [...new Set([...factKeys(rule?.applies), ...factKeys(rule?.requires)])];
  if (usedFacts.length) {
    body.append(node("h4", "", "Inputs considered"),
      recordFields(usedFacts.map(key => {
        const requirement = interpretation?.evidenceRequirements?.find(item => item.key === key);
        return [requirement?.meaning || key, sentenceCase(evidence?.mappedFacts?.[key] || "unknown")];
      }), "mapped-fields"));
  }
  const check = disclosure("Runtime check");
  check.append(node("p", "", `Rule ${finding.ruleId} · Lean evaluator ${result.evaluatorVersion || result.evaluator?.ruleSemantics || ""}`),
    node("p", "", "This assessment records an evaluator run. The listed declarations describe general properties checked in the Lean build."),
    bulletList(result.semanticDeclarations || []));
  body.append(check);
  details.append(body);
  return details;
}

function renderProvenance(result) {
  const details = disclosure("Evaluator and verification", "panel provenance section");
  const records = [["Input SHA-256", result.evaluator?.inputSha256], ["Evaluator binary SHA-256", result.evaluator?.binarySha256]];
  for (const [label, value] of records) {
    const paragraph = node("p", "", label);
    paragraph.append(node("span", "hash", ` ${value || "Unavailable"}`));
    details.append(paragraph);
  }
  const checks = Object.entries(result.verification || {}).map(([key, value]) =>
    [sentenceCase(key), sentenceCase(value.state)]);
  details.append(recordFields(checks));
  const raw = disclosure("Inspect structured assessment");
  raw.append(pretty(result));
  details.append(raw);
  return details;
}

function renderResult(result) {
  if (!result.question || !result.status || !Array.isArray(result.alternatives)) {
    throw new Error("The evaluator response did not contain an assessment.");
  }
  const proposed = result.alternatives.find(option => option.id === result.proposedAlternativeId);
  const ordered = proposed ? [proposed, ...result.alternatives.filter(item => item !== proposed)] : result.alternatives;
  const entries = section("Compare options");
  const cards = node("div", "alternative-grid");
  cards.append(...ordered.map(option => renderOption(option, result)));
  entries.append(renderRecommendation(result), cards);
  const content = [renderHero(result), renderContext(result, comparison(previous, result)), entries];
  if (proposed?.findings.length) {
    const findings = section("Findings for the proposed option");
    const priority = {blocked: 0, unresolved: 1, "condition-unmet": 2, satisfied: 3, "not-applicable": 4};
    const pane = node("div", "panel finding-panel");
    const sorted = [...proposed.findings].sort((a, b) => (priority[a.evaluation] ?? 5) - (priority[b.evaluation] ?? 5));
    pane.append(...sorted.map(item => renderFinding(item, result, result.evidence?.[proposed.id])));
    findings.append(pane);
    content.push(findings);
  }
  content.push(renderProvenance(result));
  assessment.replaceChildren(...content);
  assessment.dataset.status = result.status;
  activity.textContent = `Assessment complete · ${statusText(result.status)}`;
  previous = result;
}

function scenario() {
  return metadata.scenarios.find(item => item.id === scenarioInput.value);
}

function loadScenarioDefaults() {
  const selected = scenario();
  if (!selected) return;
  const configurations = Object.entries(selected.configurations || {}).map(([id, item]) =>
    ({id, label: item.controlLabel || item.label, fullLabel: item.label}));
  const profiles = metadata.profiles.filter(profile => !selected.supportedProfiles || selected.supportedProfiles.includes(profile.id));
  options(inputs.configuration, configurations, selected.configuration);
  options(inputs.profile, profiles, selected.profile);
  inputs.configuration.disabled = selected.configurationEditable === false;
  inputs.actionDate.value = selected.actionDate;
  inputs.knowledgeDate.value = selected.knowledgeDate;
  inputs.includeBom.checked = true;
  inputs.includeReport.checked = true;
  scopeInput.value = "full";
  byId("scope-note").hidden = true;
}

async function readResponse(response) {
  let body;
  try {
    body = await response.json();
  } catch {
    throw new Error(`The server returned an unreadable response (HTTP ${response.status}).`);
  }
  if (!response.ok) throw new Error(body.error?.message || body.error || body.detail || `Request failed (HTTP ${response.status}).`);
  return body;
}

function fail(error) {
  failure.textContent = error.message;
  failure.hidden = false;
  activity.textContent = "Assessment unavailable";
}

async function run(id) {
  if (id !== requestNumber) return;
  if (!form.checkValidity()) {
    activity.textContent = "Complete the required dates to rerun the assessment.";
    assessment.setAttribute("aria-busy", "false");
    return;
  }
  const overrides = Object.fromEntries(Object.entries(inputs).map(([key, field]) =>
    [key, field.type === "checkbox" ? field.checked : field.value]));
  overrides.includeCoverageGaps = scopeInput.value === "full";
  byId("scope-note").hidden = overrides.includeCoverageGaps;
  const controller = new AbortController();
  running = controller;
  try {
    const response = await fetch("/api/assess", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({scenarioId: scenarioInput.value, overrides}),
      signal: controller.signal,
    });
    const result = await readResponse(response);
    if (id === requestNumber) renderResult(result);
  } catch (error) {
    if (id === requestNumber && error.name !== "AbortError") fail(error);
  } finally {
    if (id === requestNumber) assessment.setAttribute("aria-busy", "false");
  }
}

function schedule(delay = 140) {
  clearTimeout(timer);
  running?.abort();
  const id = ++requestNumber;
  failure.hidden = true;
  activity.textContent = "Running the evaluator…";
  assessment.setAttribute("aria-busy", "true");
  delete assessment.dataset.status;
  assessment.replaceChildren();
  timer = setTimeout(() => run(id), delay);
}

form.addEventListener("change", event => {
  if (event.target === scenarioInput) loadScenarioDefaults();
  schedule();
});
form.addEventListener("submit", event => {
  event.preventDefault();
  schedule(0);
});
byId("toggle-inputs").addEventListener("click", event => {
  const open = event.currentTarget.closest("aside").toggleAttribute("data-mobile-open");
  event.currentTarget.setAttribute("aria-expanded", String(open));
  event.currentTarget.textContent = open ? "Hide inputs" : "Edit inputs";
});

async function start() {
  try {
    metadata = await readResponse(await fetch("/api/meta"));
    if (!metadata.scenarios?.length) throw new Error("No scenarios are available.");
    const scenarios = metadata.scenarios.map(item =>
      ({id: item.id, label: item.menuLabel || item.label, fullLabel: item.label}));
    options(scenarioInput, scenarios, metadata.scenarios[0].id);
    renderCoverage();
    loadScenarioDefaults();
    byId("input-fields").disabled = false;
    schedule(0);
  } catch (error) {
    assessment.setAttribute("aria-busy", "false");
    fail(error);
  }
}
start();
