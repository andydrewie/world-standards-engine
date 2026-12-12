// The loopback service evaluates every proposal and binds each evidence record.
// This page stores completed assessments in memory until the user saves a file.
const $ = s => document.querySelector(s);
const desk = $("#workspace"), modal = $("dialog");
let chinese = new URLSearchParams(location.search).get("lang") === "zh-Hant";
const t = (en, zh) => chinese ? zh : en;
const esc = value => String(value ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#39;");
const pair = words => esc(Array.isArray(words) ? t(...words) : words);
let policy, selected = "equipment", example = false, revisions = [], baseline = 0;
let busy = false, unsaved = false;
const latest = () => revisions.at(-1);
const profile = () => policy.profiles.find(p => p.id === selected);
const identity = ["entity", "site", "object", "owner", "date", "cutoff"];
const numeric = ["exposure", "cost", "delayDays", "dailyCost", "lowBps", "highBps"];
const fields = {
  entity: ["Legal entity", "法人名稱"], site: ["Site or team", "廠區或團隊"],
  owner: ["Decision owner", "決策負責人"], date: ["Action date", "預定執行日"],
  cutoff: ["Evidence cutoff", "證據截止日"], currency: ["Currency", "幣別"],
  exposure: ["Avoidable loss per event", "事件發生時可避免的損失"],
  cost: ["Extra review or control cost", "審查或防範措施的額外費用"],
  delayDays: ["Delay in days", "延誤天數"], dailyCost: ["Net cost per day", "每日淨成本"],
  lowBps: ["Low reduction (pp)", "最低降幅（百分點）"], highBps: ["High reduction (pp)", "最高降幅（百分點）"],
  state: ["Evidence finding", "證據判讀"], recorded: ["Date recorded", "登錄日"],
  ref: ["Document reference and locator", "文件編號及出處位置"],
  total: ["Total cost", "總成本"], breakEvenPct: ["Break-even reduction", "損益平衡所需的降幅"],
  netLow: ["Net benefit at low reduction", "最低降幅的淨效益"], netHigh: ["Net benefit at high reduction", "最高降幅的淨效益"]
};
const objects = {
  equipment: ["Equipment ID and configuration", "設備編號與組態"],
  design: ["Input, version and intended engineering use", "第三方資料、版本及工程用途"],
  milestone: ["Trial milestone and proposed deadline", "試運轉里程碑及擬採用的新期限"]
};
const proposals = {
  equipment: ["Connect new equipment to production", "將新設備接入生產網路"],
  design: ["Release third-party inputs to engineering", "將第三方資料交由工程團隊使用"],
  milestone: ["Rely on a revised environmental trial date", "採用新的環評試運轉期限"]
};
const label = k => pair(k === "object" ? objects[selected] : fields[k]);
const statuses = {
  "ready-within-assessed-scope": ["Ready within the assessed scope", "已符合本次審查範圍內的條件"],
  "blocked-under-assessed-rules": ["Blocked under the assessed rules", "依本次審查規則，無法進行"],
  "review-required": ["Review required", "仍須審查"],
  yes: ["Supported", "有佐證"], no: ["Not met", "未符合"], unknown: ["Unresolved", "待釐清"],
  withdrawn: ["Withdrawn", "已撤回"], conflict: ["Conflicting evidence", "證據衝突"],
  missing: ["Missing evidence", "缺少證據"], "wrong-site": ["Different site", "廠區不符"],
  "wrong-entity": ["Different entity", "法人不符"], "wrong-period": ["Different action date", "執行日不符"],
  "wrong-scope": ["Different scope", "範圍不符"], matched: ["In scope", "範圍相符"]
};
const status = k => Object.hasOwn(statuses, k) ? pair(statuses[k]) : esc(k);
const finding = check => status(check.fit === "matched" ? check.state : check.fit);
const icons = {
  equipment:"M2 20V9l6 4V9l6 4V5h5l2 15ZM6 16h1m3 0h1m4 0h2M13 2h5",
  design:"M3 7l9-4 9 4-9 4ZM3 12l9 4 9-4M3 17l9 4 9-4",
  milestone:"M3 5h18v16H3ZM7 3v4m10-4v4M3 10h18M8 15l3 3 5-5",
  open:"M3 7V4h7l2 3h9v3M2 10h20l-2 10H4Z", save:"M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
  go:"M3 12h17m-7-7 7 7-7 7", add:"M4 12h16M12 4v16", local:"M5 4h14v12H5zM2 20h20",
  yes:"M4 11l5 5L19 6", no:"M6 6l12 12M6 18L18 6", unknown:"M8 8a4 4 0 1 1 6 3q-2 1-2 3M12 18v.2",
  conflict:"M4 8h15l-4-4M20 16H5l4 4", edit:"M4 16 17 3l4 4L8 20l-5 1Z"
};
function icon(key) {
  return `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[key]}"/></svg>`;
}
const limits = () => t(
  "This review uses the findings you report. Your organization must confirm which standards and editions it has adopted. The review cannot authenticate records or authorize action.",
  "本次審查依據你填寫的證據判讀。請由貴組織確認適用及採用的標準與版本。審查無法驗證文件真偽，也無權核准執行。");
const privacy = () => t(
  "This review runs on your computer. Save the unencrypted JSON file before leaving to reopen your work.",
  "本次審查在本機執行。離開前請儲存未加密的 JSON 檔，日後即可重新開啟。");
const serviceError = ["Could not reach the local evaluator. Check that the server is running and try again.",
  "無法連線至本機評估程式。請確認伺服器正在執行後再試。"];
const archiveError = ["Could not reproduce this file. Check the policy version and reopen a trusted copy.",
  "無法重現檔案結果。請確認規則版本並開啟可信的備份。"];
async function request(route, body) {
  const response = await fetch(route, body ? {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)
  } : {});
  const data = await response.json();
  if (!response.ok) throw data.error || serviceError;
  return data;
}
const evaluate = draft => request("/api/decision", draft);
function clearError() {
  $("#error").hidden = true;
  $("dialog .error").hidden = true;
}
async function run(task, message = t("Checking proposal…", "正在審查提案…")) {
  if (busy) return;
  busy = true;
  clearError();
  const origin = document.activeElement;
  $("#progress").textContent = modal.open ? "" : message;
  modal.dataset.progress = message;
  modal.setAttribute("aria-busy", "true");
  const controls = [desk, $("#bar"), $("#editor")];
  for (const area of controls) area.inert = true;
  let error;
  try { await task(); }
  catch (e) { error = Array.isArray(e) ? e : serviceError; }
  finally {
    busy = false;
    $("#progress").textContent = "";
    modal.removeAttribute("aria-busy");
    for (const area of controls) area.inert = false;
  }
  if (error) {
    const node = $(modal.open ? "dialog .error" : "#error");
    node.textContent = t(...error);
    node.hidden = false;
    node.focus();
  } else if (origin?.isConnected) origin.focus({preventScroll:true});
  else desk.focus({preventScroll:true});
}
function referenceList(standards) {
  return `<details><summary>${t("Standards and scope","標準與範圍")}</summary>
    ${latest() ? `<p>${edition(latest().result.editionFrom)}</p>` : ""}
    <p>${pair(profile().scope)}</p>${standards.map(s => `<p><a href="${esc(s.url)}" target="_blank"
      rel="noreferrer noopener">${pair(s.title)} ↗</a><br>${pair(s.role)}</p>`).join("")}
    <p>${limits()}</p><code>${esc(policy.version)}</code></details>`;
}
function masthead() {
  document.documentElement.lang = t("en","zh-Hant");
  document.title = t("Decision review","決策審查");
  $("#bar").innerHTML = `<div class="name"><img src="mark.svg" width="34" height="34" alt="">${document.title}
      <span class="local">${icon("local")} ${t("Local only","僅限本機")}</span></div>
    ${latest() ? `<button id="new" class="quiet">${t("New","新提案")}</button>` : ""}
    <button id="open" class="quiet">${icon("open")}${t("Open JSON","開啟 JSON")}</button>
    ${latest() ? `<button id="save">${icon("save")}${t("Save JSON","儲存 JSON")}</button>` : ""}
    <button id="lang" lang="${t("zh-Hant","en")}">${t("繁體中文","English")}</button>`;
  $("footer").textContent = privacy();
}
function input(key, value, options = {}) {
  const date = ["date","cutoff","recorded"].includes(key);
  const number = numeric.includes(key);
  const percent = key.endsWith("Bps");
  const attrs = date ? 'type="date" required' : number
    ? `type="number" min="0" step="${percent ? "0.01" : "1"}" ${percent ? 'max="100" inputmode="decimal"' : 'inputmode="numeric"'}`
    : 'type="text" maxlength="400" required pattern=".*\\S.*"';
  const v = percent && value != null ? value/100 : value;
  return `<label class="${date ? "date" : ""} ${options.full ? "full" : ""}">${label(key)}
    <input name="${key}" value="${esc(v)}" ${attrs} placeholder="${esc(options.hint)}"></label>`;
}
function proposalForm(values = {}) {
  const hints = {
    equipment: t("Tool ID, build and network","設備編號、軟體版本與生產網路"),
    design: t("Input, draft, use and recipient","資料、草稿版本、用途與接收方"),
    milestone: t("Project, permit and trial dates","計畫、核准文件與試運轉日期")
  };
  return `<form id="proposal" autocomplete="off">
    <h2 id="dialog-title">${latest() ? t("Revise proposal","修改提案") : t("Your proposal","你的提案")}</h2>
    ${latest() ? `<p class="sub">${t("Existing records keep their original entity, site, scope and action date.",
      "既有紀錄會保留原法人、廠區、範圍與執行日。")}</p>` : ""}
    <div class="fields">
      ${input("object", values.object, {full:true, hint:hints[selected]})}
      ${input("entity", values.entity, {hint:t("Registered name","登記名稱")})}
      ${input("site", values.site, {hint:t("Location or project ID","地點或專案編號")})}
      ${input("owner", values.owner, {full:true, hint:t("Name the person responsible","填寫負責人姓名")})}
      ${input("date", values.date)}${input("cutoff", values.cutoff)}
    </div>
    <div class="spread form-actions">
      ${latest() ? cancel() : `<p class="note">${t("Use only evidence known by the cutoff. Add records after this check.",
        "僅採計截止日當天或之前已知的證據。完成檢查後即可新增紀錄。")}</p>`}
      <button id="assess" class="primary">${latest() ? t("Check again","重新檢查") : t("Check proposal","檢查提案")} ${icon("go")}</button>
    </div></form>`;
}
function start(values = {}) {
  desk.innerHTML = `<section class="intro spread"><div>
      <h1 id="question">${t("What are you about to approve?","你準備核准哪項提案？")}</h1>
      <p>${t("Find missing evidence, see what you can do now and test when extra safeguards pay off.",
        "找出缺少的證據，確認現在能做什麼，並試算防範措施何時能回本。")}</p></div>
    <button id="example">${t("Try a fictional example","試用虛構案例")} ${icon("go")}</button></section>
    <fieldset class="choices" aria-labelledby="question">${policy.profiles.map(p =>
      `<label class="choice"><input type="radio" name="profile" value="${esc(p.id)}" ${p.id === selected ? "checked" : ""}>
      ${icon(p.id)}<span>${pair(proposals[p.id])}</span></label>`).join("")}</fieldset>
    <div class="grid">
      <section class="panel">${proposalForm(values)}</section>
      <aside class="guide">
        <h2>${t("Evidence to bring","需備妥的證據")}</h2>
        <ol>${profile().checks.map(c => `<li><h3>${pair(c.label)}</h3><p class="sub">${pair(c.ask)}</p></li>`).join("")}</ol>
        ${referenceList(profile().standards)}
      </aside>
    </div>`;
}

