"use strict";
// Only present findings returned by the service. No eligibility decisions live here.
const el = id => document.getElementById(id);
const zh = () => document.documentElement.lang === "zh-Hant";
const tr = (en, hant) => zh() ? hant : en;
const node = (tag, text, cls) => {
  const n = document.createElement(tag);
  if (text !== undefined) n.textContent = text;
  if (cls) n.className = cls;
  return n;
};
const names = {
  "ready-within-assessed-scope": ["Ready in scope", "範圍內可行"],
  "review-required": ["Review required", "需複核"],
  "blocked-under-assessed-rules": ["Blocked", "受阻"],
  "conditional": ["Conditional", "有條件可行"],
  "not-applicable": ["Not applicable", "不適用"],
  "satisfied": ["Met", "符合"], "unresolved": ["Unresolved", "未釐清"],
  "condition-unmet": ["Action needed", "待辦"], "blocked": ["Blocked", "受阻"],
};
const label = key => tr(...names[key]);
const optionName = o => tr(o.label, o.zh);
const money = n => "NT$" + n.toLocaleString("en-US");
const titles = {
  company: ["Reference profile", "參照公司"], scope: ["Question scope", "評估範圍"],
  sheet: ["Supplier safety sheet", "供應商安全資料表"], firmware: ["Controller inventory", "控制器清單"],
  access: ["Worker provision & access", "提供及現場取用"], consent: ["Customer consent", "客戶同意"],
  composition: ["PFAS declaration", "PFAS 聲明"], approval: ["Supplier approval report", "供應商核准報告"],
  quality: ["Pilot lot release", "試驗批次放行"], acknowledgment: ["Signed acknowledgment", "變更程序簽收"],
  esh: ["Corporate & fab ESH review", "公司及廠區環安衛審查"], lab: ["Laboratory report", "實驗室報告"],
  days: ["Stock days", "庫存天數"], premium: ["R2 premium · NT$", "R2 加價 · 新臺幣"],
};
const answers = {yes:["Yes","是"], no:["No","否"], unknown:["Unknown","未知"]};
const dated = ["Use dated record","依日期紀錄"];
const conflict = ["Conflicting records","紀錄衝突"];
const menus = {
  company:{umc:["UMC · 2303","聯電 · 2303"],tsmc:["TSMC · 2330","台積電 · 2330"]},
  scope:{pilot:["Pilot checks only","僅試驗線指定查核"],site:["Whole site readiness","全廠是否就緒"]},
  sheet:{dated,exact:["Exact revision","版本相符"],shared:["Valid shared sheet","符合共用條件"],"omitted-name":["Shared · name omitted","共用但缺名稱"],"different-hazard":["Shared · different hazard","共用但危害性不同"],old:["Earlier revision only","僅有舊版"],missing:["Confirmed absent","確認未提供"]},
  firmware:{dated,current:["Qualified digest","雜湊相符"],changed:["Different digest","雜湊不符"],conflict,missing:["No inventory","無清單"]},
  access:answers, consent:{dated,...answers,conflict},
  composition:{clear:["Confirmed clear","確認未含"],long:["C5 · confirmed","確認含 C5"],short:["C4 · undisclosed","C4 未揭露"],disclosed:["C4 · disclosed","C4 已揭露"],unknown:answers.unknown,conflict},
  approval:{current:["Exact revision","版本相符"],old:["Prior revision","舊版"],denied:["Explicit denial","明確拒絕"],missing:["Missing report","缺報告"]},
  quality:{...answers,conflict}, acknowledgment:answers, esh:answers, lab:answers,
};
const numbers = {days:[10,30],premium:[0,500000]};
let day = "2026-12-12", current, previous, lastAssessment, focus = "switch", serial = 0;
function field(key, parent) {
  const wrapper = node("label");
  wrapper.append(node("span", tr(...titles[key])));
  const input = node(menus[key] ? "select" : "input");
  input.name = input.id = key;
  if (menus[key]) {
    for (const [k, pair] of Object.entries(menus[key])) input.add(new Option(tr(...pair), k));
  } else {
    input.type = "number";
    input.min = 0;
    input.max = numbers[key][1];
    input.defaultValue = numbers[key][0];
    input.required = true;
    input.inputMode = "numeric";
    input.addEventListener("input", () => {
      ++serial;
      invalidate(tr("Finish editing to reassess.", "完成編輯後重新評估。"));
    });
  }
  wrapper.append(input);
  el(parent).append(wrapper);
}
field("company", "context");
for (const key of Object.keys(numbers)) field(key, "basic");
for (const key of Object.keys(menus).slice(2)) field(key, "fields");
field("scope", "scopeField");
for (const item of document.querySelectorAll("[data-zh]")) item.dataset.en = item.textContent;
function pfExplanation() {
  return tr("The examples supply two independent classifications. TSMC counts fluorinated carbons. UMC uses its C5 category. No chemical classification is inferred.",
            "範例分別提供兩項判定。台積電採碳氟鏈長度，聯電採 C5 分類。系統不自行推定化學分類。");
}
const screenHelp = node("p", "", "hint");
el("composition").parentNode.after(screenHelp);
function classification(company, value) {
  const isTsmc = company === "tsmc";
  const short = isTsmc ? tr("4 fluorinated carbons","碳氟鏈長度 4") : tr("Below C5","低於 C5");
  const values = {
    long: isTsmc ? tr("5 fluorinated carbons","碳氟鏈長度 5") : tr("C5 · confirmed","確認含 C5"),
    short: short + tr(" · undisclosed"," · 未揭露"),
    disclosed: short + tr(" · disclosed"," · 已揭露"),
  };
  return values[value] || tr(...menus.composition[value]);
}
function compositionLabels() {
  for (const opt of el("composition").options) opt.textContent = classification(el("company").value, opt.value);
  screenHelp.textContent = pfExplanation();
}
function controls() {
  compositionLabels();
  for (const button of document.querySelectorAll("[data-date]"))
    button.setAttribute("aria-pressed", String(day === button.dataset.date));
  for (const key of ["acknowledgment","esh","lab"]) {
    const hidden = (key === "acknowledgment") !== (el("company").value === "umc");
    el(key).parentNode.hidden = hidden;
    // A hidden field is irrelevant to this profile, but belongs to the other one.
    // Leave it intact until the user explicitly resets the simulation.
  }
}
const active = a => a.findings.filter(f => f.evaluation !== "not-applicable");
const issues = a => active(a).filter(f => f.evaluation !== "satisfied");
const title = rule => tr(rule.title, rule.titleZh);
const plan = (r, key) => r.alternatives.find(a => a.id === key);
function badge(state) {
  const tag = node("span", label(state), "badge");
  tag.dataset.state = state;
  return tag;
}
function render() {
  const r = current;
  const rec = r.recommendation, chosen = rec.alternativeId;
  const rules = r.provenance.rules;
  const proposed = plan(r, r.proposedAlternativeId);
  const n = issues(proposed).length;
  const summary = r.coverageGaps.length ? tr("Site coverage incomplete","全廠評估範圍不完整") :
    n ? tr(n + (n === 1 ? " open check" : " open checks"), n + " 項待處理") :
    tr("All applicable pilot checks met","適用的試驗查核皆符合");
  el("decision").replaceChildren(badge(r.status),node("span", r.request.company.toUpperCase() + " · " + summary));
  const reason = node("div",undefined,"why");
  const candidates = issues(proposed);
  if (candidates.length) {
    reason.append(node("span",tr("Check R2","查核 R2")));
    for (const f of candidates.slice(0,2)) {
      const jump = node("button",title(rules[f.ruleId]));
      jump.onclick = () => {
        focus = "switch";
        render();
        const trace = document.querySelector('[data-rule="' + f.ruleId + '"]');
        trace.open = true;
        trace.querySelector("summary").focus({preventScroll:true});
        trace.scrollIntoView({block:"start"});
      };
      reason.append(jump);
    }
  }
  if (chosen) reason.append(node("strong",tr("Preferred plan · ","建議方案 · ") + optionName(r.options[chosen]),"mobilePick"));
  el("decision").append(reason);
  const head = node("div");
  head.append(node("p", tr("Lowest eligible cost","合格方案中成本最低"),"overline"));
  const winner = node("h2", chosen ? optionName(r.options[chosen]) : rec.status === "tied" ?
    tr("Lowest cost tied","最低成本相同") : tr("No eligible plan","無合格方案"));
  winner.id = "winner";
  winner.dataset.id = chosen || "";
  head.append(winner);
  const count = rec.eligibleIds.length + " / " + r.alternatives.length;
  el("summary").replaceChildren(head,node("span",count + tr(" eligible"," 個可行方案"),"count"));
  const heading = node("div",undefined,"row headings");
  for (const pair of [["Plan","方案"],["Lead time","交期"],["Decision","結果"],["First month","首月估計"]])
    heading.append(node("span", tr(...pair)));
  el("plans").replaceChildren(heading);
  const peak = Math.max(...Object.values(r.options).map(o => o.costTwd));
  for (const key of ["switch", "retain", "backup"]) {
    const a = plan(r,key), o = r.options[key];
    const line = node("button",undefined,"row choice");
    line.setAttribute("aria-pressed",String(key === focus));
    line.classList.toggle("chosen",key === chosen);
    const name = node("strong",optionName(o));
    const value = node("span",money(o.costTwd),"amount");
    const bar = node("meter");
    bar.min = 0; bar.max = peak; bar.value = o.costTwd;
    bar.setAttribute("aria-label",tr("Estimated cost in NT$","新臺幣估計成本"));
    value.append(bar);
    line.append(name,node("span",o.leadDays + tr(" days"," 天"),"lead"),badge(a.status),value);
    line.onclick = () => {
      focus = key;
      render();
      el("focus").scrollIntoView({block:"center"});
      el("focus").querySelector('[aria-pressed=true]').focus({preventScroll:true});
    };
    el("plans").append(line);
  }
  const unpriced = tr("Costs exclude downtime and yield loss. Select a plan for evidence.","成本不含停機與良率損失。點選方案查看依據。");
  el("pricing").textContent = tr("One month of estimated remediation plus any R2 premium. ","首月改善成本估計加上 R2 加價。") + unpriced;
  const diff = el("difference");
  diff.replaceChildren();
  if (previous && previous.decisionId !== r.decisionId) {
    const prior = plan(previous,"switch");
    const changes = proposed.findings.filter(f => prior.findings.find(p => p.ruleId === f.ruleId)?.evaluation !== f.evaluation);
    diff.append(node("strong",tr("Since your last run","與上次比較")));
    const from = previous.recommendation.alternativeId;
    const winnerName = id => id ? optionName(r.options[id]) : tr("No single choice","無唯一選項");
    const change = from === chosen ? tr("Same recommendation.","建議未變。") : winnerName(from) + " → " + winnerName(chosen);
    diff.append(node("p",change),node("p",changes.map(f => title(rules[f.ruleId]) + " → " + label(f.evaluation)).join(" · ") ||
      tr("R2 rule outcomes unchanged.","R2 規則結果未變。")));
  }
  const tabs = el("focus");
  tabs.replaceChildren();
  for (const key of ["switch","retain","backup"]) {
    const b = node("button",r.options[key].revision);
    b.setAttribute("aria-pressed",String(key === focus));
    b.onclick = () => { focus = key; render(); el("focus").querySelector('[aria-pressed=true]').focus(); };
    tabs.append(b);
  }
  evidence(r,plan(r,focus));
  const audit = el("audit");
  audit.replaceChildren();
  for (const [text,list] of [
    [tr("Scenario assumptions","情境前提"),tr(r.assumptions,r.assumptionsZh)],
    [tr("Outside the pilot checks","試驗線查核以外"),tr(r.omissions,r.omissionsZh)]]) {
    const ul = node("ul");
    for (const item of list) ul.append(node("li",item));
    audit.append(node("h3",text),ul);
  }
  audit.append(node("h3",tr("What Lean checked","Lean 驗證範圍")),
    node("p",tr("Only ready plans reach cost comparison. An active unresolved requirement or declared coverage gap prevents readiness. These general properties cannot verify an interpretation, the input records, or real authorization.",
      "僅可行方案能進入成本比較。適用條件未釐清或有重大範圍缺口時，不得判為可行。一般性質的證明無法驗證法規判讀、輸入資料或真實核准。")),
    node("pre",r.provenance.proofs.join("\n") + "\n\n" + JSON.stringify(r.provenance.execution,null,2)));
  el("result").hidden = false;
  el("result").dataset.status = r.status;
  for (const button of el("downloads").querySelectorAll("button")) button.disabled = false;
}

