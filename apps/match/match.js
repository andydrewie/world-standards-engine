"use strict";
const $ = id => document.getElementById(id);
const book = JSON.parse($("book").textContent);
const dates = book.lot.views.map(view => view.result.cutoff);
const lastDate = dates.at(-1);
const url = (key, day, zh) => "?case=" + key + "&date=" + day + (zh ? "&lang=zh-Hant" : "");
const text = (id, value) => { $(id).textContent = value; };
const current = finding => finding.records.find(r => r.disposition === "current");
const money = value => "NT$" + value.toLocaleString("en-US");
const compact = (value, t) => t("NT$" + value / 1e6 + "m", value / 1e4 + " 萬元");
const date = (day, t, year = false) => new Intl.DateTimeFormat(t("en-GB", "zh-TW"), {
  year: year ? "numeric" : undefined, month: "short", day: "numeric", timeZone: "UTC"
}).format(new Date(day));

function add(parent, tag, value, className) {
  const node = document.createElement(tag);
  if (value !== undefined) node.textContent = value;
  if (className) node.className = className;
  parent.append(node);
  return node;
}

// Keep short references and dates intact when the surrounding sentence wraps.
function prose(node, sentence) {
  node.replaceChildren();
  sentence.split(/(\b[A-Z0-9]+(?:-[A-Z0-9]+)+\b|資金池|裝上)/).forEach((part, i) => {
    if (i % 2) add(node, "span", part, "term");
    else node.append(part);
  });
}

const cases = {
  lot: ["Part change", "零件批次"],
  purpose: ["AI training", "AI 訓練"],
  pool: ["Cash pool", "資金池"]
};
const events = {
  lot: [["Certificate", "批次證明"], ["Buyer refusal", "買方拒絕"], ["Consent", "買方同意"], ["Withdrawal", "撤回同意"], ["New consent", "重新同意"]],
  purpose: [["Support only", "限客服用"], ["Training refused", "拒絕訓練"], ["Consent", "同意訓練"], ["Withdrawal", "撤回確認"], ["New check", "重新確認"]],
  pool: [["Group balance", "集團餘額"], ["Shortfall", "資金缺口"], ["More available", "可用額增加"], ["Withdrawal", "撤回確認"], ["Bank reply", "銀行回覆"]]
};
const labels = {
  proposalId: ["Proposal", "提案"], actionDate: ["Action date", "預定日期"], entity: ["Entity", "主體"],
  site: ["Site", "廠區"], tool: ["Machine", "機台"], supplier: ["Supplier", "供應商"],
  part: ["Part", "零件"], revision: ["Revision", "版本"], lot: ["Lot", "批號"], buyer: ["Buyer", "買方"],
  processor: ["Processor", "受託者"], dataset: ["Dataset", "資料集"], purpose: ["Use", "用途"],
  destination: ["Destination", "目的地"], clause: ["Clause", "條款"], pool: ["Pool", "資金池"],
  account: ["Account", "帳戶"], currency: ["Currency", "幣別"], amount: ["Amount", "金額"]
};
const reasons = {
  matched: ["Supported", "有佐證"], rejected: ["Refused", "已拒絕"],
  missing: ["No record", "尚無紀錄"], "wrong-scope": ["Different scope", "範圍不符"],
  withdrawn: ["Withdrawn", "已撤回"], shortfall: ["Insufficient funds", "餘額不足"], late: ["Too late", "晚於預定日"]
};
const uses = {"customer-support": ["Customer support", "客戶服務"], "model-training": ["AI training", "訓練模型"]};
const entities = {"SIM-GROUP": ["Group", "集團"], "SIM-SUB": ["Subsidiary", "子公司"]};
const replies = {yes: ["Confirmed", "已確認"], no: ["Refused", "已拒絕"], withdrawn: ["Withdrawn", "已撤回"]};