function number(value) {
  return String(value).replace(/(\.\d*?)0+$/, "$1").replace(/\.$/, "")
    .replace(/^-?\d+/, n => n.replace(/\B(?=(\d{3})+(?!\d))/g, ","));
}
function amount(key, value, currency) {
  if (value == null) return t("Unknown","未知");
  if (key.endsWith("Bps") || key === "breakEvenPct") {
    const unit = key === "breakEvenPct" ? t("percentage points","個百分點") : t("pp","個百分點");
    return `${number(key.endsWith("Bps") ? value / 100 : value)} ${unit}`;
  }
  if (key === "delayDays") return number(value);
  return `${esc(currency)} ${number(value)}`;
}
function costRows(values, draft, keys) {
  return `<dl>${keys.map(key => {
    const bound = {netLow:"lowBps", netHigh:"highBps"}[key];
    const title = bound && draft[bound] != null
      ? `${t("Net benefit at","淨效益，降幅")} ${amount(bound,draft[bound])}` : label(key);
    return `<div><dt>${title}</dt><dd data-money="${key}">${amount(key, values[key], draft.currency)}</dd></div>`;
  }).join("")}</dl>`;
}
const formula = () => t(
  "Total cost = extra cost + days delayed × net daily cost. Divide by avoidable loss per event to find the break-even probability drop. Net benefit = assumed drop × loss − total cost. A drop of 1 percentage point (pp) is 0.01.",
  "總成本 ＝ 額外費用 ＋ 延誤天數 × 每日淨成本。總成本除以事件發生時可避免的損失，即為損益平衡所需的機率降幅。淨效益 ＝ 假設降幅 × 損失 − 總成本。1 個百分點為 0.01。");
