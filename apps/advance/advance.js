"use strict";
const $ = id => document.getElementById(id);
const {views, needs} = JSON.parse($("book").textContent);
const dates = views.map(v => v.result.cutoff);
const amount = minor => (minor / 100).toLocaleString("en-US");
const url = (date, zh) => "?date=" + date + (zh ? "&lang=zh-Hant" : "");
const text = (id, value) => { $(id).textContent = value; };
function add(parent, tag, value, className) {
  const child = document.createElement(tag);
  if (value) child.textContent = value;
  if (className) child.className = className;
  parent.append(child);
  return child;
}

// Brief labels for policy questions. The findings, evidence, date and
// bilingual questions themselves come from the prepared result.
const names = {
  identity: ["Seller identity", "賣方身分"],
  ownership: ["Ownership and control", "所有權與控制權"],
  restrictions: ["Restrictions", "交易限制"],
  conduct: ["Integrity and conflicts", "誠信與利益衝突"],
  capacity: ["Capacity to deliver", "履約能力"],
  operations: ["Service continuity", "營運持續性"],
  exposure: ["Outstanding balance", "未結清餘額"],
  recourse: ["Recovery rights", "追償權利"],
  provider: ["Provider permissions", "支付機構許可"],
  account: ["Account confirmation", "帳戶確認"],
  discharge: ["Settlement of debt", "債務清償"],
  authority: ["Internal authority", "內部權限"]
};

// Suggested review roles for this simulation only. These are separate from
// the supplied reviewer assertions and the evaluated handoff owner.
const roles = {
  identity: ["Procurement", "採購"],
  operations: ["Operations", "營運"],
  capacity: ["Credit", "信用審查"],
  authority: ["Finance", "財務"],
  ownership: ["Compliance", "法遵"],
  restrictions: ["Compliance", "法遵"],
  conduct: ["Compliance", "法遵"],
  exposure: ["Treasury", "資金調度"],
  account: ["Treasury", "資金調度"],
  recourse: ["Legal", "法務"],
  discharge: ["Legal", "法務"],
  provider: ["Compliance", "法遵"]
};

function checks(native, t) {
  const groups = $("groups");
  groups.replaceChildren();
  const changed = new Set(native.comparison?.changed.map(row => row.key));
  const sections = [
    [f => changed.has(f.ruleId), t("reopened", "項重審")],
    [f => f.evaluation === "unresolved" && !changed.has(f.ruleId), t("still open", "項仍待查")],
    [f => f.evaluation === "satisfied", native.comparison ? t("retained support", "項仍有佐證") : t("supported", "項有佐證")]
  ];
  for (const [include, label] of sections) {
    const rows = native.findings.filter(include);
    if (!rows.length) continue;
    const group = add(groups, "details");
    add(group, "summary", rows.length + " " + label);
    for (const finding of rows) {
      const id = finding.ruleId.split(".")[1];
      const detail = add(group, "details");
      add(detail, "summary", finding.locator.split(" ")[0] + " · " + t(...names[id]));
      add(detail, "p", t(...finding.question));
      add(detail, "p", t("Suggested reviewer · ", "建議審查單位 · ") + t(...roles[id]));
      add(detail, "p", t("Policy guidance · ", "政策指引 · ") + t(...needs[id]));
      const match = {matched: t("matches", "相符"), "wrong-scope": t("different terms", "條件不符")};
      for (const [name, lane] of [[t("Scope", "範圍"), finding.scopeReview], [t("Evidence", "佐證"), finding.evidenceReview]]) {
        const record = lane.latest[0];
        const p = add(detail, "p", "", "reference");
        add(p, "strong", name + " · " + match[lane.fit]);
        add(p, "br");
        p.append(t("Recorded ", "登錄於 "), record.recorded, " · ", record.state === "yes" ? t("Yes", "是") : record.state);
        if (record.validThrough) {
          add(p, "br");
          p.append(t("Stated expiry ", "註明期限 "), record.validThrough);
        }
        add(p, "br");
        add(p, "span", record.ref).lang = "en";
      }
    }
  }
}