// Editorial captions for the pinned examples. The route supplies all outcomes,
// the reason, any scope differences, the selected figures and the follow-up.
function comparison(view, t) {
  const {focus, result} = view;
  const {native, status, cutoff} = result;
  const {findings, subject, funds} = native;
  const finding = findings.find(f => f.id === focus);
  const record = current(finding);
  const {expected, reason} = finding;
  const reply = t(...replies[record.state]);
  const {scope} = record;
  const statuses = {
    investigate: t("Investigate", "待查證"), hold: t("Hold", "暫緩"),
    "human-review": result.historicalOnly ? t("Then eligible for review", "當時可送人工審查") : t("For human review", "可送人工審查")
  };
  $("brief").dataset.status = status;
  text("status", date(cutoff, t, true) + "   /   " + statuses[status]);
  function pair(title, note, left, need, right, actual, kind = "text") {
    text("headline", title);
    prose($("why"), note);
    text("asked", left);
    text("expected", need);
    text("filed", right);
    text("actual", actual);
    $("pair").dataset.kind = kind;
    $("pair").dataset.mark = reason === "wrong-scope" ? "≠" : "→";
  }
  if (focus === "coa") {
    pair(t("The certificate names a different lot.", "分析證明上的批號不同。"),
      t("Revision " + subject.revision + " passed the machine check at " + subject.site + ". The buyer’s reply is missing.",
        subject.site + " 的機台已通過 " + subject.revision + " 版零件的資格確認，仍缺買方回覆。"),
      t("Proposed lot", "提案批號"), expected.lot, t("On certificate", "證明批號"), scope.lot, "lot");
  } else if (focus === "buyer") {
    const message = {
      rejected: t("The buyer refused the change.", "買方拒絕這次變更。"),
      withdrawn: t("The buyer withdrew consent.", "買方已撤回同意。"),
      matched: t("The buyer’s consent covers this lot.", "買方已同意使用這批零件。")
    };
    pair(message[reason],
      t("The certificate covers " + subject.lot + ". Qualification still covers " + subject.tool + " at " + subject.site + ".",
        "分析證明涵蓋 " + subject.lot + "。原資格確認仍適用於 " + subject.site + " 的 " + subject.tool + "。"),
      t("Proposed part", "提案零件"), t("Rev. ", "版本 ") + expected.revision, t("Buyer’s reply", "買方回覆"), reply);
  } else if (focus === "controller") {
    const mismatch = reason === "wrong-scope";
    const message = {
      "wrong-scope": t("The instruction covers support only.", "原指示僅限客服用途。"),
      rejected: t("The controller refused training.", "資料控管者拒絕用於訓練。"),
      matched: t("The instruction now covers training.", "新指示已涵蓋模型訓練。")
    };
    pair(message[reason],
      t("The vendor’s appointment covers " + subject.dataset + ". The controller decides how the vendor may use the data.",
        "供應商受託處理 " + subject.dataset + "，可用於哪些目的仍由資料控管者決定。"),
      t("Proposed use", "提案用途"), t(...uses[expected.purpose]),
      mismatch ? t("On record", "原指示") : t("Controller’s reply", "控管者回覆"), mismatch ? t(...uses[scope.purpose]) : reply);
  } else if (focus === "destination") {
    pair(reason === "withdrawn" ? t("The destination check was withdrawn.", "目的地的確認紀錄已撤回。")
      : t("The new check covers the destination.", "新紀錄已確認資料目的地。"),
      t("The training instruction still covers " + subject.dataset + ". The destination needs its own check.",
        "訓練指示仍涵蓋 " + subject.dataset + "。資料目的地須另行確認。"),
      t("Destination", "目的地"), expected.destination, t("Review record", "查核紀錄"), reply);
  } else if (focus === "availability") {
    pair(reason === "withdrawn" ? t("The bank withdrew its confirmation.", "銀行已撤回確認。")
      : t("The bank reconfirmed the draw date.", "銀行重新確認了動用日期。"),
      t("The mandate and " + money(funds.net) + " unrestricted balance still have support.",
        "動用授權與未受限制的 " + money(funds.net) + " 餘額仍有佐證。"),
      t("Draw date", "動用日期"), date(expected.actionDate, t),
      t("Bank’s reply", "銀行回覆"), record.availableOn ? date(record.availableOn, t) : reply);
  } else if (reason === "wrong-scope") {
    pair(t("The report covers the whole group.", "報表列的是集團餘額。"),
      t("The mandate names the subsidiary. The group’s " + compact(record.gross, t) + " balance leaves the subsidiary’s own funds unconfirmed.",
        "授權書列出子公司。集團餘額為 " + compact(record.gross, t) + "，子公司可動用的金額仍待確認。"),
      t("Request from", "申請動用"), t(...entities[expected.entity]), t("Balance for", "餘額所屬"), t(...entities[scope.entity]));
  } else {
    pair(reason === "shortfall" ? t("The subsidiary is " + compact(funds.shortfall, t) + " short.", "子公司還差 " + compact(funds.shortfall, t) + "。")
      : t("The balance just covers the draw.", "餘額剛好足以支應。"),
      t(compact(funds.restricted, t) + " of " + compact(funds.gross, t) + " is restricted. The bank confirmed " + date(funds.availableOn, t) + (reason === "shortfall" ? ", one day late." : "."),
        "餘額 " + compact(funds.gross, t) + " 中有 " + compact(funds.restricted, t) + " 受限。銀行確認 " + date(funds.availableOn, t) + " 可動用" + (reason === "shortfall" ? "，晚了一天。" : "。")),
      t("Requested", "申請金額"), compact(subject.amount, t), t("Unrestricted", "未受限制"), compact(funds.net, t), "money");
  }
  text("inspect", t("View ", "查看 ") + record.ref);
  $("inspect").onclick = () => {
    const row = $("row-" + focus);
    row.open = true;
    row.querySelector("summary").focus({preventScroll: true});
    row.scrollIntoView({block: "start"});
  };
}