const uncertainty = () => t(
  "These estimates cannot predict an event, establish savings or override an unmet condition.",
  "這些估計無法預測事件、證明實際節省金額或取代未符合的條件。");
function costMeaning(money) {
  return pair({
    "impossible": ["This measure cannot break even from this loss alone. Even preventing the entire loss would cost more than it avoids.",
      "單靠避免這項損失無法回本。即使完全避免損失，成本仍高於效益。"],
    "no-cost": ["The entered costs total zero. No probability reduction is needed to cover them.",
      "輸入的總成本為零，無須降低機率也能回本。"],
    "unknown": ["Enter the loss you could avoid, the extra cost and the cost of delay to find the break-even point.",
      "輸入可避免的損失、額外費用及延誤成本，即可試算損益平衡點。"],
    "conditional": ["The drop in event probability needed to cover the full cost. Check whether a reduction this large is plausible.",
      "事件發生機率須降低這麼多，才能抵銷全部成本。請確認這項降幅是否合理。"]
  }[money.feasibility]);
}
function costs({draft, result}) {
  const {money} = result;
  return `<section class="guide" id="costs">
    <h2>${t("When does prevention pay?","防範措施何時回本？")}</h2>
    ${money.breakEvenPct == null ? "" :
      `<strong class="metric" data-money="breakEvenPct">${amount("breakEvenPct",money.breakEvenPct)}</strong>`}
    <p data-feasibility="${money.feasibility}">${costMeaning(money)}</p>
    ${numeric.some(k => draft[k] != null)
      ? costRows(money, draft, ["total","netLow","netHigh"]) : ""}
    <div class="row"><button id="money">${icon("edit")} ${t("Set cost assumptions","設定成本假設")}</button></div>
    <details><summary>${t("Inputs and calculation","輸入值及算法")} · ${esc(draft.currency)}</summary>
      ${costRows(draft, draft, numeric)}
      <p>${formula()}</p></details><p class="note">${uncertainty()}</p>
  </section>`;
}
const revisionName = n => t(`Review ${n+1}`,`第 ${n+1} 次審查`);
const checkName = id => pair(profile().checks.find(c => c.id === id).label);
const excludedTitle = result => t(`Records after the cutoff (${result.excluded.length})`,
  `截止日後的紀錄（${result.excluded.length}）`);