function figure(exposure, t) {
  const e = exposure;
  text("caption", t("Gross exposure", "預付款曝險總額") + " · " + e.currency);
  text("gross", amount(e.grossMinor));
  // Use the same visual scale across dates. The evaluator supplies the
  // gross, limit comparison and excess in integer cents.
  const maximum = Math.max(...views.map(v => v.result.native.advanceReview.exposure.grossMinor));
  const percent = n => 100 * n / maximum + "%";
  $("outstanding").style.width = percent(e.existingMinor);
  $("proposed").style.left = percent(e.existingMinor);
  $("proposed").style.width = percent(e.advanceMinor);
  $("excess").style.left = $("tick").style.left = percent(e.limitMinor);
  $("excess").style.width = percent(e.minimumExcessMinor);
  text("existing", amount(e.existingMinor) + t(" outstanding", " 未結清"));
  text("advance", amount(e.advanceMinor) + t(" proposed", " 擬預付"));
  text("limit", t("Buyer limit ", "買方上限 ") + amount(e.limitMinor) + "  ·  " +
    (e.limitStatus === "within" ? t("Within limit", "未超額") : t("Over by ", "超額 ") + amount(e.minimumExcessMinor)));
  text("guarantee", t("Under this policy, the claimed USD " + amount(e.claimedGuaranteeMinor) + " guarantee leaves gross exposure unchanged.",
    "依此政策，所稱的 " + amount(e.claimedGuaranteeMinor) + " 美元保證無法抵減曝險總額。"));
}

function brief(result, t, date) {
  const {native, status, historicalOnly} = result;
  const count = native.excludedLaterSnapshots;
  const latest = views.at(-1).result;
  $("history").hidden = !historicalOnly;
  text("fresh", t("History only.", "僅供回顧。"));
  text("later", t(count + " newer snapshot" + (count === 1 ? "." : "s."), "另有 " + count + " 筆較新的交易版本。"));
  text("latest", t("See ", "查看 ") + date(latest.cutoff) + " · USD " + amount(latest.native.advanceReview.exposure.grossMinor) + t(" gross →", " 總額 →"));
  $("brief").dataset.status = status;
  const label = {
    "human-review": t("Human review", "人工審查"),
    investigate: t("Investigate", "補查"),
    hold: t("Hold", "暫緩")
  };
  text("status", date(result.cutoff, true) + "   /   " + label[status]);
  const kept = native.counts.satisfied;
  if (status === "human-review") {
    text("headline", t(kept + " checks had support.", kept + " 項查核都有佐證。"));
    text("reason", t("The original instruction named the seller as payee. The proposal qualified for human review under the buyer’s policy.",
      "原付款指示指定賣方收款。依買方政策，當時的提案符合送交人工審查的條件。"));
    text("review", t("The reviewer’s records covered that account and instruction. They did not authorize a payment.",
      "審查紀錄涵蓋當時的帳戶與付款指示，並未授權付款。"));
  } else if (status === "investigate") {
    const reopened = native.comparison.changed.length;
    text("headline", t(reopened + " checks reopened.", reopened + " 項需要重審。"));
    text("reason", t("The supplier named an affiliate as payee and changed the account and instruction. The evidence still covered " + kept + " checks.",
      "供應商改由關係企業收款，也更換了帳戶和付款指示。" + kept + " 項查核仍有佐證。"));
    text("review", t("Treasury needed independent confirmation of the new account and instruction. Legal needed proof that paying the affiliate would settle the debt.",
      "財務人員當時須透過獨立管道確認新帳戶及付款指示。法務也須查明付款給關係企業能否清償債務。"));
  } else {
    const current = amount(native.advanceReview.exposure.advanceMinor);
    const prior = amount(native.comparison.previousAdvanceReview.exposure.advanceMinor);
    const excess = amount(native.advanceReview.exposure.minimumExcessMinor);
    text("headline", t("Hold the advance.", "暫緩這筆預付款。"));
    text("reason", t("Raising the advance from USD " + prior + " to USD " + current + " puts gross exposure USD " + excess + " over the limit. Resolving all " + result.open.length + " open checks would leave the excess.",
      "預付款從 " + prior + " 調高至 " + current + " 美元後，曝險總額超出買方上限 " + excess + " 美元。即使補齊全部 " + result.open.length + " 項佐證，仍然超額。"));
    text("review", t("Treasury also needs independent confirmation of the affiliate’s account and instruction. Legal must confirm that payment would settle the debt.",
      "財務人員仍須透過獨立管道核對關係企業的帳戶與付款指示。法務須確認付款能否清償債務。"));
  }
  figure(native.advanceReview.exposure, t);
  text("owner", t(...result.owner));
  text("next", t(...result.nextStep));
}

