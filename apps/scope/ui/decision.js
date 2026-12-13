// The loopback service evaluates every proposal and binds each evidence record.
// This page stores completed assessments in memory until the user saves a file.
const $ = s => document.querySelector(s);
const desk = $("#workspace"), modal = $("dialog");
let chinese = new URLSearchParams(location.search).get("lang") === "zh-Hant";
const t = (en, zh) => chinese ? zh : en;
const esc = value => String(value ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#39;");
const pair = words => esc(Array.isArray(words) ? t(...words) : words);
const buyer = () => selected === "buyer";
let policy, selected = "equipment", example = false, revisions = [], baseline = 0;
let busy = false, unsaved = false, archive = null;
const latest = () => revisions.at(-1);
const profile = () => policy.profiles.find(p => p.id === selected);
const identity = ["entity", "site", "object", "owner", "date", "cutoff"];
const numeric = ["exposure", "cost", "delayDays", "dailyCost", "lowBps", "highBps"];
const quantities = ["coveredKwh","qualifiedKwh"];
const bidInputs = ["units","price","unitCost","extraCost","premium","investment","baseBps","offerBps","basis"];
const bidOutputs = ["baseContribution","offerContribution","incrementalNet","parityNet","ifLost",
  "requiredPremium","requiredWinPct","maxSpend"];
const fields = {
  entity: ["Legal entity ID", "法人識別碼"], site: ["Site or team ID", "廠區或團隊識別碼"],
  owner: ["Decision owner", "決策負責人"], date: ["Action date", "預定執行日"],
  cutoff: ["Evidence cutoff", "證據截止日"], currency: ["Currency", "幣別"],
  exposure: ["Avoidable loss per event", "事件發生時可避免的損失"],
  cost: ["Extra review or control cost", "審查或防範措施的額外費用"],
  delayDays: ["Delay in days", "延誤天數"], dailyCost: ["Net cost per day", "每日淨成本"],
  lowBps: ["Low reduction (pp)", "最低降幅（百分點）"], highBps: ["High reduction (pp)", "最高降幅（百分點）"],
  state: ["Evidence finding", "證據判讀"], recorded: ["Date recorded", "登錄日"],
  ref: ["Document reference and locator", "文件編號及出處位置"],
  total: ["Total cost", "總成本"], breakEvenPct: ["Break-even reduction", "損益平衡所需的降幅"],
  netLow: ["Net benefit at low reduction", "最低降幅的淨效益"], netHigh: ["Net benefit at high reduction", "最高降幅的淨效益"],
  units: ["Order quantity (units)","訂單數量（件）"],
  coveredKwh: ["Electricity used for all Apple manufacturing (kWh)","Apple 生產範圍的全部用電量（kWh）"],
  qualifiedKwh: ["Renewable electricity reported as eligible (kWh)","填報為符合買方條件的再生能源電量（kWh）"],
  gapKwh: ["Unmatched electricity","尚未匹配的用電量"],
  balance: ["Electricity quantities","用電量核對"],
  ifLost: ["If the order is lost","未接單時的損益"],
  price: ["Baseline unit price","原方案單價"], unitCost: ["Baseline unit cost","原方案單位成本"],
  extraCost: ["Added cost per unit","每件增加成本"], premium: ["Proposed premium per unit","每件擬加價金額"],
  investment: ["Upfront spend","前期投入"],
  baseBps: ["Baseline chance of winning (%)","原方案接單機率（%）"],
  offerBps: ["Proposed chance of winning (%)","新方案接單機率（%）"],
  basis: ["Basis for estimates or source","估計依據或來源"],
  baseContribution: ["Baseline contribution if won","原方案接單後的邊際貢獻"],
  offerContribution: ["Proposed contribution if won","新方案接單後的邊際貢獻"],
  incrementalNet: ["Expected net change vs. baseline","相較原方案的預期淨差額"],
  parityNet: ["Net change with no premium","不加價時的預期淨差額"],
  requiredPremium: ["Minimum premium per unit","每件最低加價金額"],
  requiredWinPct: ["Minimum chance of winning","最低接單機率"],
  maxSpend: ["Expected gain before upfront spend","扣除前期投入前的預期增益"]
};
const objects = {
  equipment: ["Equipment ID and configuration", "設備編號與組態"],
  design: ["Input, version and intended engineering use", "第三方資料、版本及工程用途"],
  milestone: ["Trial milestone and proposed deadline", "試運轉里程碑及擬採用的新期限"],
  buyer: ["Product, global production scope, reporting year and sourcing request", "產品、全球生產範圍、報導年度及採購需求"]
};
const proposals = {
  equipment: ["Connect new equipment to production", "將新設備接入生產網路"],
  design: ["Release third-party inputs to engineering", "將第三方資料交由工程團隊使用"],
  milestone: ["Rely on a revised environmental trial date", "採用新的環評試運轉期限"],
  buyer: ["Support an Apple clean electricity claim", "佐證 Apple 生產用電的清潔能源聲明"]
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
const buyerStatuses = {
  "blocked-under-assessed-rules": ["Hold the full-coverage claim","暫緩宣稱已全額匹配"],
  "review-required": ["Review evidence before claiming full coverage","宣稱全額匹配前，請先審查證據"],
  "ready-within-assessed-scope": ["Ready for buyer-team review","可提交客戶團隊審查"]
};
function status(k) {
  if (buyer() && Object.hasOwn(buyerStatuses,k)) return pair(buyerStatuses[k]);
  return Object.hasOwn(statuses, k) ? pair(statuses[k]) : esc(k);
}
const finding = check => status(check.fit === "matched" ? check.state : check.fit);
const icons = {
  equipment:"M2 20V9l6 4V9l6 4V5h5l2 15ZM6 16h1m3 0h1m4 0h2M13 2h5",
  design:"M3 7l9-4 9 4-9 4ZM3 12l9 4 9-4M3 17l9 4 9-4",
  milestone:"M3 5h18v16H3ZM7 3v4m10-4v4M3 10h18M8 15l3 3 5-5",
  buyer:"M5 3h10l4 4v14H5zM14 3v6h5M9 13h6m-6 4h4",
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
const buyerScope = () => t(
  "For internal preparation only. This review establishes no Apple quote, customer relationship, supplier eligibility, award, endorsement or permission to publicize a claim.",
  "僅供內部準備。審查無法證明 Apple 已報價、建立客戶關係、確認供應商資格、授予訂單、背書或許可對外宣傳。");
const bidLimits = () => t(
  "Prices and chances of winning are your assumptions. No financial value is assigned to reputation or goodwill. This comparison cannot establish technical readiness or customer acceptance.",
  "價格與接單機率均為你的假設。試算未將聲譽或商譽換算成金額，也無法證明技術條件已具備或客戶已接受。");
const disclosure = () => t(
  "Before making a public claim, confirm disclosure rights, wording, period and a correction owner. A customer review cannot establish endorsement.",
  "對外聲明前，請確認揭露權限、措辭、涵蓋期間及更正負責人。客戶審查無法證明客戶背書。");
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
const evaluate = (draft, fictional) => request("/api/decision", {
  draft, example:latest() ? example : fictional, previous:latest()?.draft ?? null
});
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
    <p>${limits()}</p><code>${policyLabel()}</code></details>`;
}
function policyLabel() {
  return [policy.version, latest()?.result.model || profile().model].filter(Boolean).map(esc).join(" · ");
}
function masthead() {
  document.documentElement.lang = t("en","zh-Hant");
  document.title = t("Decision review","決策審查");
  $("#bar").innerHTML = `<div class="name"><img src="mark.svg" width="34" height="34" alt="">${document.title}
      <span class="local">${icon("local")} ${t("Local only","僅限本機")}</span></div>
    <a id="all-reviews" href="./reviews/${t("","zh-Hant.html")}">${t("All reviews","所有審查")}</a>
    ${latest() ? `<button id="new" class="quiet">${t("New","新提案")}</button>` : ""}
    <button id="open" class="quiet">${icon("open")}${t("Open JSON","開啟 JSON")}</button>
    ${latest() ? `<button id="save">${icon("save")}${t("Save JSON","儲存 JSON")}</button>` : ""}
    <button id="lang" lang="${t("zh-Hant","en")}">${t("繁體中文","English")}</button>`;
  $("footer").textContent = privacy();
}
function input(key, value, options = {}) {
  const date = ["date","cutoff","recorded"].includes(key);
  const percent = key.endsWith("Bps");
  const number = numeric.includes(key) || percent || key === "units" || quantities.includes(key);
  const attrs = date ? 'type="date" required' : key === "basis" ? 'type="text" maxlength="400"' : number
    ? `type="number" min="0" step="${percent ? "0.01" : "1"}" ${percent ? 'max="100" inputmode="decimal"' : 'inputmode="numeric"'}`
    : bidInputs.includes(key) ? 'type="text" inputmode="decimal" pattern="[0-9]+([.][0-9]{1,4})?"'
    : 'type="text" maxlength="400" required pattern=".*\\S.*"';
  const v = percent && value != null ? value/100 : value;
  return `<label class="${date ? "date" : ""} ${options.full ? "full" : ""}">${label(key)}
    <input name="${key}" value="${esc(v)}" ${attrs} placeholder="${esc(options.hint)}"></label>`;
}
function proposalForm(values = {}) {
  const hints = {
    equipment: t("Tool ID, build and network","設備編號、軟體版本與生產網路"),
    design: t("Input, draft, use and recipient","資料、草稿版本、用途與接收方"),
    milestone: t("Project, permit and trial dates","計畫、核准文件與試運轉日期"),
    buyer: t("Part, scope, year and request","料號、範圍、年度與需求編號")
  };
  return `<form id="proposal" autocomplete="off">
    <h2 id="dialog-title">${latest() ? t("Revise proposal","修改提案") : t("Your proposal","你的提案")}</h2>
    ${buyer() && !latest() ? `<p class="sub">${buyerScope()}</p>` : ""}
    ${!latest() ? `<p class="sub">${t("Use stable IDs and the exact version. Evidence for another entity, site, version or action date may no longer apply.",
      "請使用固定識別碼並註明確切版本。其他法人、廠區、版本或執行日的佐證可能不適用。")}</p>` : ""}
    ${latest() ? `<p class="sub">${t("Existing records keep their original entity, site, scope and action date.",
      "既有紀錄會保留原法人、廠區、範圍與執行日。")}</p>` : ""}
    <div class="fields">
      ${input("object", values.object, {full:true, hint:hints[selected]})}
      ${input("entity", values.entity, {hint:t("Registration number","法人登記號碼")})}
      ${input("site", values.site, {hint:buyer() ? t("All covered sites","全部相關廠區") : t("Location or project ID","地點或專案編號")})}
      ${input("owner", values.owner, {full:true, hint:t("Name the person responsible","填寫負責人姓名")})}
      ${input("date", values.date)}${input("cutoff", values.cutoff)}
      ${buyer() ? `<p class="full sub">${t(
        "Use the same reporting year and production scope for both amounts. Exclude carbon offsets. Leave unknown quantities blank.",
        "兩項電量須採用同一報導年度和生產範圍。請排除碳抵換，未知電量請留白。")}</p>
        ${quantities.map(k => input(k,values.energy?.[k] ?? values[k])).join("")}` : ""}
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
      <p>${buyer() ? t("Check what you can support privately and compare two offers, even if the customer pays no premium.",
        "確認哪些資料有佐證可供私下回覆，並比較兩種方案，包括客戶不願加價的情況。")
        : t("Find missing evidence, see what you can do now and test when extra safeguards pay off.",
          "找出缺少的證據，確認現在能做什麼，並試算防範措施何時能回本。")}</p></div>
    <button id="example">${t("Try a fictional example","試用虛構案例")} ${icon("go")}</button></section>
    <p><a href="chain.html?lang=${t('en','zh-Hant')}">${t("Follow a phone and review a supplier change →","追溯手機供應鏈，審查供應變更 →")}</a></p>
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
  if (key === "basis") return esc(value);
  if (key === "units") return number(value);
  if (key.endsWith("Kwh")) return `${number(value)} kWh`;
  if (key === "requiredWinPct") return `${number(value)}%`;
  if (key === "baseBps" || key === "offerBps") return `${number(value/100)}%`;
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
const energyFields = [...quantities, "gapKwh"];
function energyMessage(energy) {
  return pair({
    unknown: ["Full coverage is unresolved. Enter a positive amount of manufacturing electricity and a documented renewable quantity for the same period.",
      "尚無法確認全額匹配。請填寫大於零的生產用電量及同期有佐證的再生能源電量。"],
    shortfall: ["The figures do not support full coverage now. A shortfall alone cannot establish that a deadline has passed.",
      "目前數字不足以佐證全額匹配。單憑電量缺口無法判斷是否已逾期。"],
    matched: ["The entered quantities cover the full amount. Check that the underlying evidence supports the claim for this period.",
      "填報數字已達全額匹配。仍須確認相關證據足以支持這段期間的聲明。"]
  }[energy.fit]);
}
// This is the numerical comparison only. The power finding carries the evidence status.
function quantityStatus(energy) {
  return pair({
    matched: ["No quantity gap","數量無缺口"],
    shortfall: ["Quantity shortfall","數量不足"],
    unknown: ["Insufficient figures","數字不足，無法比較"]
  }[energy.fit]);
}
function balance({energy}) {
  return `<section id="balance" data-fit="${esc(energy.fit)}">
    <h3>${label("balance")} · ${quantityStatus(energy)}</h3>
    <dl>${energyFields.map(k => `<div><dt>${label(k)}</dt>
      <dd data-energy="${k}">${amount(k,energy[k])}</dd></div>`).join("")}</dl>
    <p>${energyMessage(energy)}</p></section>`;
}
const bidMath = () => t(
  "Contribution if won is the order quantity times the unit price less unit cost. The proposed offer adds the premium to the price and the added cost to unit cost. Multiply each contribution by its assumed chance of winning, then subtract the baseline from the proposal and deduct upfront spend. The zero-premium case holds the proposed chance of winning fixed.",
  "接單後的邊際貢獻為訂單數量乘以單價與單位成本的差額。新方案將加價計入單價，另將增加的成本計入單位成本。各方案的邊際貢獻乘以假設接單機率後，以新方案減去原方案，再扣前期投入。不加價試算保持新方案接單機率不變。");
function bidWarnings(bid) {
  const warnings = [];
  if (latest().draft.bid.offerBps === 0) warnings.push(t(
    "At a 0% chance of winning, increasing the price cannot recover upfront spending.",
    "接單機率為 0% 時，無論提高多少價格，都無法藉此收回前期投入。"));
  if (bid.maxSpend != null && Number(bid.maxSpend) < 0) warnings.push(t(
    "No positive budget at these odds. The proposal falls short even before upfront spending.",
    "依目前接單機率，尚未扣除前期投入就已低於原方案，沒有可投入的預算。"));
  if (bid.requiredWinPct != null && Number(bid.requiredWinPct) > 100) warnings.push(t(
    "No break-even at this price. It would take more than a 100% chance of winning.",
    "以此價格無法損益平衡，所需的接單機率超過 100%。"));
  return warnings;
}
function bidAmount({draft,result}, key) {
  if (key === "requiredPremium" && draft.bid.offerBps === 0) return t("No effect","加價無效");
  const values = bidInputs.includes(key) ? draft.bid : result.bid;
  return amount(key, values[key], draft.currency);
}
function bidPanel(review) {
  const {draft,result} = review;
  const draw = k => `<dd data-bid="${k}">${bidAmount(review,k)}</dd>`;
  const rows = keys => `<dl>${keys.map(k => `<div><dt>${label(k)}</dt>${draw(k)}</div>`).join("")}</dl>`;
  const entered = bidInputs.some(k => draft.bid[k] != null);
  return `<section class="guide offer" id="costs">
    <h2>${t("Would the offer pay off?","新方案划算嗎？")}</h2>
    ${entered ? `<dl class="headline"><dt>${label("incrementalNet")}</dt>${draw("incrementalNet")}</dl>
      ${rows(["parityNet","ifLost"])}` : `<p>${t(
        "Compare one order at the current terms with a proposed offer. Test whether the upfront spend pays off if the buyer pays no premium.",
        "以一筆訂單比較原方案與新方案，試算買方不加價時能否收回前期投入。")}</p>`}
    <div class="row"><button id="money">${icon("edit")} ${t("Set offer assumptions","設定報價假設")}</button></div>
    ${entered ? `<h3>${t("Break-even terms","損益平衡條件")}</h3>
      ${rows(["requiredPremium","requiredWinPct","maxSpend"])}
      ${bidWarnings(result.bid).map(w => `<p class="warning">${w}</p>`).join("")}
      <p class="note">${t("The minimum premium holds win probability fixed. The minimum probability holds price fixed. A positive expected gain before upfront spend sets the limit on what you can invest to break even.",
        "最低加價試算固定接單機率，最低接單機率試算則固定新方案價格。扣除前期投入前的預期增益若為正值，即為損益平衡時的前期投入上限。")}</p>
      <h3>${t("One order before upfront spend","單筆訂單，未扣前期投入")}</h3>
      ${rows(["units","baseBps","baseContribution","offerBps","offerContribution","basis"])}` : ""}
    <p class="note bid-limits">${bidLimits()}</p>
    <details><summary>${t("Prices, costs and calculation","價格、成本及算法")} · ${esc(draft.currency)}</summary>
      ${rows(["price","unitCost","extraCost","premium","investment"])}<p>${bidMath()}</p></details>
  </section>`;
}
const checkName = id => id === "balance" ? label(id) : pair(profile().checks.find(c => c.id === id).label);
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
  if (buyer()) {
    for (const k of energyFields) {
      const show = ({result}) => amount(k,result.energy[k]);
      if (show(previous) !== show(current)) diff(label(k),show(previous),show(current));
    }
    const state = ({result}) => quantityStatus(result.energy);
    if (state(previous) !== state(current)) diff(label("balance"),state(previous),state(current));
    else same.push(label("balance"));
  }
  for (const k of buyer() ? [...bidInputs,...bidOutputs] : ["total","breakEvenPct","netLow","netHigh"]) {
    const show = review => buyer() ? bidAmount(review,k) : amount(k,review.result.money[k],review.draft.currency);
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
    ...(record.quantity == null ? [] : [`${number(record.quantity)} kWh`]),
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
// Keep the visible answer, print view and text file on the same assessed revision.
function executive(brief) {
  const {supported,total,reviewed,calculated} = brief.support;
  const count = t(`${supported} of ${total} checks supported`, `共 ${total} 項，${supported} 項有佐證`);
  const split = buyer() ? t(` · ${reviewed} by review, ${calculated} by calculation`,
    ` · 人工審查 ${reviewed} 項，計算 ${calculated} 項`) : "";
  const alternate = brief.answer === "yes" && !brief.historicalOnly
    ? t("If support changes","若佐證有變") : t("Fallback","備案");
  return {
    question:pair(brief.question), headline:pair(brief.headline), reason:pair(brief.reason),
    support:count + split + (brief.taskCount>1 ? t(` · ${brief.taskCount} open tasks`,` · ${brief.taskCount} 項待辦`) : ""),
    next:`<strong>${t("Next","下一步")} · ${pair(brief.owner)}</strong>\n${pair(brief.nextStep)}`,
    consequence:pair(brief.consequence),
    fallback:`<strong>${alternate}</strong> · ${pair(brief.fallback)}`,
    watch:pair(brief.watch)
  };
}
function historyNotice() {
  if (archive.version === policy.version) return t(
    "Legacy file · Revisions are unlinked. Check the original file before relying on the sequence.",
    "舊版檔案 · 歷次修訂未串連。引用修訂順序前，請比對原始檔案。");
  if (archive.legacy) return t(
    `Linked copy · The first ${archive.legacy.count} revisions came from an unlinked file. Verify the original sequence separately.`,
    `已串連的副本 · 前 ${archive.legacy.count} 次修訂來自未串連的舊檔。請另行核對原始修訂順序。`);
  return t("Linked revisions · Keep a trusted copy to detect replacement. Files are unsigned.",
    "歷次修訂已串連 · 檔案未經簽署，請保留可信的備份以核對是否遭替換。");
}
function assessment() {
  const current = latest(), {result, draft} = current;
  const {brief} = result, summary = executive(brief);
  const open = result.checks.filter(c => c.state !== "yes" && c.id !== "balance");
  desk.innerHTML = `${example ? `<p class="fiction"><strong>${t("Fictional example","虛構案例")}</strong>
    ${t("Add a dated reference to see how the decision changes. Choose New for your own proposal.",
      "加入附日期的引用資料，查看結果如何改變。請選「新提案」開始自己的審查。")}</p>` : ""}
    ${archive.version === policy.version || archive.legacy ?
      `<p id="legacy-warning" class="trace">${historyNotice()}</p>` : ""}
    <section class="summary" id="outcome" data-status="${esc(result.status)}"
      data-answer="${esc(brief.answer)}" data-assessment="${esc(result.digest)}">
      <div class="verdict">
        <span class="kicker">${revisionName(revisions.length-1)} · ${label("cutoff")} ${esc(draft.cutoff)}</span>
        <p class="question">${summary.question}</p>
        <h1>${summary.headline}</h1>
        <p class="reason">${summary.reason}</p>
        <p class="support">${summary.support}</p>
      </div>
      <div class="response">
        <p class="next">${summary.next}</p>
        <p class="consequence">${summary.consequence}</p>
      </div>
      <div class="plan">
        <p class="fallback">${summary.fallback}</p>
        <p class="watch">${summary.watch}</p>
      </div>
      <div class="info spread">
        <div><h3>${esc(draft.object)}</h3>
          <p>${esc(draft.entity)} · ${esc(draft.site)} · ${label("owner")} ${esc(draft.owner)} · ${label("date")} ${esc(draft.date)}</p></div>
        <button id="edit" class="quiet">${icon("edit")} ${t("Revise proposal","修改提案")}</button>
      </div>
      <div class="limits">
      ${result.excluded.length ? `<div id="excluded" data-count="${result.excluded.length}">
        <strong>${excludedTitle(result)}</strong>
        <p>${t("At this cutoff","截止日當時")} · ${status(result.status)} · ${pair(result.available)}</p>
        <ul>${excludedLines(result).map(line => `<li>${line}</li>`).join("")}</ul></div>` : ""}
      ${open.length ? `<div class="gaps">${open.map(c =>
        `<a href="#finding-${esc(c.id)}">${checkName(c.id)} · ${finding(c)}</a>`).join("")}</div>` : ""}
      ${buyer() ? `<details><summary>${t("Private preparation only · Review limits","僅供內部準備 · 審查限制")}</summary>
        <p>${buyerScope()}</p><p>${limits()}</p></details>`
        : `<p class="note">${t("This result relies on your assessment of the evidence. The decision owner must authorize any action.",
          "此結果依據你對證據的判讀。執行前仍須由決策負責人核准。")}</p>`}</div>
      ${buyer() ? balance(result) : ""}
    </section>
    <nav class="jump"><a href="#checks">${t("Evidence","證據")}</a>
      <a href="#costs">${buyer() ? t("Offer","報價") : t("Costs","成本")}</a><a href="#outputs">${t("Brief","摘要")}</a></nav>
    <div class="grid">
      <section class="panel" id="checks"><h2>${t("What the evidence shows","證據審查結果")}</h2>
        ${comparison()}${profile().checks.map(evidence).join("")}
      </section>
      <aside class="stack">
        ${buyer() ? bidPanel(current) : costs(current)}
        <section class="panel" id="outputs">
          <h2>${t("Decision brief","決策摘要")}</h2>
          <div class="row"><button id="brief" class="primary">${icon("save")} ${t("Download brief","下載摘要")}</button>
          <button id="print">${t("Print / PDF","列印 / PDF")}</button>
          <button id="brief-json">${t("Brief JSON","摘要 JSON")}</button></div>
          <p class="note">${t("The JSON brief includes proposal details and estimates. Keep it private. Use Save JSON above to reopen the full review.",
            "摘要 JSON 包含提案細節和估算，請妥善保管。若要日後重新開啟完整審查，請使用上方的「儲存 JSON」。")}</p>
          <p class="note">${limits()}</p>
          ${buyer() ? `<p class="trace">${disclosure()}</p>` : ""}
          ${referenceList(result.standards)}
          <p id="history-note" class="note">${historyNotice()}</p>
          ${archive.head ? `<details><summary>${t("Revision history digest","修訂歷程雜湊值")}</summary><code>${esc(archive.head)}</code></details>` : ""}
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
  const quantity = buyer() && {boundary:"coveredKwh", power:"qualifiedKwh"}[key];
  showEditor(`<form id="record" autocomplete="off" data-key="${esc(key)}">
    <span class="kicker">${pair(check.owner)}</span>
    <h2 id="dialog-title">${pair(check.label)}</h2><p>${pair(check.ask)}</p>
    <p class="sub">${esc(draft.object)} · ${esc(draft.site)} · ${esc(draft.date)}</p>
    ${quantity ? `<p class="trace">${label(quantity)} · ${amount(quantity,draft.energy[quantity])}</p>` : ""}
    <div class="fields">
      <label>${label("state")}<select name="state" required>
      <option value="">${t("Choose a finding","選擇判讀結果")}</option>
      ${["yes","no","unknown","withdrawn"].map(value => `<option value="${value}">${status(value)}</option>`).join("")}
      </select></label>
      ${input("recorded", "")}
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
    <h2 id="dialog-title">${buyer() ? t("Offer assumptions","報價假設") : t("Cost assumptions","成本假設")}</h2>
    <p>${buyer() ? t(
      "Use one order and one currency. Enter amounts to four decimal places. Leave unknowns blank. Enter zero for no price premium.",
      "各方案以同一筆訂單、同一幣別試算。金額最多填四位小數，未知請留白。不加價請填零。")
      : t("Estimate the loss you could avoid if one event occurred. Use whole currency units for every amount. Leave unknown figures blank.",
      "估計一次事件發生時可避免的損失。金額以整元填寫，未知數值請留白。")}</p>
    <div class="fields">
      <label class="${buyer() ? "" : "full"}">${label("currency")}<select name="currency">
      ${["TWD","USD"].map(c => `<option ${c === draft.currency ? "selected" : ""}>${c}</option>`).join("")}
      </select></label>
      ${buyer() ? `${bidInputs.slice(0,5).map(k => input(k,draft.bid[k])).join("")}
      ${input("investment", draft.bid.investment, {full:true,hint:t("Paid even if the order is lost","未接單仍需支付")})}
      <p class="full sub">${t("Upfront spend applies even if you lose. Estimate each chance of winning independently, from 0% to 100%.",
        "即使未接單也會發生前期費用。請分別估計兩個方案的接單機率，範圍為 0% 至 100%。")}</p>
      ${input("baseBps",draft.bid.baseBps)}${input("offerBps",draft.bid.offerBps)}
      ${input("basis", draft.bid.basis, {full:true,hint:t("Optional · cite assumptions or evidence","選填，請列明假設或佐證")})}`
      : `${numeric.slice(0,4).map(k => input(k,draft[k])).join("")}
      <p class="full sub">${t("How far might the measure lower the probability of the event? A drop from 8% to 5% equals 3 percentage points (pp).",
        "這項措施可使事件發生機率降低多少？機率從 8% 降到 5%，降幅為 3 個百分點。")}</p>
      ${numeric.slice(4).map(k => input(k,draft[k])).join("")}`}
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
  const summary = executive(result.brief);
  section(summary.question, [
    `<strong>${summary.headline}</strong> · ${summary.reason}`, summary.support,
    summary.next, summary.consequence, summary.fallback, summary.watch
  ]);
  section(pair(profile().title), [
    `${label("cutoff")} ${esc(draft.cutoff)} · <strong>${status(result.status)}</strong>`,
    ...(result.excluded.length ? [pair(result.available)] : []), limits(),
    ...(buyer() ? [buyerScope(), disclosure()] : []),
    ...identity.map(k => `${label(k)} · ${esc(draft[k])}`)
  ]);
  if (result.excluded.length) section(excludedTitle(result), [
    t("This review excludes the following later evidence.","本次審查未採計以下較晚登錄的證據。"), ...excludedLines(result)]);
  if (buyer()) section(label("balance"), [
    quantityStatus(result.energy),
    energyFields.map(k => `${label(k)} · ${amount(k,result.energy[k])}`).join("\n"),
    energyMessage(result.energy)]);
  section(t("Evidence","佐證資料"), profile().checks.map(c => {
    const check = result.checks.find(r => r.id === c.id);
    return [`<strong>${pair(c.label)} · ${finding(check)}</strong> · ${pair(c.owner)}`, pair(c.ask),
      ...check.refs.map(esc)].join("\n");
  }));
  if (revisions.length > 1) section(`${revisionName(baseline)} → ${revisionName(revisions.length-1)}`, changes());
  if (buyer()) section(t("Offer comparison","報價比較"), [
    `${label("currency")} · ${esc(draft.currency)}`,
    bidInputs.map(k => `${label(k)} · ${bidAmount(latest(),k)}`).join("\n"),
    bidOutputs.map(k => `${label(k)} · ${bidAmount(latest(),k)}`).join("\n"),
    ...bidWarnings(result.bid), bidMath(), bidLimits()
  ]);
  else section(t("Cost assumptions","成本假設"), [
    `${label("currency")} · ${esc(draft.currency)}`,
    numeric.map(k => `${label(k)} · ${amount(k,draft[k],draft.currency)}`).join("\n"),
    ["total","breakEvenPct","netLow","netHigh"].map(k =>
      `${label(k)} · ${amount(k,result.money[k],draft.currency)}`).join("\n"),
    costMeaning(result.money), formula(), uncertainty()
  ]);
  section(t("Scope and sources","範圍與來源"), [
    pair(profile().scope), edition(result.editionFrom),
    ...result.standards.map(s => `${pair(s.title)} · ${pair(s.role)}\n${esc(s.url)}`),
    `${policyLabel()} · ${revisionName(revisions.length-1)} · ${esc(result.digest)}`,
    historyNotice(),
    `${archive.head ? t("Revision history digest","修訂歷程雜湊值") : t("Legacy checksum","舊檔校驗碼")} · ${esc(archive.head ?? archive.checksum)}`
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
// Packet serialization only. On replay the service checks the links, all native
// assessments, the original bindings and any imported legacy prefix.
async function workspace(entries, fictional) {
  const legacy = archive?.version === policy.version
    ? {count:archive.history.length, checksum:archive.checksum} : archive?.legacy ?? null;
  const version = policy.packetVersion;
  const history = archive?.version === version ? archive.history.slice() : [];
  let head = archive?.head ?? null;
  for (const {draft,result} of entries.slice(history.length)) {
    const revision = await checksum([version, policy.version, fictional, legacy, head, result.digest]);
    history.push({draft, digest:result.digest, previous:head, revision});
    head = revision;
  }
  const body = {version, policy:policy.version, example:fictional, legacy, history, head};
  return {...body, checksum:await checksum(body)};
}
const maxBytes = 16 * 1024 * 1024;
function save() {
  download(`decision-${selected}-${revisions.length}.json`, JSON.stringify(archive), "application/json");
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
  if (loaded.some(r => r.draft.profile !== loaded[0].draft.profile ||
      r.result.brief?.assessment !== r.result.digest)) throw archiveError;
  // Replace the current workspace only after every earlier draft has replayed.
  selected = loaded[0].draft.profile;
  example = packet.example;
  archive = packet;
  revisions = loaded;
  baseline = Math.max(0, revisions.length-2);
  unsaved = false;
  render();
  window.scrollTo(0,0);
}
const record = (draft, inputs) => request("/api/decision-record", {draft, ...inputs});
function empty() {
  const blank = keys => Object.fromEntries(keys.map(k => [k,null]));
  return {profile:selected, currency:"TWD", ...blank(numeric), records:[],
    ...(buyer() ? {bid:blank(bidInputs), energy:blank(quantities)} : {})};
}
async function assess(draft, fictional = false) {
  if (revisions.length >= 50) throw [
    "This file has reached 50 reviews. Save a copy and start a new proposal.",
    "此檔案已達 50 次審查。請先儲存檔案，再開始新提案。"];
  const result = await evaluate(draft, fictional);
  if (result.brief?.assessment !== result.digest) throw serviceError;
  if (result.digest === latest()?.result.digest) {
    if (modal.open) modal.close();
    return;
  }
  const next = [...revisions, {draft,result}];
  const packet = await workspace(next, latest() ? example : fictional);
  const json = JSON.stringify(packet);
  if (new Blob([json]).size > maxBytes) throw [
    "Another review would exceed 16 MiB. Save this file and start a new proposal.",
    "再新增一次審查將超過 16 MiB。請先儲存檔案，再開始新提案。"];
  if (archive?.version === policy.version && !confirm(t(
    "Add this revision to a linked copy? Keep the original file. Earlier revisions were unlinked.",
    "要將此次修訂加入串連副本嗎？請保留原始檔案，先前的修訂未串連。"))) return;
  archive = packet;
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
  if (form.id === "assumptions" || (form.id === "proposal" && buyer())) {
    const keys = form.id === "proposal" ? quantities : buyer() ? bidInputs : numeric;
    for (const k of keys) {
      if (!values[k]) values[k] = null;
      else if (bidInputs.includes(k) && k !== "units" && !k.endsWith("Bps")) {
        // Preserve the exact decimal string supplied by the user.
        if (k !== "basis") values[k] = values[k].replace(/^0+(?=\d)/, "");
      }
      else {
        const n = Number(values[k]);
        values[k] = k.endsWith("Bps") ? Math.round(n*100) : n;
        if (!Number.isSafeInteger(values[k])) throw ["Use smaller whole amounts.","請輸入較小的整數金額。"];
      }
    }
    if (buyer()) {
      const group = form.id === "proposal" ? "energy" : "bid";
      values[group] = Object.fromEntries(keys.map(k => [k,values[k]]));
      for (const k of keys) delete values[k];
    }
  }
  return assess({...draft,...values});
}

async function fictionalExample() {
  const day = n => new Date(Date.now()+n*86400000).toISOString().slice(0,10);
  const examples = {
    equipment: [`Tool 8 · build R2 · Line 3 network`, `設備 8 · R2 版 · 產線 3 網路`],
    design: [`Library R2 · drawing 8 · validation by Team B`, `元件庫 R2 · 圖稿 8 · 由乙組驗證`],
    milestone: [`Trial 8 · permit 24 · ${day(10)} → ${day(25)}`, `試運轉 8 · 許可 24 · ${day(10)} → ${day(25)}`],
    buyer: [`Housing · Global manufacturing · FY${day(0).slice(0,4)} · Request 8`,
      `機殼 · 全球生產範圍 · ${day(0).slice(0,4)} 年度 · 採購需求 8`]
  };
  const draft = {
    ...empty(), entity:t("Fictional works","虛構工廠"),
    site:buyer() ? t("All covered sites","全部相關廠區") : t("North plant","北廠"),
    object:t(...examples[selected]), owner:t("Lin Wei","林瑋"), date:day(7), cutoff:day(0),
    ...(buyer() ? {
      energy:{coveredKwh:1200000, qualifiedKwh:900000},
      bid:{units:10000, price:"100", unitCost:"80", extraCost:"2", premium:"0", investment:"10000",
        baseBps:4000, offerBps:5000, basis:t("Fictional estimates for a single order","單筆訂單的虛構估計")}
    } : {cost:25000, delayDays:2, dailyCost:7500, exposure:1000000, lowBps:200, highBps:700})
  };
  // Leave one material question unanswered. Nothing in the example grants authority.
  for (const c of profile().checks.filter((_,i) => i !== (buyer() ? 3 : 1))) {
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
    for (const k of quantities) delete values[k];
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
      archive = null;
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
    case "brief-json":
      download(`decision-brief-${selected}-${revisions.length}.json`,
        JSON.stringify(latest().result.brief, null, 2), "application/json");
      break;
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
  const query = new URLSearchParams(location.search).get("profile");
  if (policy.profiles.some(p => p.id === query)) selected = query;
  render();
}, t("Opening workspace…","正在開啟工作區…"));