function excludedLines(result) {
  return result.excluded.map(r => `${esc(r.recorded)} · ${checkName(r.key)} · ${esc(r.ref)}`);
}
function changes() {
  const previous = revisions[baseline], current = latest();
  const lines = [], same = [];
  const diff = (name, before, after) => lines.push(`<b>${name}</b> · ${before} → ${after}`);
  if (previous.result.status !== current.result.status) {
    diff(t("Decision","決策結果"), status(previous.result.status), status(current.result.status));
  }
  if (current.result.excluded.length || previous.result.excluded.length) {
    const summary = ({result}) => [excludedTitle(result), ...excludedLines(result)].join(" / ");
    diff(t("Excluded","未採計"), summary(previous), summary(current));
  }
  for (const k of [...identity, "currency", ...numeric]) {
    if (previous.draft[k] === current.draft[k]) continue;
    const show = ({draft}) => numeric.includes(k) ? amount(k,draft[k],draft.currency) : esc(draft[k]);
    diff(label(k), show(previous), show(current));
  }
  for (const c of profile().checks) {
    const before = previous.result.checks.find(r => r.id === c.id);
    const after = current.result.checks.find(r => r.id === c.id);
    const name = pair(c.label);
    if (before.state !== after.state || before.fit !== after.fit) diff(name, finding(before), finding(after));
    else same.push(name);
    if (JSON.stringify(before.refs) !== JSON.stringify(after.refs)) {
      diff(`${name} · ${t("References","引用資料")}`, esc(before.refs.join(" / ")) || "—", esc(after.refs.join(" / ")) || "—");
    }
  }
  for (const k of ["total","breakEvenPct","netLow","netHigh"]) {
    const show = ({draft,result}) => amount(k,result.money[k],draft.currency);
    if (show(previous) !== show(current)) diff(label(k),show(previous),show(current));
  }
  if (same.length) lines.push(`<b>${t("Unchanged findings","判讀未變")}</b> · ${same.join(" · ")}`);
  return lines;
}
function comparison() {
  if (revisions.length < 2) return "";
  return `<div class="compare">
    <label>${t("Compare with","比較對象")}<select id="baseline">${revisions.slice(0,-1).map((_,i) =>
      `<option value="${i}" ${i === baseline ? "selected" : ""}>${revisionName(i)}</option>`).join("")}</select></label>
    <ul>${changes().map(line => `<li>${line}</li>`).join("")}</ul>
  </div>`;
}
const edition = date => `${t("Reference window from","參考版本適用區間起日")} ${esc(date)}`;
function recordLine(record) {
  return [esc(record.recorded), status(record.state), esc(record.ref), esc(record.object),
    esc(record.entity), esc(record.site), `${label("date")} ${esc(record.period)}`,
    edition(record.edition)].join(" · ");
}
function evidence(c) {
  const {result,draft} = latest();
  const check = result.checks.find(r => r.id === c.id);
  const log = draft.records.filter(r => r.key === c.id);
  const verb = log.length ? t("Revise record","更新紀錄") : t("Add record","新增紀錄");
  return `<section class="finding" id="finding-${esc(c.id)}" data-check="${esc(c.id)}">
    <div class="spread"><h3>${pair(c.label)}</h3>
      <span class="tag ${esc(check.state)}">${icon(check.state)}${finding(check)}</span></div>
    <p>${pair(c.ask)}</p>
    ${check.refs.length ? `<p class="trace">${esc(check.refs.join(" · "))}</p>` : ""}
    <div class="spread foot">
      <small>${t("Contact","洽詢")} · ${pair(c.owner)}</small>
      <button data-add="${esc(c.id)}" aria-label="${verb} · ${pair(c.label)}">${icon(log.length ? "edit" : "add")}${verb}</button>
    </div>
    ${log.length ? `<details><summary>${t("Record history","歷次紀錄")} (${log.length})</summary>
      ${log.map(r => `<p>${recordLine(r)}<br><code>${t("Scope","範圍")} · ${esc(r.scope)}</code></p>`).join("")}</details>` : ""}
  </section>`;
}
function assessment() {
  const current = latest(), {result, draft} = current;
  const title = pair(profile().title);
  const open = result.checks.filter(c => c.state !== "yes");
  desk.innerHTML = `${example ? `<p class="fiction"><strong>${t("Fictional example","虛構案例")}</strong>
    ${t("Add a dated reference to see how the decision changes. Choose New for your own proposal.",
      "加入附日期的引用資料，查看結果如何改變。請選「新提案」開始自己的審查。")}</p>` : ""}
    <section class="summary" id="outcome" data-status="${esc(result.status)}">
      <div><span class="kicker">${revisionName(revisions.length-1)} · ${title}</span>
      <h1>${status(result.status)}</h1>
      ${result.excluded.length ? `<div id="excluded" data-count="${result.excluded.length}">
        <strong>${excludedTitle(result)}</strong>
        <p>${t("This review excludes the following later evidence.","本次審查未採計以下較晚登錄的證據。")}</p>
        <ul>${excludedLines(result).map(line => `<li>${line}</li>`).join("")}</ul></div>` : ""}
      <p>${pair(result.available)}</p>
      ${open.length ? `<div class="gaps">${open.map(c =>
        `<a href="#finding-${esc(c.id)}">${checkName(c.id)} · ${finding(c)}</a>`).join("")}</div>` : ""}
      <p class="note">${t("This result relies on your assessment of the evidence. The decision owner must authorize any action.",
        "此結果依據你對證據的判讀。執行前仍須由決策負責人核准。")}</p></div>
      <div class="info"><h3>${esc(draft.object)}</h3><p>${esc(draft.entity)} · ${esc(draft.site)}</p>
      <p>${label("owner")} · ${esc(draft.owner)}</p>
      <p>${label("date")} · ${esc(draft.date)}<br>${label("cutoff")} · ${esc(draft.cutoff)}</p>
      <button id="edit" class="quiet">${icon("edit")} ${t("Revise proposal","修改提案")}</button></div>
    </section>
    <nav class="jump"><a href="#checks">${t("Evidence","證據")}</a>
      <a href="#costs">${t("Costs","成本")}</a><a href="#outputs">${t("Brief","摘要")}</a></nav>
    <div class="grid">
      <section class="panel" id="checks"><h2>${t("What the evidence shows","證據審查結果")}</h2>
        ${comparison()}${profile().checks.map(evidence).join("")}
      </section>
      <aside class="stack">
        ${costs(current)}
        <section class="panel" id="outputs">
          <h2>${t("Decision brief","決策摘要")}</h2>
          <div class="row"><button id="brief" class="primary">${icon("save")} ${t("Download brief","下載摘要")}</button>
          <button id="print">${t("Print / PDF","列印 / PDF")}</button></div>
          <p class="note">${limits()}</p>
          ${referenceList(result.standards)}
          <details><summary>${t("Assessment digest","審查雜湊值")}</summary><code>${esc(result.digest)}</code></details>
        </section>
      </aside>
    </div>`;
  renderBrief();
}
function render(values) {
  masthead();
  if (latest()) assessment();
  else {
    $("#paper").replaceChildren();
    start(values);
  }
}