function followUp(result, t) {
  const {native, handoff, cutoff, historicalOnly, excludedLater} = result;
  $("handoff").dataset.handoff = handoff;
  text("freshness", historicalOnly ? t("History only.", "僅供回顧。") : t("Latest record.", "最新紀錄。"));
  text("instruction", historicalOnly
    ? t("Reassess with " + excludedLater + " later record" + (excludedLater === 1 ? "." : "s."),
      "須納入後續 " + excludedLater + " 筆紀錄重新審查。")
    : t("A person must review this proposal. No action is authorized.", "須由權責人員審查。未授權執行。"));
  $("latest").hidden = !historicalOnly;
  text("latest", t("See the latest", "查看最新紀錄") + " · " + date(lastDate, t) + " →");
  text("tasks-title", t("Follow-up on ", "後續工作 · ") + date(cutoff, t));
  const ids = [...result.blocking, ...result.open];
  const tasks = [native, ...ids.slice(1).map(id => native.findings.find(row => row.id === id))];
  $("requests").replaceChildren();
  for (const task of tasks) {
    const row = add($("requests"), "p");
    add(row, "strong", t(...task.owner));
    add(row, "span", t(...task.nextStep));
  }
}

// The field note is deliberately blank. Never seed a private check with a
// sample identifier, a reviewer's statement or a proposed disposition.
function worksheet(key, t) {
  const forms = {
    lot: [
      t("Check an actual part on the floor", "如何核對現場的零件？"),
      t("Compare the part label with the order and the certificate of analysis. Ask Quality to check any difference before installation. A buyer’s consent cannot establish installation safety.",
        "先核對零件標籤、訂單與分析證明。若有差異，安裝前須交由品保查明。買方同意無法證明安裝安全。"),
      t("Part, revision and lot on label","標籤上的料號、版次、批號"),
      t("Receiving site and tool","收貨廠區與機台"),
      t("Order and matching test certificate","訂單與相符的分析證明"),
      t("Buyer approval and its limits","買方同意的範圍與限制"),
      t("Separate safety and installation release","安全確認與另行核發的安裝許可")
    ],
    purpose: [
      t("Check the signed agreement", "如何核對合約原文？"),
      t("DPA-7.2 identifies a clause. The simulation includes a reviewer’s assessment of scope but no signed text or exceptions. ZONE-B names a processing zone. Establish the actual jurisdictions and check local requirements separately.",
        "DPA-7.2 是條款編號。模擬資料有法務人員的適用性判斷，未附簽署的原文或例外條款。ZONE-B 是處理區代號。請另查實際司法管轄區及當地規定。"),
      t("Agreement, version, parties and exact wording","合約、版本、當事人與條款原文"),
      t("Exceptions, amendments and effective dates","例外、修訂與生效日期"),
      t("Controller’s instructions, data and permitted uses","控管者指示、資料及允許用途"),
      t("Processor, location and applicable law","受託者、處理地點與適用法律"),
      t("Separate legal basis and rights review","法律依據與當事人權利審查")
    ],
    pool: [
      t("Check the subsidiary’s own funds", "如何核對子公司的可用資金？"),
      t("Use the subsidiary’s current account records. Compare unrestricted cash with the proposed draw. Ask Treasury to verify the mandate and the bank’s latest confirmation independently.",
        "請用子公司最新帳戶紀錄，比對不受限制的餘額與擬動用金額。請財務部另行核對動用授權及銀行最新確認。"),
      t("Legal entity, account reference and mandate","法人、帳戶代號與動用授權"),
      t("Currency, balance and restricted amount","幣別、餘額與受限金額"),
      t("Draw amount, deadline and cutoff zone","動用金額、期限及截止時間的時區"),
      t("Confirmed availability and intervening movements","確認可動用的日期及其間資金異動"),
      t("Source and verification channel","文件出處與查證管道")
    ]
  };
  const [heading, gap, ...prompts] = forms[key];
  const details = $("field");
  details.open = false;
  details.querySelector("summary").textContent = heading;
  text("gap", gap);
  text("private", t("Copy the blank checklist and fill it in privately. Leave unconfirmed items open.",
    "複製空白清單，請在內部核准的環境填寫。未查證的項目要保留為待確認。"));
  const fields = [...prompts, t("Record received by, date, time and zone","收件人、日期、時間與時區"),
    t("Open question, owner and next check","待確認事項、負責人及複查時間")];
  const note = [t("WSE · Blank checklist · No action authorized","WSE · 空白查核清單 · 未授權行動"), heading,
    ...fields.map(label => label + " ___")].join("\n");
  text("worksheet", note);
  text("copied", "");
  text("copy-sheet", t("Copy blank checklist", "複製空白查核清單"));
  $("copy-sheet").onclick = async function copy() {
    try {
      await navigator.clipboard.writeText(note);
      if ($("copy-sheet").onclick === copy) text("copied", t("Copied", "已複製"));
    } catch {
      if ($("copy-sheet").onclick !== copy) return;
      $("worksheet").focus();
      window.getSelection().selectAllChildren($("worksheet"));
      text("copied", t("Select Copy on your device.", "請用裝置的「拷貝」功能。"));
    }
  };
}