function evidence(r,a) {
  const p = r.provenance, o = r.options[a.id];
  const isSite = r.coverageGaps.length > 0;
  const limits = el("limits");
  limits.replaceChildren();
  if (isSite) limits.append(node("p", tr("Open site questions · ","全廠待查事項 · ") + tr(r.omissions,r.omissionsZh).join(" · "),"warning"));
  const n = active(a).length;
  limits.append(node("p", o.revision + " · " + o.lot + " · " +
    tr((n-issues(a).length) + " of " + n + " applicable checks met", n + " 項適用，符合 " + (n-issues(a).length) + " 項"),"hint"));
  const open = el("issues"), rest = el("evidence");
  open.replaceChildren(); rest.replaceChildren();
  for (const f of issues(a)) open.append(trace(f,o,p));
  for (const f of a.findings.filter(f => f.evaluation === "satisfied")) rest.append(trace(f,o,p));
  const skipped = a.findings.filter(f => f.evaluation === "not-applicable");
  if (skipped.length) {
    const inactive = node("details",undefined,"inactive");
    inactive.append(node("summary",tr("Why some checks don't apply","為何部分項目不適用") + " · " + skipped.length));
    for (const f of skipped) inactive.append(trace(f,o,p));
    rest.append(inactive);
  }
}
function sourceLine(target, rec, section) {
  const isURL = rec.url.startsWith("https://");
  const anchor = node(isURL ? "a" : "strong", (zh() ? rec.title : rec.titleEn || rec.title) + " · " + rec.version);
  if (isURL) {
    anchor.href = rec.url + (section ? "#page=" + section : "");
    anchor.target = "_blank";
    anchor.rel = "noopener noreferrer";
  }
  const line = node("div");
  line.append(anchor);
  target.append(line);
}
const attributes = {
  "tw.change.sheet":["sheet"], "tw.change.access":["access"],
  "internal.change.quality":["approval","quality"], "internal.change.controller":["firmware"],
  "contract.change.consent":["consent"], "tsmc.change.disclosure":["composition"],
  "tsmc.change.pfas":["composition"], "umc.change.pfas":["composition"], "umc.change.ack":["acknowledgment"],
  "tsmc.change.esh":["esh"], "tsmc.change.lab":["lab"],
};
function trace(f, o, p) {
  const rule = p.rules[f.ruleId], reading = p.interpretations[f.interpretationId];
  const item = node("details",undefined,"trace");
  item.dataset.rule = f.ruleId;
  const heading = node("summary"), text = node("div");
  text.append(node("strong",title(rule)));
  const activeIssue = !["satisfied","not-applicable"].includes(f.evaluation);
  if (activeIssue) text.append(node("span",tr(rule.next,rule.nextZh)));
  heading.append(text,badge(f.evaluation));
  item.append(heading);
  const body = node("div",undefined,"tracebody");
  const fieldKeys = attributes[f.ruleId] || [];
  const primary = reading.sourceRefs.map(ref => p.sources[ref.sourceId]);
  const origin = primary[0].id === "trial.terms" ? tr("Fictional terms","假設條款") :
    reading.company ? tr("Published practice · simulated screen","公開做法 · 模擬篩選") : tr("Taiwan regulation","臺灣法規");
  body.append(node("h3", origin + " · " + (rule.locator || reading.locator)));
  if (reading.summary) body.append(node("p",tr(reading.summary,reading.summaryZh)));
  for (const rec of primary) sourceLine(body,rec,reading.pdfPage);
  if (rule.id.startsWith("tw.")) {
    const texts = node("details");
    texts.append(node("summary",tr("Original statutory wording · 中文","查看條文原文")));
    for (const a of primary[0].provisions) {
      const ids = rule.id.endsWith("sheet") ? ["12","13","14"] : ["12","17"];
      if (ids.includes(a.article)) texts.append(node("p","§" + a.article + "  " + a.text));
    }
    body.append(texts);
  }
  body.append(node("h3",tr("Interpretation · research","判讀 · 研究用途")),
    node("p",tr(reading.proposition,reading.propositionZh)),
    node("h3",tr("Evidence · hypothetical","證據 · 假設資料") + " · " + o.lot));
  for (const key of fieldKeys) {
    const sel = o.selected[key], record = o.history[key]?.at(-1);
    const date = record ? " · " + record.recorded : "";
    const description = key === "composition" ?
      classification(o.selected.company, sel) : tr(...menus[key][sel]);
    body.append(node("p",tr(...titles[key]) + " · " + description + date));
    if (key === "composition") body.append(node("p",pfExplanation(),"hint"));
  }
  if (rule.id === "internal.change.continuity")
    body.append(node("p",tr("Days of stock / lead days","庫存天數 / 交期天數") + " · " + o.selected.days + " / " + o.leadDays));
  if (fieldKeys.includes("approval") || fieldKeys.includes("firmware")) {
    const data = o.evidence.find(row => row.id === (fieldKeys.includes("approval") ? "approval" : "controller"));
    if (data.path) body.append(node("p",data.path));
    if (data.details.inventory) {
      const inv = data.details.inventory;
      const hashes = (inv.matchedFirmware?.hashes || []).map(h => h.content);
      body.append(node("p",tr("Expected","參照") + " · " + inv.request.firmwareSha256),
        node("p",tr("Inventory","清單") + " · " + hashes.join(", ")));
    }
    if (data.details.matchedFactIds) body.append(node("p","SupplierApprovalPresent · " + (data.details.matchedFactIds.join(", ") || "—")));
    if (data.reasonCodes.length) body.append(node("p",data.reasonCodes.join(", ")));
  }
  const facts = node("div",undefined,"facts");
  for (const k of rule.factKeys) facts.append(node("code",k + " = " + o.facts[k]));
  body.append(facts,node("h3",tr("Lean finding","Lean 判定")),node("p",rule.id + " · " + f.reason));
  const raw = node("details");
  raw.append(node("summary",tr("Rule, evidence test and proof references","規則、證據測試與證明參照")),
    node("pre",JSON.stringify({applies:rule.applies,requires:rule.requires,effect:rule.effect,interpretation:reading.id,
      sourceRefs:reading.sourceRefs,review:reading.review,checks:p.proofs},null,2)));
  body.append(raw);
  item.append(body);
  return item;
}