function metadata(result, t) {
  const {native} = result;
  const [source] = native.sources;
  const snapshot = native.context.advances.at(-1);
  const previous = native.context.advances.at(-2);
  const transition = key => native.advanceReview.changedFields.includes(key)
    ? previous[key] + " → " + snapshot[key] : snapshot[key];
  const terms = $("terms");
  $("metadata").querySelector("summary").textContent = t("Payment details, source and limits", "付款明細、來源與限制");
  terms.replaceChildren();
  for (const [label, value] of [
    [t("Buyer and site", "買方與據點"), native.context.entity + " · " + native.context.site],
    [t("Seller and contract", "賣方與合約"), snapshot.supplierId + " · " + snapshot.contractRef],
    [t("Payee", "收款人"), transition("beneficiaryId")],
    [t("Account token", "帳戶代碼"), transition("accountToken")],
    [t("Payment instruction", "付款指示"), transition("instructionRef")],
    [t("Provider", "支付機構"), snapshot.providerId],
    [t("Proposed advance", "擬預付款") + " · USD", (native.advanceReview.changedFields.includes("exposure")
      ? amount(previous.exposure.advanceMinor) + " → " : "") + amount(snapshot.exposure.advanceMinor)],
    [t("Payment date", "預定付款日"), result.actionDate],
    [t("Review cutoff", "審查截止日"), result.cutoff],
    [t("Later snapshots", "後續交易版本"), String(native.excludedLaterSnapshots)],
    [t("Later assertions", "後續審查紀錄"), String(native.excludedLater)],
    [t("Policy edition", "政策版本"), source.edition],
    [t("Catalog record SHA-256", "目錄紀錄 SHA-256"), source.sha256],
    [t("Handoff", "轉交方向"), result.handoff],
    [t("Visible packet SHA-256", "可見資料 SHA-256"), native.visiblePacketSha256],
    [t("Full packet SHA-256", "完整資料 SHA-256"), result.packetSha256],
    [t("Result digest", "結果摘要值"), result.digest]
  ]) {
    add(terms, "dt", label);
    const valueNode = add(terms, "dd");
    if (value.length === 64) add(valueNode, "code", value);
    else valueNode.textContent = value;
  }
  text("limits", t("This fictional buyer’s policy covers A01–A12 and a gross limit in USD. Lean evaluates the supplied assertions. Python checks the terms, dates and amounts. WSE does not query banks or sanctions lists, authenticate records or establish legal recovery. Suggested roles carry no authority.",
    "範例僅涵蓋虛構買方政策的 A01 至 A12 及美元總額上限。Lean 評估所提供的審查紀錄，Python 核對條件、日期及金額。WSE 不查詢銀行或制裁名單，無法鑑別紀錄真偽或認定依法可追回款項。建議的分工不代表授權。"));
  $("policy").href = source.url;
  text("policy", t("Read the illustrative buyer policy", "閱讀買方政策範例"));
}

function file(id, title, record, cutoff, t) {
  const detail = $(id);
  const link = detail.nextElementSibling;
  const value = JSON.stringify(record, null, 2) + "\n";
  detail.querySelector("summary").textContent = title;
  const pre = detail.querySelector("pre");
  pre.textContent = value;
  pre.setAttribute("aria-label", title);
  pre.scrollTop = 0;
  if (link.href) URL.revokeObjectURL(link.href);
  link.href = URL.createObjectURL(new Blob([value], {type: "application/json"}));
  link.download = "advance-" + cutoff + "-" + id + ".json";
  link.textContent = t("Download", "下載");
  link.setAttribute("aria-label", link.textContent + " " + title);
}