function cancel() {
  return `<button id="cancel" type="button" class="quiet">${t("Cancel","取消")}</button>`;
}
function actions() {
  return `<div class="row form-actions">${cancel()}<button class="primary">${t("Check again","重新檢查")} ${icon("go")}</button></div>`;
}
function showEditor(html) {
  clearError();
  $("#editor").innerHTML = html;
  modal.showModal();
  modal.scrollTop = 0;
}
function editEvidence(key) {
  const check = profile().checks.find(c => c.id === key);
  const {draft} = latest();
  showEditor(`<form id="record" autocomplete="off" data-key="${esc(key)}">
    <span class="kicker">${pair(check.owner)}</span>
    <h2 id="dialog-title">${pair(check.label)}</h2><p>${pair(check.ask)}</p>
    <p class="sub">${esc(draft.object)} · ${esc(draft.site)} · ${esc(draft.date)}</p>
    <div class="fields">
      <label>${label("state")}<select name="state" required>
      <option value="">${t("Choose a finding","選擇判讀結果")}</option>
      ${["yes","no","unknown","withdrawn"].map(value => `<option value="${value}">${status(value)}</option>`).join("")}
      </select></label>
      ${input("recorded", "", {full:false})}
      ${input("ref", "", {full:true, hint:t("Report ID, revision and page or section","報告編號、版本及頁次或章節")})}
    </div>
    <p class="note">${t("The latest records known by","採用截至")} ${esc(draft.cutoff)} ${t(
      "are used. Opposite findings on the same day conflict. Earlier records stay in the history.",
      "已知的最新紀錄。同日的相反判讀會列為衝突，原有紀錄將保留在歷程中。")}</p>
    ${actions()}</form>`);
}
function editCosts() {
  const {draft} = latest();
  showEditor(`<form id="assumptions" autocomplete="off">
    <h2 id="dialog-title">${t("Cost assumptions","成本假設")}</h2>
    <p>${t("Estimate the loss you could avoid if one event occurred. Use whole currency units for every amount. Leave unknown figures blank.",
      "估計一次事件發生時可避免的損失。金額以整元填寫，未知數值請留白。")}</p>
    <div class="fields">
      <label class="full">${label("currency")}<select name="currency">
      ${["TWD","USD"].map(c => `<option ${c === draft.currency ? "selected" : ""}>${c}</option>`).join("")}
      </select></label>
      ${numeric.slice(0,4).map(k => input(k,draft[k])).join("")}
      <p class="full sub">${t("How far might the measure lower the probability of the event? A drop from 8% to 5% equals 3 percentage points (pp).",
        "這項措施可使事件發生機率降低多少？機率從 8% 降到 5%，降幅為 3 個百分點。")}</p>
      ${numeric.slice(4).map(k => input(k,draft[k])).join("")}
    </div>
    <p class="note">${t("Changing currency does not convert amounts. Check all figures before submitting.",
      "切換幣別不會自動換算金額，請在送出前確認所有數字。")}</p>
    ${actions()}</form>`);
}
function renderBrief() {
  const {draft,result} = latest();
  const sections = [];
  function section(title, lines) {
    sections.push(`<h2>${title}</h2>${lines.map(line => `<p>${line}</p>`).join("")}`);
  }
  section(pair(profile().title), [
    `<strong>${status(result.status)}</strong> · ${pair(result.available)}`, limits(),
    ...identity.map(k => `${label(k)} · ${esc(draft[k])}`)
  ]);
  if (result.excluded.length) section(excludedTitle(result), [
    t("This review excludes the following later evidence.","本次審查未採計以下較晚登錄的證據。"), ...excludedLines(result)]);
  section(t("Evidence","佐證資料"), profile().checks.map(c => {
    const check = result.checks.find(r => r.id === c.id);
    return [`<strong>${pair(c.label)} · ${finding(check)}</strong> · ${pair(c.owner)}`, pair(c.ask),
      ...check.refs.map(esc)].join("\n");
  }));
  if (revisions.length > 1) section(`${revisionName(baseline)} → ${revisionName(revisions.length-1)}`, changes());
  section(t("Cost assumptions","成本假設"), [
    `${label("currency")} · ${esc(draft.currency)}`,
    numeric.map(k => `${label(k)} · ${amount(k,draft[k],draft.currency)}`).join("\n"),
    ["total","breakEvenPct","netLow","netHigh"].map(k =>
      `${label(k)} · ${amount(k,result.money[k],draft.currency)}`).join("\n"),
    costMeaning(result.money), formula(), uncertainty()
  ]);
  section(t("Scope and sources","範圍與來源"), [
    pair(profile().scope), edition(result.editionFrom),
    ...result.standards.map(s => `${pair(s.title)} · ${pair(s.role)}\n${esc(s.url)}`),
    `${esc(policy.version)} · ${revisionName(revisions.length-1)} · ${esc(result.digest)}`
  ]);
  if (draft.records.length) section(t("Record history","歷次紀錄"), draft.records.map(r => {
    return `${checkName(r.key)} · ${recordLine(r)}`;
  }));
  $("#paper").innerHTML = `<h1>${t("Decision brief","決策摘要")}${example ? t(" · Fictional example"," · 虛構案例") : ""}</h1>${sections.join("")}`;
}
function download(filename, text, type) {
  const link = document.createElement("a");
  link.download = filename;
  link.href = URL.createObjectURL(new Blob([text], {type}));
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
}
function downloadBrief() {
  const text = [...$("#paper").children].map(node => node.textContent).join("\n\n");
  download(`decision-${selected}-${revisions.length}-${document.documentElement.lang}.txt`,
    text + "\n", "text/plain;charset=utf-8");
}
async function checksum(body) {
  // The local CLI verifies the same UTF-8 canonical JSON when it replays a file.
  const sorted = (_, value) => value && typeof value === "object" && !Array.isArray(value)
    ? Object.fromEntries(Object.keys(value).sort().map(k => [k,value[k]])) : value;
  const bytes = new TextEncoder().encode(JSON.stringify(body, sorted));
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map(n => n.toString(16).padStart(2,"0")).join("");
}
function workspace(entries) {
  const history = entries.map(({draft,result}) => ({draft, digest:result.digest}));
  return {version:policy.version, example, history};
}
const maxBytes = 16 * 1024 * 1024;
async function save() {
  const body = workspace(revisions);
  const packet = {...body, checksum:await checksum(body)};
  download(`decision-${selected}-${revisions.length}.json`, JSON.stringify(packet), "application/json");
  unsaved = false;
}
async function reopen(file) {
  if (file.size > maxBytes) throw archiveError;
  const data = await new Promise((resolve,reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result.split(",")[1]);
    reader.onerror = () => reject(archiveError);
    reader.readAsDataURL(file);
  });
  const {packet, results} = await request("/api/decision-open", {data});
  const loaded = packet.history.map(({draft}, i) => ({draft, result:results[i]}));
  if (loaded.some(r => r.draft.profile !== loaded[0].draft.profile)) throw archiveError;
  // Replace the current workspace only after every earlier draft has replayed.
  selected = loaded[0].draft.profile;
  example = packet.example;
  revisions = loaded;
  baseline = Math.max(0, revisions.length-2);
  unsaved = false;
  render();
  window.scrollTo(0,0);
}
const record = (draft, inputs) => request("/api/decision-record", {draft, ...inputs});
function empty() {
  return {profile:selected, currency:"TWD", ...Object.fromEntries(numeric.map(k => [k,null])), records:[]};
}
async function assess(draft, fictional = false) {
  if (revisions.length >= 50) throw [
    "This file has reached 50 reviews. Save a copy and start a new proposal.",
    "此檔案已達 50 次審查。請先儲存檔案，再開始新提案。"];
  const result = await evaluate(draft);
  if (result.digest === latest()?.result.digest) {
    if (modal.open) modal.close();
    return;
  }
  const next = [...revisions, {draft,result}];
  const json = JSON.stringify({...workspace(next), checksum:"0".repeat(64)});
  if (new Blob([json]).size > maxBytes) throw [
    "Another review would exceed 16 MiB. Save this file and start a new proposal.",
    "再新增一次審查將超過 16 MiB。請先儲存檔案，再開始新提案。"];
  if (!latest()) example = fictional;
  baseline = Math.max(0, revisions.length-1);
  revisions = next;
  unsaved = true;
  if (modal.open) modal.close();
  render();
  window.scrollTo(0,0);
}
function readForm(form) {
  return Object.fromEntries([...new FormData(form)].map(([key,v]) => [key,v.trim()]));
}
async function update(form) {
  const values = readForm(form);
  const draft = latest()?.draft || empty();
  if (form.id === "record") {
    const added = await record(draft, {key:form.dataset.key,...values});
    return assess({...draft, records:[...draft.records,added.record]});
  }
  if (form.id === "assumptions") {
    for (const k of numeric) {
      if (!values[k]) values[k] = null;
      else {
        const n = Number(values[k]);
        values[k] = k.endsWith("Bps") ? Math.round(n*100) : n;
        if (!Number.isSafeInteger(values[k])) throw ["Use smaller whole amounts.","請輸入較小的整數金額。"];
      }
    }
  }
  return assess({...draft,...values});
}