function invalidate(message) {
  current = null;
  el("result").hidden = true;
  el("result").removeAttribute("data-status");
  el("failure").hidden = true;
  el("decision").textContent = message;
  el("downloadStatus").textContent = "";
  for (const button of el("downloads").querySelectorAll("button")) button.disabled = true;
}
async function run() {
  const token = ++serial;
  controls();
  invalidate(tr("Checking evidence…","正在查驗證據…"));
  if (!el("controls").reportValidity()) {
    el("decision").textContent = tr("Correct the highlighted input before reassessing.","請更正欄位後重新評估。");
    return;
  }
  const request = {knowledge:day,...Object.fromEntries(new FormData(el("controls")))};
  for (const key of Object.keys(numbers)) request[key] = Number(request[key]);
  try {
    const response = await fetch("/api/change",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(request)});
    const data = await response.json();
    if (serial !== token) return;
    if (!response.ok) throw new Error(data.error);
    previous = lastAssessment;
    current = data;
    focus = "switch";
    render();
    lastAssessment = data;
  } catch (error) {
    if (serial !== token) return;
    invalidate(tr("Assessment unavailable","無法完成評估"));
    el("failure").hidden = false;
    el("error").textContent = tr("No current decision. ","暫無決策結果。") + error.message;
  }
}
el("controls").onchange = run;
el("controls").onsubmit = e => {e.preventDefault(); run();};
for (const button of document.querySelectorAll("[data-date]"))
  button.onclick = () => {day = button.dataset.date; run();};