function recordTable(row, finding, record, t) {
  const block = add(row, "div", undefined, "record");
  if (record) {
    const when = record.disposition === "current" ? t("Latest at cutoff", "截止日最新紀錄") : t("Superseded", "已被取代");
    add(block, "strong", when + " · " + record.ref);
    add(block, "p", t("Recorded ", "登錄日 ") + record.recorded + " · " + t("Reviewer ", "審查者 ") + record.reviewer
      + " · " + t("Recorded answer · ", "登錄內容 · ") + (record.state === "yes" ? t("Yes", "是") : t(...replies[record.state])));
    prose(add(block, "p"), t("Stated validity ", "註明效期 ") + record.validFrom + " – " + record.validThrough);
    if (record.gross !== undefined) {
      add(block, "p", t("Balance ", "餘額 ") + money(record.gross) + " · " + t("Restricted ", "受限金額 ") + money(record.restricted));
    }
    if (record.availableOn) add(block, "p", t("Available on ", "可動用日 ") + record.availableOn);
  } else {
    add(block, "p", t("No record by this date.", "截至當日尚無紀錄。"));
  }
  const table = add(block, "table");
  table.setAttribute("aria-label", t(...finding.label) + " · " + (record?.ref || t("Requested scope", "要求範圍")));
  const head = add(add(table, "thead"), "tr");
  for (const title of [t("Field", "項目"), t("Proposal", "提案"), t("Record", "紀錄")]) add(head, "th", title).scope = "col";
  const body = add(table, "tbody");
  for (const [key, value] of Object.entries(finding.expected)) {
    const diff = record?.differences.includes(key);
    const line = add(body, "tr", undefined, diff ? "diff" : "");
    add(line, "th", t(...labels[key]) + (diff ? " ≠" : "")).scope = "row";
    const format = v => key === "purpose" ? t(...uses[v]) : key === "amount" ? money(v) : v;
    add(line, "td", format(value));
    add(line, "td", record ? format(record.scope[key]) : "—");
  }
}

