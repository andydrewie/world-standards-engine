/** Research only. No historical finding is converted into a proposal record. */
const sessions = new WeakMap();
const repo = "https://github.com/andydrewie/world-standards-engine/blob/240cd51b70cf3981affcafab408d5216684d5550/";

function node(tag, cls, ...children) {
  const el = document.createElement(tag);
  if (cls) el.className = "wl-" + cls;
  el.append(...children);
  return el;
}

function link(label, url) {
  const el = node("a", "", label, node("span", "arrow"));
  el.lastChild.setAttribute("aria-hidden", "true");
  try {
    const parsed = new URL(url);
    if (parsed.protocol !== "https:") throw Error("Unsupported source");
    el.href = parsed.href;
    el.target = "_blank";
    el.rel = "noopener noreferrer";
  } catch {
    return node("span", "", label);
  }
  return el;
}

function panel(title, ...content) {
  return node("details", "panel", node("summary", "", title), ...content);
}

function fields(entries, cls = "fields") {
  return node("dl", cls, ...entries.map(([name, text]) =>
    node("div", "", node("dt", "", name), node("dd", "", text))));
}

function norm(s) {
  return s.normalize("NFKC").replaceAll("臺", "台").replace(/\s/g, "").toLowerCase();
}

export function ledger(container, { meta, lang }) {
  const zh = lang === "zh-Hant";
  const t = (en, tw) => zh ? tw : en;
  const unknown = t("Unknown", "待確認");
  const local = value => Array.isArray(value) ? value[+zh] : (value ?? unknown);
  const topics = {
    env: t("Environment", "環境"),
    labor: t("Work & safety", "勞動與安全"),
    banks: t("Banking", "銀行"),
    rights: t("Technology rights", "技術權利"),
  };
  const issuers = meta.entities;
  const incidents = Object.entries(meta.incidents).flatMap(([lane, list]) =>
    list.map(item => ({ ...item, lane })));
  const banks = issuers.flatMap(i => i.subsidiaries);
  const state = sessions.get(meta) ?? { code: "6505", lane: "", query: "", incident: "env-mailiao" };
  sessions.set(meta, state);

  const search = node("input", "");
  search.type = "search";
  search.placeholder = t("Name, code or business ID", "公司名稱、代號或統編");
  search.value = state.query;
  const topic = node("select", "", new Option(t("All subjects", "全部主題"), ""),
    ...Object.entries(topics).map(([k, v]) => new Option(v, k)));
  topic.value = state.lane;
  const mobile = node("select", "");
  const results = node("div", "issuers");
  const notice = node("p", "notice");
  notice.setAttribute("role", "status");
  const article = node("article", "story");
  const sidebar = node("div", "index",
    node("label", "", t("Find an issuer", "搜尋發行人"), search),
    node("label", "", t("Investigation", "調查主題"), topic), notice,
    node("label", "mobile", t("Issuer", "發行人"), mobile), results);
  const caption = t(
    issuers.length + " issuers · " + banks.length + " bank subsidiaries · " + incidents.length + " case records",
    issuers.length + " 家發行人 · " + banks.length + " 家子銀行 · " + incidents.length + " 案"
  );
  const root = node("section", "ledger",
    node("div", "intro", node("div", "", node("h2", "", t("What happened before?", "過去發生了什麼事？")),
      node("p", "", caption)), link(t("Coverage & search methods", "查核範圍與檢索方式"), repo + "research/board/entities.md")),
    node("div", "layout", sidebar, article));
  container.replaceChildren(root);

  function actorScope(a, issuer) {
    const g = a.screen.molGroups;
    const env = Object.values(a.screen.moenvCandidates).flat();
    const models = Object.entries(meta.actors ?? {})
      .filter(([, ids]) => Object.hasOwn(ids, a.businessId))
      .map(([id]) => local(meta.names?.[id] ?? id));
    const isBank = a !== issuer;
    const issuerLabel = isBank ? t("Bank subsidiary", "子銀行") : t("Listed issuer", "上市發行人");
    return node("section", "actor",
      node("div", "eyebrow", issuerLabel + " · " + a.businessId),
      node("h4", "", link(a.nameZh, repo + a.source)),
      fields([
        [t("Labor", "勞基法"), g.exactLsa], [t("Safety", "職安"), g.exactOsh],
        [t("Held apart", "另待辨識"), g.mixed + g.nonexact],
        [t("Environment", "環境"), env.length],
      ], "stats"),
      node("p", "models", node("strong", "", t("Proposal models  ", "提案模型　")),
        models.join(" · ") || t("None for this actor", "此主體尚無適用模型")));
  }

  function receipts(item) {
    const list = node("ol", "sources");
    for (const source of item.sources) {
      list.append(node("li", "", link(source.locator, source.url),
        node("p", "", t("Retrieved ", "查閱日期 ") + source.retrieved + " · " + source.rights),
        node("code", "", "SHA-256 " + source.sha256)));
    }
    return panel(t("Source records", "來源紀錄") + " (" + item.sources.length + ")", list,
      link(t("Full investigation", "完整調查"), repo + "research/board/" + item.lane + ".md"));
  }

  function caseView(item, issuer) {
    const child = issuer.subsidiaries.find(a => a.nameZh === item.entity);
    const officialActor = child ?? issuer;
    const subject = child ? t("Bank subsidiary", "子銀行") : t("Named party", "當事主體");
    const actor = node("p", "party", subject + " · ",
      link(item.entity, repo + officialActor.source), " · " + officialActor.businessId);
    const money = item.penalty.amount == null ? unknown :
      item.penalty.currency + " " + item.penalty.amount.toLocaleString("en-US");
    const imposed = item.reversal ? t("Revoked amount", "已撤銷金額") : t("Penalty imposed", "原裁罰金額");
    const sentence = node("div", "case",
      node("div", "eyebrow", topics[item.lane] + " · " + item.jurisdiction + " · " +
        t("Historical record", "歷史紀錄")),
      node("h3", "", local(item.title)), actor,
      node("p", "finding", local(item.finding)),
      fields([[imposed, money], [t("Penalty date", "裁罰日期"), local(item.penaltyDate)],
        [t("Published", "公告日期"), local(item.publication)]], "dates"),
      node("div", "action", node("h4", "", t("Where to intervene", "可介入的環節")),
        node("p", "", local(item.intervention))),
      node("p", "limit", node("strong", "", t("Limit  ", "限制　")), local(item.limit)));
    if (item.reversal) {
      sentence.querySelector(".wl-dates").after(node("p", "revoked",
        t("Disposition reversed. Exclude this amount from any active obligation.", "原處分已撤銷。此金額不得列入現存義務。")));
    }
    sentence.append(
      panel(t("Authority, dates & disposition", "機關、日期與處分狀態"), fields([
        [t("Authority", "機關"), item.agency],
        [t("Order or docket", "文號或案號"), local(item.order)],
        [t("Relationship", "主體關係"), item.relationship],
        [t("Conduct", "行為日期"), local(item.conduct)],
        [t("Recorded decision", "決定日期"), local(item.decision)],
        [t("Governing edition", "適用版本"), item.edition],
        [t("Appeal", "救濟"), local(item.appeal)],
        [t("Reversal", "撤銷"), local(item.reversal)],
        [t("Payment", "繳款"), local(item.payment)],
        [t("Remediation", "改善狀態"), local(item.remediation)],
      ])),
      panel(t("What could a reviewer have known?", "當時可取得哪些證據？"), fields([
        [t("Available before", "事前可得"), item.before],
        [t("Private records", "內部紀錄"), item.private],
        [t("Established later", "事後確認"), item.later],
        [t("Reconstruction", "情境重建"), item.reconstruction],
        [t("Prerequisite", "前提條件"), item.prerequisite],
        [t("Evidence needed", "所需證據"), item.evidence],
        [t("Current limits", "現行適用限制"), item.current],
      ])), receipts(item));
    return sentence;
  }

  function display(issuer, items) {
    const heading = node("h3", "", zh ? issuer.nameZh : issuer.name);
    article.replaceChildren(node("div", "actor-heading",
      node("p", "eyebrow", issuer.code + "   /   " + local(issuer.sector)), heading));
    const actors = [issuer, ...issuer.subsidiaries];
    const coverage = panel(t("Legal identity & search results", "法律主體與檢索結果"),
      ...actors.map(a => actorScope(a, issuer)),
      node("p", "hint", t(
        "2024–2026 labor and safety figures count candidate groups by name. Ambiguous matches are held apart. Environment counts are candidate rows in two limited extracts. None is a violation count.",
        "2024–2026 年勞動及職安欄依名稱計算候選群組，混合及部分命中另列。環境欄為兩份有限資料中的候選列。各欄均非違規次數。")),
      node("div", "links",
        link(t("Labor rows", "勞動資料列"), repo + "research/board/labor-search.json"),
        link(t("Environmental rows", "環境資料列"), repo + "research/board/env-sources.json"),
        link(t("Factory registrations", "工廠登記"), repo + "research/board/factories.json")));
    if (!items.length) {
      coverage.open = true;
      article.append(node("p", "empty", t(
        "No case selected for this issuer. A limited search cannot establish compliance.",
        "此發行人未選錄個案。有限的檢索範圍無法證明合規。")), coverage);
      return;
    }

    const active = items.find(c => c.id === state.incident) ?? items[0];
    const view = node("div", "selection", caseView(active, issuer));
    state.incident = active.id;
    if (items.length > 1) {
      const select = node("select", "", ...items.map(i =>
        new Option(topics[i.lane] + " · " + (i.penaltyDate ?? i.publication ?? local(i.order)), i.id)));
      select.value = active.id;
      select.onchange = () => {
        state.incident = select.value;
        view.replaceChildren(caseView(items.find(c => c.id === select.value), issuer));
      };
      article.append(node("label", "choices", t("Select a case", "選擇案件") + " (" + items.length + ")", select));
    }
    article.append(coverage, view, node("p", "hint", t(
      "Past findings supply context only. Check the law and obtain current evidence for a new proposal. A historical penalty is no measure of avoided loss.",
      "歷史紀錄僅供參考。新提案須查核現行法規並取得適用證據，不得把歷史罰鍰視為可避免損失。")));
  }

  function refresh() {
    const options = issuers.map(i => ({
      issuer: i,
      items: incidents.filter(c => c.code === i.code && (!state.lane || c.lane === state.lane)),
    })).filter(({ issuer: i, items }) =>
      (!state.lane || items.length) && [i, ...i.subsidiaries].some(a =>
        [i.code, a.name, a.nameZh, i.shortZh, a.businessId].some(v => norm(v).includes(norm(state.query)))));
    // Show curated cases first. Counts guide navigation, never issuer risk rankings.
    options.sort((a, b) => Number(!a.items.length) - Number(!b.items.length));
    const current = options.find(o => o.issuer.code === state.code) ?? options[0];
    notice.textContent = t(options.length + " issuers · selected cases",
      options.length + " 家發行人 · 選錄案件數");
    results.replaceChildren();
    mobile.replaceChildren();
    if (!current) {
      const clear = node("button", "clear", t("Reset filters", "清除篩選"));
      clear.type = "button";
      clear.onclick = () => {
        search.value = topic.value = state.lane = state.query = "";
        refresh();
        search.focus();
      };
      mobile.disabled = true;
      article.replaceChildren(node("p", "empty", t("No issuer matches these filters.", "查無符合條件的發行人。")), clear);
      return;
    }
    state.code = current.issuer.code;
    mobile.disabled = false;
    for (const { issuer: i, items } of options) {
      const name = zh ? i.shortZh : i.name;
      const button = node("button", "issuer", node("span", "ticker", i.code), node("span", "", name),
        node("span", "count", items.length));
      button.type = "button";
      button.setAttribute("aria-pressed", String(i.code === state.code));
      button.setAttribute("aria-label", i.code + " " + name + t(", cases ", "，案件數 ") + items.length);
      button.onclick = () => {
        state.code = i.code;
        for (const b of results.children) b.setAttribute("aria-pressed", String(b === button));
        mobile.value = i.code;
        display(i, items);
      };
      results.append(button);
      mobile.add(new Option(i.code + " · " + name, i.code));
    }
    mobile.value = state.code;
    mobile.onchange = () => {
      state.code = mobile.value;
      refresh();
    };
    display(current.issuer, current.items);
    const active = results.querySelector('[aria-pressed="true"]');
    if (active && active.offsetTop + active.clientHeight > results.clientHeight) {
      results.scrollTop = active.offsetTop + active.clientHeight - results.clientHeight;
    }
  }

  search.oninput = () => { state.query = search.value; refresh(); };
  topic.onchange = () => { state.lane = topic.value; refresh(); };
  refresh();
}