function show() {
  const query = new URLSearchParams(location.search);
  const zh = query.get("lang") === "zh-Hant";
  const t = (en, tw) => zh ? tw : en;
  const selected = dates.indexOf(query.get("date"));
  const {request, result} = views[selected < 0 ? 1 : selected];
  const date = (day, year = false) => {
    const [yyyy, mm, dd] = day.split("-");
    return t(dd + " Dec" + (year ? " " + yyyy : ""), (year ? yyyy + " 年 " : "") + mm + " 月 " + dd + " 日");
  };
  document.documentElement.lang = t("en", "zh-Hant");
  $("home").href = "../" + t("", "?lang=zh-Hant");
  $("lang").href = url(result.cutoff, !zh);
  $("lang").lang = t("zh-Hant", "en");
  text("lang", t("繁體中文", "English"));
  text("context", t("Treasury   /   Simulation   ·   Order 42", "資金調度   /   模擬案例   ·   訂單 42"));
  text("title", result.native.advanceReview.thirdPartyPayee
    ? t("Can we prepay the supplier’s affiliate?", "預付款能改付關係企業嗎？")
    : t("Can we prepay the supplier?", "能預付貨款給供應商嗎？"));
  document.title = $("title").textContent + " · " + date(result.cutoff, true) + " · WSE";
  text("scope", t("Proposed payment on " + date(result.actionDate, true) + ". Only an authorized person can release funds.",
    "預定於 " + date(result.actionDate, true) + " 付款。僅限有權人員另行核准撥款。"));
  $("dates").setAttribute("aria-label", t("Choose a review date in December 2026", "選擇 2026 年 12 月的審查日期"));
  const titles = [t("Supplier", "原收款人"), t("New payee", "改收款人"), t("Increase", "調高金額")];
  document.querySelectorAll("#dates a").forEach((a, index) => {
    const day = dates[index];
    a.href = url(day, zh);
    a.querySelector("time").dateTime = day;
    a.querySelector("time").textContent = date(day);
    a.querySelector("strong").textContent = titles[index];
    if (day === result.cutoff) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  $("latest").href = url(dates.at(-1), zh);
  brief(result, t, date);
  text("treasury", t("What would the buyer still need to check for a USD 40,000 advance? →",
    "若要預付 4 萬美元，買方還要查核什麼？ →"));
  $("treasury").href = "../treasury/" + t("", "zh-Hant.html") + "#cap/summary";
  text("checks-title", t("Which checks still have support?", "哪些查核仍有佐證？"));
  text("basis", t("The buyer’s policy sets the questions. A simulated reviewer supplied the scope and evidence records. Open a check to compare them.",
    "查核問題來自買方政策，適用範圍與佐證紀錄由模擬審查者提供。展開各項即可對照。"));
  checks(result.native, t);
  metadata(result, t);
  text("files-title", t("Inspect this review", "檢視本次審查"));
  text("files-note", t("The input includes all three versions. The cutoff selects what the evaluator could use. Both files come from the same prepared run.",
    "輸入檔包含三個交易版本。截止日決定評估時可採用哪些資料。兩個檔案來自同一次預先執行的審查。"));
  file("input", t("Input JSON", "輸入 JSON"), request, result.cutoff, t);
  file("output", t("Result JSON", "結果 JSON"), result, result.cutoff, t);
  $("command").querySelector("summary").textContent = t("Replay the downloaded input after local setup", "在本機完成安裝後重現下載的案件");
  $("command").querySelector("code").textContent = "python -m wse.route " + $("input").nextElementSibling.download;
  text("replay", t("Replay locally", "在本機重現"));
  text("directory", t("Explore the standards", "瀏覽準則"));
  $("directory").href = "../standards/?task=advance" + t("", "&lang=zh-Hant");
  text("timing", t("These records use calendar dates. A meeting on the same day needs the time of receipt.",
    "本案例僅記錄日期。若同日開會，還須查明幾點收到資料。"));
  text("receipt", t("Compare receipt times in another example →", "另看收件時間比對範例 →"));
  $("receipt").href = "../receipt/" + t("", "?lang=zh-Hant");
  document.querySelector("main").hidden = false;
}

// Native links also work when opened in a new tab or copied. Keep selection,
// language and downloads together on Back, Forward and reload.
document.querySelectorAll("[data-view]").forEach(a => a.addEventListener("click", event => {
  if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  if (location.href !== a.href) {
    try { history.pushState(null, "", a.href); }
    catch { location.assign(a.href); return; }
    show();
  }
  if (a === $("latest")) document.querySelector("#dates [aria-current]").focus();
}));
window.addEventListener("popstate", show);
show();
