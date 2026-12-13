"use strict";
// Local intake only. The server binds evidence and decides which checks apply.
window.chainForm = function ({host, zh, report, policy, action, onSubmit, onCancel}) {
  const t = (en, tw) => zh ? tw : en;
  const fresh = action === "new", evidence = action === "evidence";
  const packet = fresh ? null : report.packet;
  const last = packet?.steps.at(-1).input;
  const title = fresh ? t("Start a supplier review", "開始供應審查") : evidence ?
    t("Record evidence", "登錄佐證") : t("Revise the proposal", "修訂提案");

  function el(tag, attrs, ...children) {
    const node = Object.assign(document.createElement(tag), attrs);
    node.append(...children);
    return node;
  }
  const group = (heading, ...nodes) => el("fieldset", {}, el("legend", {}, heading), ...nodes);
  const note = text => el("p", {className: "wide"}, text);
  const grid = (...nodes) => el("div", {className: "form-grid"}, ...nodes);
  const button = (id, text, onclick) => el("button", {id, type: "button", className: "quiet", onclick}, text);
  const form = el("form", {id: "chain-form", noValidate: true, autocomplete: "off"});
  const error = el("p", {id: "chain-form-error", className: "error", hidden: true, tabIndex: -1});
  error.setAttribute("role", "alert");
  const field = name => form.elements.namedItem(name);
  const read = name => field(name).value.trim();
  const values = (keys, prefix = "") => Object.fromEntries(keys.map(k => [k, read(prefix + k)]));
  const checked = name => [...form.querySelectorAll('input[name="' + name + '"]:checked')].map(i => i.value);

  function input(name, label, value, options = {}, wide = false) {
    const control = el("input", {name, required: true, maxLength: 400, value: value ?? "", ...options});
    return el("label", {className: wide ? "wide" : ""}, label, control);
  }
  function select(name, label, choices, value = "", wide = false) {
    const control = el("select", {name, required: true}, new Option(t("Choose…", "請選擇…"), ""),
      ...choices.map(([id, text]) => new Option(text, id)));
    control.value = value;
    return el("label", {className: wide ? "wide" : ""}, label, control);
  }
  function choices(name, selected) {
    return grid(...policy.promises.map(p => el("label", {className: "row"},
      el("input", {type: "checkbox", name, value: p.id, checked: selected.includes(p.id)}), t(...p.name))));
  }
  const identity = {
    entity: t("Supplier legal entity", "供應商法人"), buyer: t("Buyer legal entity", "買方法人"),
    site: t("Supplier site ID", "供應商廠區識別碼"), market: t("Destination market and sales channel", "目的市場與銷售通路"),
    item: t("Item and revision", "品項與版次"), order: t("Order or request ID", "訂單或詢價編號"),
    terms: t("Governing terms and edition", "適用條款與版本")
  };
  const components = {
    feed: t("Input and lot", "原料與批次"), processor: t("Processor and site", "加工廠與廠址"),
    equipment: t("Equipment and build", "設備與版本"), pack: t("Packaging revision", "包裝版次"),
    adhesive: t("Adhesive formulation", "黏著劑配方"), route: t("Carrier and route", "承運人與路線"),
    service: t("Use and return program", "使用情境與回收方案")
  };
  const keys = Object.keys(components);
  function configuration(prefix, existing) {
    return grid(...keys.map(k => {
      const current = prefix === "current-";
      const context = current ? t("Current", "現行") : t("Proposed", "擬議");
      const label = input(prefix + k, components[k], existing?.[k], {ariaLabel: context + " · " + components[k]});
      if (current) return label;
      const hint = el("small", {id: "baseline-" + k});
      const proposed = label.querySelector("input");
      proposed.setAttribute("aria-describedby", hint.id);
      // The order baseline stays separate from a proposal, including on later revisions.
      function compare() {
        const original = fresh ? read("current-" + k) : packet.case.current[k];
        hint.textContent = !original ? t("Current value missing", "尚未填寫現行值") :
          proposed.value.trim() === original ? t("Same as current", "沿用現行值") :
            t("Current · ", "現行值 · ") + original;
      }
      if (fresh) field("current-" + k).oninput = compare;
      proposed.oninput = compare;
      compare();
      return el("div", {}, label, hint);
    }));
  }
  form.append(el("header", {}, el("h2", {id: "chain-form-title", tabIndex: -1}, title)),
    note(t("Use business identifiers and document references. Omit personal details.",
      "請使用企業識別碼與文件索引，勿填入個人資料。")));
  if (fresh) {
    form.append(group(t("Order", "訂單"), note(t("These details bind every finding to this order. Add evidence after the first review. Missing evidence stays open.",
        "每筆判讀只適用於下列訂單範圍。首次審查後再登錄佐證。缺少佐證的項目會保留待查。")),
      grid(...Object.entries(identity).map(([k, label]) => input(k, label)),
        input("date", t("Planned action date", "預計執行日"), "", {type: "date", min: policy.asOf}))),
      group(t("Order commitments", "訂單承諾"), note(t("Select every commitment the order requires, at least one. These stay in scope on revision.",
        "請勾選訂單要求的所有承諾，至少一項。修訂提案時仍須審查這些承諾。")), choices("commitments", [])));
  } else {
    const c = packet.case;
    form.append(note([c.order, c.item, c.market, c.date].join(" · ")));
  }
  const cutoff = input("cutoff", t("Evidence available through", "佐證截止日"), last?.cutoff,
    {type: "date", min: policy.asOf, max: packet?.case.date ?? ""});
  form.append(group(t("Review date", "審查日期"), grid(cutoff),
    note(t("Choose a cutoff from " + policy.asOf + " through the action date. Later records are excluded.",
      "截止日須在 " + policy.asOf + " 至執行日之間。截止日後登錄的佐證不列入本次審查。"))));
  if (fresh) field("date").oninput = () => { field("cutoff").max = read("date"); };

  // A submitted leg has a known distance. Missing intensity stays null, including on reopen.
  const decimal = {inputMode: "decimal", pattern: "[0-9]{1,16}([.][0-9]{1,6})?"};
  function itinerary(container, prefix, heading, initial) {
    const rows = el("div", {});
    const modes = [["road", t("Road", "公路")], ["rail", t("Rail", "鐵路")],
      ["air", t("Air", "空運")], ["sea", t("Sea", "海運")]];
    let seq = 0;
    function refresh() {
      add.disabled = rows.childElementCount >= 64;
      [...rows.children].forEach((row, i) => {
        row.querySelector("legend").textContent = t("Leg " + (i + 1), "第 " + (i + 1) + " 段");
        row.querySelector("button").disabled = rows.childElementCount === 1;
      });
    }
    function insert(leg) {
      const n = seq++, key = k => prefix + "-" + k + "-" + n;
      const row = group("", grid(
        select(key("mode"), t("Mode", "運輸方式"), modes, leg?.mode),
        input(key("km"), t("Distance (km)", "距離（公里）"), leg?.km, decimal),
        input(key("intensity"), t("Intensity (g CO₂e/t·km, optional)", "排放係數（g CO₂e/t·km，可留空）"),
          leg?.intensity, {...decimal, required: false}),
        button(key("remove"), t("Remove leg", "移除運段"), () => { row.remove(); refresh(); add.focus(); })));
      row.dataset.id = n;
      rows.append(row);
      refresh();
      return row;
    }
    const add = button("add-" + prefix + "-leg", t("Add leg", "新增運段"), () => insert().querySelector("select").focus());
    container.append(group(heading, grid(
      input(prefix + "-days", t("Transit days", "運輸天數"), initial?.days, {inputMode: "numeric", pattern: "[0-9]{1,16}"}),
      input(prefix + "-cost", t("Total freight cost", "總運費"), initial?.cost, decimal)), rows, add));
    (initial?.legs ?? [null]).forEach(insert);
    return () => ({
      days: Number(read(prefix + "-days")), cost: read(prefix + "-cost"),
      legs: [...rows.children].map(row => {
        const get = k => read(prefix + "-" + k + "-" + row.dataset.id);
        return {mode: get("mode"), km: get("km"), intensity: get("intensity") || null};
      })
    });
  }
  function transport() {
    const old = last?.freight;
    if (!fresh && !old) {
      form.append(note(t("To add freight data or change the market, start a new review.",
        "若要新增運輸資料或變更市場，請另開審查。")));
      return () => null;
    }
    const box = group(t("Freight comparison", "運輸比較"),
      note(t("Use the same load and emissions basis. Leave missing factors blank. The route total then stays unknown. Enter zero only if reported.",
        "請使用相同貨重與排放基準。缺少排放係數請留空，該路線的排放總量會顯示為未知。僅在來源載明零時才填零。")));
    if (fresh) {
      const toggle = el("input", {id: "include-freight", type: "checkbox"});
      toggle.onchange = () => { box.hidden = box.disabled = !toggle.checked; };
      toggle.onchange();
      form.append(el("label", {className: "row"}, toggle, t("Compare freight options", "比較運輸方案")));
      box.append(grid(input("massKg", t("Mass (kg)", "貨重（公斤）"), "", decimal),
        select("currency", t("Currency", "幣別"), [["USD","USD"],["TWD","TWD"]]),
        input("basis", t("Factor source and boundary", "係數來源與範圍"), "", {}, true)));
    } else {
      box.append(note([old.massKg + " kg", old.currency, old.basis].join(" · ")));
    }
    form.append(box);
    const current = fresh && itinerary(box, "current", t("Current shipment", "現行貨運"));
    const proposal = itinerary(box, "proposal", t("Proposed shipment", "擬議貨運"), old?.proposal);
    return () => box.disabled ? null : {
      ...(fresh ? {...values(["massKg", "currency", "basis"]), current: current()} : old),
      proposal: proposal()
    };
  }

  function proposalFields() {
    form.append(note(t("This policy assumes adopted buyer terms and a US retail packaging method. Confirm coverage at each supplier. A market name cannot establish it.",
      "此政策假設已採納買方條款及美國零售包裝計算法。請逐層核實適用範圍，僅填市場名稱無法確認。")));
    if (fresh) form.append(group(t("Current configuration", "目前組態"),
      note(t("Use stable references. Give a reason for unrelated fields. Start a new order if the market or product changes.",
        "請使用固定識別碼。無關欄位請說明理由。若市場或產品變更，請新建訂單。")), configuration("current-")));
    const proposal = group(t("Proposed configuration", "提案組態"));
    if (fresh) proposal.append(
      note(t("Enter what changes, then copy the rest. Later edits to the current configuration will not overwrite the proposal.",
        "先填寫變更項目，再複製其他欄位。之後修改現行組態時，提案內容不會自動變更。")),
      button("copy-config", t("Fill blank fields from current", "沿用現行組態填入空欄"), () => {
        for (const k of keys) {
          const dest = field("proposal-" + k);
          if (!dest.value.trim()) {
            dest.value = read("current-" + k);
            dest.dispatchEvent(new Event("input"));
          }
        }
        field("proposal-feed").focus();
      }));
    proposal.append(configuration("proposal-", last?.proposal));
    form.append(proposal);
    const freight = transport();
    const extra = group(t("Additional questions", "額外問題"), choices("extra", last?.extra ?? []));
    form.append(group(t("Review scope", "審查範圍"),
      note(t("Every option covers the order and checks triggered by changes. For example, a new adhesive prompts a consent check. Add questions to look further.",
        "每種選項都包含訂單要求及變更引發的檢查。例如，更換黏著劑須核對買方同意。可額外勾選問題擴大審查。")),
      select("mode", t("Questions to review", "要審查的項目"), [
        ["auto", t("Order and changes", "訂單與變更")], ["custom", t("Add selected questions", "額外加入指定問題")],
        ["all", t("All questions", "全部問題")]
      ], last?.mode ?? "auto"), extra));
    field("mode").onchange = () => { extra.hidden = extra.disabled = read("mode") !== "custom"; };
    field("mode").onchange();
    return () => ({
      proposal: values(keys, "proposal-"), mode: read("mode"), extra: read("mode") === "custom" ? checked("extra") : [],
      cutoff: read("cutoff"), freight: freight(), add: []
    });
  }
  function evidenceFields() {
    const latest = report.history.at(-1);
    const active = policy.checks.filter(c => c.basis !== "calculation" && latest.checks[c.id].affects.length);
    const rows = el("div", {});
    let seq = 0;
    const add = button("add-evidence", t("Add another finding", "再新增一筆判讀"), () => insert().querySelector("select").focus());
    function refresh() {
      add.disabled = report.ledger.length + rows.childElementCount >= 200;
      [...rows.children].forEach((row, i) => {
        row.querySelector("legend").textContent = t("Finding " + (i + 1), "判讀 " + (i + 1));
        row.querySelector("button").disabled = rows.childElementCount === 1;
      });
    }
    function insert() {
      const n = seq++;
      const hint = note("");
      const row = group("", grid(
        select("check-" + n, t("Question", "審查項目"), active.map(c => [c.id, t(...c.name)]), "", true),
        hint, select("state-" + n, t("Finding", "判讀結果"), [
          ["yes", t("Supported", "有佐證")], ["no", t("Not met", "未符合")],
          ["unknown", t("Unresolved", "待釐清")], ["withdrawn", t("Withdrawn", "已撤回")]
        ]),
        input("recorded-" + n, t("Date recorded", "登錄日"), "", {type: "date", max: read("cutoff")}),
        input("ref-" + n, t("Source, version and locator", "來源、版本與出處位置"), "", {}, true)),
        button("remove-evidence-" + n, t("Remove finding", "移除此筆"), () => { row.remove(); refresh(); add.focus(); }));
      row.dataset.id = n;
      rows.append(row);
      const check = field("check-" + n);
      check.onchange = () => {
        const c = active.find(c => c.id === check.value);
        hint.textContent = c ? t(...c.owner) + " · " + t(...c.ask) : "";
        hint.hidden = !c;
      };
      check.onchange();
      refresh();
      return row;
    }
    form.append(note(t("Add dated findings only for the current proposal. Opposing findings on one day conflict. Later records supersede earlier ones.",
      "僅新增本提案的判讀，請附登錄日期。同日相反的判讀會形成衝突，較晚的紀錄會取代較早的判讀。")), rows, add);
    insert();
    field("cutoff").oninput = () => {
      for (const d of rows.querySelectorAll("input[type=date]")) d.max = read("cutoff");
    };
    return () => ({...last, cutoff: read("cutoff"), add: [...rows.children].map(row =>
      Object.fromEntries(["check", "state", "recorded", "ref"].map(k => [k, read(k + "-" + row.dataset.id)])))});
  }

  const step = evidence ? evidenceFields() : proposalFields();
  const save = el("button", {type: "submit", id: "submit-chain", className: "primary"},
    evidence ? t("Add and reassess", "登錄並重評") : t("Review proposal", "審查提案"));
  const cancel = button("cancel-chain", t("Cancel", "取消"), () => onCancel());
  form.append(error, el("footer", {className: "row"}, cancel, save));
  host.replaceChildren(form);
  host.setAttribute("aria-labelledby", "chain-form-title");
  host.oncancel = e => { e.preventDefault(); if (!save.disabled) onCancel(); };
  host.scrollTop = 0;
  form.querySelector("h2").focus();
  function fail(control, message) {
    // Browser validation alone can scroll the field's label just above the dialog.
    control.closest("label").scrollIntoView({block: "center"});
    control.setCustomValidity(message);
    control.reportValidity();
    control.setCustomValidity("");
    return false;
  }
  function validate() {
    for (const c of form.querySelectorAll("input, select")) {
      if (!c.willValidate) continue;
      if (c.required && !c.value.trim()) return fail(c, t("Complete this field.", "請填寫此欄。"));
      if (c.type === "date" && !c.validity.valid) return fail(c, t("Check this date against the review window.", "請核對審查日期範圍。"));
      if (c.inputMode === "numeric" && (!c.validity.valid || !Number.isSafeInteger(Number(c.value))))
        return fail(c, t("Enter whole days, zero or more.", "請輸入零或正整數天數。"));
      if (c.inputMode === "decimal") {
        if (!c.validity.valid) return fail(c, t("Use nonnegative figures with up to 16 whole and 6 decimal digits.", "請輸入非負數，整數最多 16 位，小數最多 6 位。"));
        if ((c.name === "massKg" || c.name.includes("-km-")) && !Number(c.value))
          return fail(c, t("Enter a positive amount.", "請輸入大於零的數值。"));
      }
    }
    if (fresh && !checked("commitments").length) return fail(field("commitments")[0],
      t("Select at least one order commitment.", "請至少選一項訂單承諾。"));
    return true;
  }
  form.onsubmit = async event => {
    event.preventDefault();
    if (save.disabled || !validate()) return;
    const request = {step: step()};
    if (fresh) request.case = {...values(Object.keys(identity)), date: read("date"),
      current: values(keys, "current-"), commitments: checked("commitments"), example: false};
    else request.packet = packet;
    error.hidden = true;
    // Freeze this draft until its exact submission resolves.
    const active = [...form.querySelectorAll("button:enabled, input:enabled, select:enabled")];
    active.forEach(c => { c.disabled = true; });
    form.setAttribute("aria-busy", "true");
    const caption = save.textContent;
    save.textContent = t("Evaluating…", "審查中…");
    try {
      await onSubmit(request);
    } catch (e) {
      error.textContent = e.message || t("Review failed. Check your entries and retry.", "審查失敗，請核對後重試。");
      error.hidden = false;
      error.focus();
    } finally {
      save.textContent = caption;
      active.forEach(c => { c.disabled = false; });
      form.removeAttribute("aria-busy");
    }
  };
};