async function fictionalExample() {
  const day = n => new Date(Date.now()+n*86400000).toISOString().slice(0,10);
  const examples = {
    equipment: [`Tool 8 · build R2 · Line 3 network`, `設備 8 · R2 版 · 產線 3 網路`],
    design: [`Library R2 · drawing 8 · validation by Team B`, `元件庫 R2 · 圖稿 8 · 由乙組驗證`],
    milestone: [`Trial 8 · permit 24 · ${day(10)} → ${day(25)}`, `試運轉 8 · 許可 24 · ${day(10)} → ${day(25)}`]
  };
  const draft = {
    ...empty(), entity:t("Fictional works","虛構工廠"), site:t("North plant","北廠"),
    object:t(...examples[selected]), owner:t("Lin Wei","林瑋"), date:day(7), cutoff:day(0),
    cost:25000, delayDays:2, dailyCost:7500, exposure:1000000, lowBps:200, highBps:700
  };
  // Leave one material question unanswered. Nothing in the example grants authority.
  for (const c of [profile().checks[0],profile().checks[2]]) {
    const ref = `${t("Fictional record","虛構紀錄")} · ${t(...c.label)} · ${t("p. 2","第 2 頁")}`;
    const item = await record(draft, {key:c.id, state:"yes", recorded:day(-1), ref});
    draft.records.push(item.record);
  }
  await assess(draft, true);
}
function replaceAllowed() {
  return !unsaved || confirm(t("Replace this unsaved work? Save a JSON copy first to keep it.",
    "確定取代尚未儲存的資料嗎？如需保留，請先儲存 JSON 檔。"));
}
document.addEventListener("submit", event => {
  event.preventDefault();
  run(() => update(event.target));
});
modal.addEventListener("cancel", e => { if (busy) e.preventDefault(); });
modal.addEventListener("close", () => $("#editor").replaceChildren());
document.addEventListener("change", event => {
  const input = event.target;
  if (input.name === "profile") {
    const values = readForm($("#proposal"));
    selected = input.value;
    clearError();
    start({...values, object:""});
    $("input[name=profile]:checked").focus({preventScroll:true});
  } else if (input.id === "baseline") {
    baseline = Number(input.value);
    $(".compare").outerHTML = comparison();
    $("#baseline").focus({preventScroll:true});
    renderBrief();
  } else if (input.id === "file") {
    const file = input.files[0];
    input.value = "";
    if (file && replaceAllowed()) run(() => reopen(file), t("Replaying saved reviews…","正在重播已儲存的審查…"));
  }
});
document.addEventListener("input", event => {
  if (!latest() && event.target.closest("#proposal")) unsaved = true;
});
document.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button || busy) return;
  if (button.dataset.add) return editEvidence(button.dataset.add);
  switch (button.id) {
    case "lang":
      chinese = !chinese;
      clearError();
      render(latest() ? undefined : readForm($("#proposal")));
      $("#lang").focus({preventScroll:true});
      break;
    case "open": $("#file").click(); break;
    case "new":
      if (!replaceAllowed()) break;
      revisions = [];
      unsaved = example = false;
      clearError();
      render();
      desk.focus();
      break;
    case "example":
      if (replaceAllowed()) run(fictionalExample);
      break;
    case "edit": showEditor(proposalForm(latest().draft)); break;
    case "cancel": modal.close(); break;
    case "money": editCosts(); break;
    case "brief": downloadBrief(); break;
    case "print": window.print(); break;
    case "save": run(save, t("Saving…","正在儲存…")); break;
  }
});
window.addEventListener("beforeunload", e => {
  if (unsaved) {
    e.preventDefault();
    e.returnValue = true;
  }
});
run(async () => {
  policy = await request("/decision-policy.json");
  render();
}, t("Opening workspace…","正在開啟工作區…"));