el("reset").onclick = () => {
  el("controls").reset();
  for (const key of Object.keys(menus)) el(key).selectedIndex = 0;
  day = "2026-12-12";
  el("advanced").open = false;
  run();
};
el("retry").onclick = run;
el("lang").onclick = () => {
  document.documentElement.lang = zh() ? "en" : "zh-Hant";
  el("lang").textContent = tr("繁體中文","English");
  el("lang").lang = tr("zh-Hant","en");
  for (const item of document.querySelectorAll("[data-zh]")) item.textContent = tr(item.dataset.en,item.dataset.zh);
  for (const [key,pair] of Object.entries(titles)) {
    el(key).parentNode.firstChild.textContent = tr(...pair);
    for (const opt of el(key).options || []) opt.textContent = tr(...menus[key][opt.value]);
  }
  compositionLabels();
  if (current) render();
};
function save(blob, suffix) {
  const link = node("a");
  link.href = URL.createObjectURL(blob);
  link.download = "ECO-17-" + current.request.company + "-" + current.knowledgeDate + suffix;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href),30000);
}
el("brief").onclick = () => save(new Blob([current.briefs[document.documentElement.lang]],{type:"text/markdown"}),".md");
el("export").onclick = () => {
  const {briefs,...record} = current;
  save(new Blob([JSON.stringify(record,null,2)],{type:"application/json"}),".json");
};
el("xbrl").onclick = async () => {
  const token = serial;
  const {decisionId,request} = current;
  el("xbrl").disabled = true;
  try {
    const response = await fetch("/api/change/xbrl",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({decisionId,request})});
    if (!response.ok) throw new Error();
    const blob = await response.blob();
    if (serial === token) save(blob,"-xbrl.zip");
  } catch {
    if (serial === token) el("downloadStatus").textContent = tr("Export unavailable. Reassess the evidence.","無法匯出，請重新評估。");
  } finally {
    if (serial === token) el("xbrl").disabled = false;
  }
};
run();