function evidence(native, t) {
  text("evidence-title", t("What still stands?", "哪些佐證仍適用？"));
  text("basis", t("Open a check to compare the fields and review earlier records.", "展開查核項目，可逐欄比對提案與佐證，並查看較早的紀錄。"));
  $("rows").replaceChildren();
  for (const finding of native.findings) {
    const row = add($("rows"), "details", undefined, "row");
    row.id = "row-" + finding.id;
    row.dataset.state = finding.evaluation;
    const summary = add(row, "summary");
    const record = current(finding);
    add(summary, "span", t(...finding.label));
    add(summary, "span", t(...reasons[finding.reason]), "outcome");
    add(summary, "span", record ? date(record.recorded, t) + " · " + record.ref : t("Awaiting evidence", "待補件"), "source");
    recordTable(row, finding, record, t);
    for (const prior of finding.records.filter(item => item.disposition === "superseded").reverse()) {
      recordTable(row, finding, prior, t);
    }
  }
}

function file(id, title, data, key, cutoff, t) {
  const detail = $(id);
  const link = detail.nextElementSibling;
  const body = JSON.stringify(data, null, 2) + "\n";
  detail.querySelector("summary").textContent = title;
  const preview = detail.querySelector("pre");
  preview.setAttribute("aria-label", title);
  preview.textContent = body;
  preview.scrollTop = 0;
  if (link.href) URL.revokeObjectURL(link.href);
  link.href = URL.createObjectURL(new Blob([body], {type: "application/json"}));
  link.download = "match-" + key + "-" + cutoff + "-" + id + ".json";
  link.textContent = t("Download", "下載");
  link.setAttribute("aria-label", link.textContent + " " + title);
  return link.download;
}

function files(base, result, t) {
  const {cutoff, native} = result;
  text("files-title", t("Replay this review", "重現本次審查"));
  text("files-note", t("The input includes the full history. The result uses records through ", "輸入檔含完整歷程。評估結果只採用截至 ")
    + date(cutoff, t, true) + t(" and includes the original findings under native.", " 的紀錄，原始查核結果保留在 native。"));
  const input = file("input", t("Input JSON", "輸入 JSON"), {...base, cutoff}, native.case, cutoff, t);
  file("output", t("Result JSON", "評估結果 JSON"), result, native.case, cutoff, t);
  $("replay").querySelector("summary").textContent = t("Run locally after setup", "完成安裝後在本機執行");
  $("replay").querySelector("code").textContent = "python -m wse.route " + input;
  $("replay").querySelector("a").textContent = t("Decision API and setup", "決策介面與安裝說明");
  const limits = {
    lot: t("Confirm installation safety separately.", "安裝安全須另行確認。"),
    purpose: t("Check the legal basis and individual rights separately.", "須另行確認法律依據及當事人權利。"),
    pool: t("No bank was contacted. Confirm current cash movements separately.", "系統未連線至銀行。最新資金異動須另行查證。")
  };
  text("limits", t("Fictional policy ", "模擬政策 ") + native.policy.id + t(" · effective ", " · 生效日 ") + native.policy.effectiveFrom +
    t(". WSE checks simulated reviewer entries. It cannot authenticate documents, approve a proposal, act or publish. ", "。本頁僅提供預先計算的案例，無法驗證紀錄真偽，也無權核准、執行或發布。") + limits[native.case]);
}

function selected(link, active) {
  if (active) link.setAttribute("aria-current", "page");
  else link.removeAttribute("aria-current");
}

function show() {
  const query = new URLSearchParams(location.search);
  const key = query.get("case") ?? "lot";
  const day = query.get("date") ?? dates[0];
  const index = dates.indexOf(day);
  const zh = query.get("lang") === "zh-Hant";
  const t = (en, tw) => zh ? tw : en;
  const valid = Object.hasOwn(book, key) && index >= 0 && query.getAll("case").length < 2 && query.getAll("date").length < 2;
  document.documentElement.lang = t("en", "zh-Hant");
  $("home").href = "../" + t("", "?lang=zh-Hant");
  $("lang").lang = t("zh-Hant", "en");
  $("lang").hidden = !valid;
  if (valid) $("lang").href = url(key, day, !zh);
  text("lang", t("繁體中文", "English"));
  text("trial", t("Try a decision rehearsal →", "試做決策演練 →"));
  $("trial").href = "../trial/" + t("", "?lang=zh-Hant");
  text("policy", t("Policy and case notes", "案例與政策說明"));
  $("policy").hash = t("", "核對範圍與日期");
  text("more", t("All reviews", "全部審查案例"));
  $("more").href = "../reviews/" + t("", "zh-Hant.html");
  $("cases").setAttribute("aria-label", t("Choose a fictional case", "選擇模擬案例"));
  for (const link of $("cases").children) {
    const name = link.dataset.case;
    const active = valid && name === key;
    selected(link, active);
    link.href = url(name, active ? day : dates[0], zh);
    link.textContent = t(...cases[name]);
  }
  $("invalid").hidden = valid;
  if (!valid) {
    $("reader").hidden = true;
    text("invalid", t("This case or date is unavailable. Choose a case above.", "找不到此案例或日期。請從上方選擇案例。"));
    document.title = $("invalid").textContent + " · WSE";
    return;
  }
  const {base, views} = book[key];
  const view = views[index];
  const {result} = view;
  text("context", t("Simulation · Planned for ", "模擬案例 · 預定 ") + date(result.actionDate, t, true));
  prose($("question"), t(...result.native.question));
  document.title = $("question").textContent + " · " + date(day, t, true) + " · WSE";
  $("address").hidden = true;
  $("address").setAttribute("aria-label", t("Link to this review", "本次審查的連結"));
  const share = $("copy").querySelector("span");
  share.textContent = t("Copy link", "複製連結");
  $("copy").setAttribute("aria-label", t("Copy link to this review", "複製連結至本次審查"));
  $("copy").onclick = async function copyView() {
    const address = new URL(url(key, day, zh), location.href).href;
    try {
      await navigator.clipboard.writeText(address);
      if ($("copy").onclick === copyView) share.textContent = t("Copied", "已複製");
    } catch {
      if ($("copy").onclick !== copyView) return;
      $("address").hidden = false;
      $("address").value = address;
      $("address").select();
    }
  };
  $("dates").setAttribute("aria-label", t("Show records through a date in December 2026", "選擇 2026 年 12 月的審查截止日"));
  dates.forEach((cutoff, i) => {
    const link = $("dates").children[i] || add($("dates"), "a");
    link.dataset.view = "";
    link.href = url(key, cutoff, zh);
    selected(link, day === cutoff);
    const title = t(...events[key][i]);
    link.setAttribute("aria-label", date(cutoff, t, true) + " · " + title);
    link.replaceChildren();
    add(link, "time", date(cutoff, t)).dateTime = cutoff;
    add(link, "span", title);
  });
  $("latest").href = url(key, lastDate, zh);
  const next = dates[index + 1] || dates[0];
  $("next").href = url(key, next, zh);
  text("next", (day === lastDate ? t("Start again", "回到起點") : t("Next record", "下一筆紀錄")) + " · " + date(next, t) + " →");
  comparison(view, t);
  followUp(result, t);
  worksheet(key, t);
  evidence(result.native, t);
  files(base, result, t);
  $("reader").hidden = false;
}

// Keep ordinary URLs usable in new tabs. Back, reload and language changes
// select the same prepared result and the same downloadable files.
document.addEventListener("click", event => {
  const link = event.target.closest("a[data-view]");
  if (!link || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  if (location.href === link.href) return;
  try { history.pushState(null, "", link.href); }
  catch { location.assign(link.href); return; }
  show();
  if (link === $("next") || link === $("latest")) {
    $("dates").querySelector("[aria-current]").focus({preventScroll: true});
    $("dates").scrollIntoView({block: "start"});
  }
});
window.addEventListener("popstate", show);
show();
