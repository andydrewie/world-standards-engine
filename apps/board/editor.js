// Draft changes stay in this form. The server binds new observations to the
// submitted plan and appends them to the unchanged earlier evidence stream.
export const evidenceNames = {
  roster: ['Reconciled schedule', '已核對工時紀錄'],
  unionConsent: ['Union consent', '工會同意'],
  meetingConsent: ['Labor-management conference consent', '勞資會議同意'],
  announcement: ['Workplace announcement', '工作場所公告'],
  filing: ['Filing receipt', '報備收件證明'],
  baseline: ['Operative commitment', '有效環評承諾'],
  agency: ['Environmental approval', '環評主管機關核准'],
  industry: ['Industry authority approval', '目的事業主管機關核准'],
  policy: ['Approved policy', '核定制度'],
  delegation: ['Delegated authority', '授權紀錄'],
  contract: ['Contract safeguards', '契約保護條款'],
  continuity: ['Continuity plan', '營運持續計畫'],
  noticeClause: ['Customer agreement clause', '客戶契約條款'],
  writtenNotice: ['Written customer notice', '書面通知客戶'],
  drill: ['Enhanced controls and scenario tests or exercises', '強化管控與情境測試或演練'],
  subcontractConsent: ['Subcontracting consent', '複委託同意'],
  board: ['Board approval', '董事會核准'],
  mandate: ['Governing mandate', '授權依據'],
  delegate: ['Authorized delegate', '授權人員核准'],
  regulator: ['FSC approval after internal assent', '內部同意後取得金管會核准'],
  provenance: ['Lawful provenance', '合法來源'],
  license: ['License scope', '授權範圍'],
  ownerConsent: ['Owner consent', '權利人同意']
};

const states = {
  unknown: ['Unknown', '未確認'], yes: ['Supported', '有證據支持'],
  no: ['Unmet', '不符合'], conflict: ['Conflicting', '有衝突'], withdrawn: ['Withdrawn', '已撤回']
};

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}

function button(label, onClick) {
  const node = el('button', 'we-secondary', label);
  node.type = 'button';
  node.addEventListener('click', onClick);
  return node;
}

function field(parent, name, title, value, {type = 'text', choices, span, ...attrs} = {}) {
  const label = el('label', span ? 'we-wide' : '');
  label.append(el('span', '', title));
  const input = el(choices ? 'select' : type === 'textarea' ? 'textarea' : 'input');
  if (choices) {
    for (const [k, v] of choices) input.add(new Option(v, k));
  } else if (type === 'textarea') {
    input.rows = 2;
    input.maxLength = 1500;
  } else {
    input.type = type;
    if (type === 'number') Object.assign(input, {min: 0, step: 1, max: 1e15});
    if (type === 'text') input.maxLength = 1500;
  }
  Object.assign(input, attrs, {name, value: value ?? ''});
  label.append(input);
  parent.append(label);
  return input;
}

export function editor(container, {meta, proposal, lang, onSubmit, onCancel}) {
  const zh = lang === 'zh-Hant';
  const t = (en, tw) => zh ? tw : en;
  const display = x => Array.isArray(x) ? t(...x) : x;
  // Preserve both language variants and, crucially, the original evidence
  // binding when a shipped bilingual label has not actually been changed.
  const edited = (input, original) => input.value === display(original) ? original : input.value.trim();
  const choices = dict => Object.entries(dict).map(([k, v]) => [k, display(v)]);
  const old = proposal || {};
  const records = old.records || [];
  const companies = new Map(meta.entities.flatMap(issuer =>
    [issuer, ...issuer.subsidiaries].map(actor => [actor.businessId, actor])));
  const form = el('form', 'wse-edit');
  form.autocomplete = 'off';
  form.lang = lang;
  const heading = el('h2', '', proposal ? t('Revise proposal', '修訂提案') : t('New proposal', '新增提案'));
  heading.tabIndex = -1;
  const note = text => el('p', 'we-note', text);
  const row = () => el('div', 'we-grid');
  const required = {required: true};
  const date = {type: 'date', required: true};
  const number = {type: 'number', placeholder: t('Unknown', '未知')};
  const section = (index, caption) => {
    const group = el('section', 'we-section');
    const title = el('h3');
    title.append(el('span', 'we-step', index), caption);
    group.append(title);
    form.append(group);
    return group;
  };
  const top = el('div', 'we-row');
  top.append(heading, button(t('Cancel', '取消'), onCancel));
  form.append(top, note(t('Simulated review only. Use non-sensitive references. Required fields are marked ∗.',
    '僅供模擬審查。請勿填入敏感資料。標有 ∗ 的欄位為必填。')));

  const shortcuts = el('div', 'we-shortcuts');
  form.append(shortcuts);
  const scope = section('01', t('Action and authority', '行動與權責'));
  const first = row();
  scope.append(first);
  const family = field(first, 'family', t('Decision type', '決策類型'), old.family || Object.keys(meta.names)[0],
    {choices: choices(meta.names), disabled: !!proposal});
  const identifier = field(first, 'id', t('Proposal ID', '提案編號'),
    old.id || 'P-' + Math.random().toString(36).slice(2, 9).toUpperCase(),
    {...required, pattern: '[A-Za-z0-9\\-]{1,64}', maxLength: 64, readOnly: !!proposal});
  const jurisdiction = field(first, 'jurisdiction', t('Jurisdiction', '司法管轄區'), old.jurisdiction || 'TW', required);
  const action = field(first, 'action', t('What will the organization commit to?', '組織要承諾什麼？'),
    display(old.action), {...required, type: 'textarea', span: true});
  const context = row();
  scope.append(context);
  const actorHolder = el('div', 'we-wide we-grid');
  context.append(actorHolder);
  const site = field(context, 'site', t('Site or operating unit', '廠區或營運單位'), old.site, required);
  const owner = field(context, 'owner', t('Decision owner', '決策負責人'), display(old.owner), required);
  const route = field(context, 'route', t('Proposed approval route', '預定核准流程'), display(old.route),
    {...required, type: 'textarea', span: true});

  const timing = section('02', t('Timing and priorities', '時程與目標'));
  const second = row();
  timing.append(second);
  const actionDate = field(second, 'date', t('Action date', '行動日期'), old.date, date);
  const cutoff = field(second, 'cutoff', t('Evidence through', '證據截止日'), old.cutoff || '2026-12-12',
    {...date, min: old.cutoff || ''});
  const priceDate = field(second, 'priceDate', t('Estimates as of', '估價基準日'), old.priceDate || cutoff.value, date);
  const objectives = field(second, 'objectives', t('Objectives', '決策目標'), display(old.objectives),
    {...required, type: 'textarea', span: true});
  const preference = field(second, 'preference', t('Rank eligible plans by', '合格方案排序'), old.preference || 'open',
    {choices: [['open', t('Leave open', '暫不排序')], ['cost', t('Lowest upper cost', '最低成本上限')],
      ['speed', t('Fewest days', '最短天數')]]});
  const cap = field(second, 'capBps', t('Spending limit · basis points', '支出上限 · 基點'), old.capBps,
    {...number, placeholder: t('No limit set', '未設定上限'), max: 10000});
  preference.parentElement.classList.add('we-double');
  site.parentElement.classList.add('we-double');
  timing.append(note(t('One basis point is 0.01% of FY2025 consolidated group assets. Use this optional preference only with a verified asset figure. Later dates project the 12 Dec 2026 legal snapshot.',
    '一基點為 2025 年度集團合併資產的 0.01%。此偏好為選填，需有已核實的資產資料。後續日期依 2026 年 12 月 12 日法規快照推估。')));

  const options = section('03', t('Plans and evidence', '方案與證據'));
  const limits = note('');
  limits.classList.add('we-scope');
  const deck = el('div', 'we-deck');
  options.append(limits, note(t('Enter up to four plans. The first is the proposal. Deferral stays available. Unknown quantities may be left blank.',
    '最多輸入四個方案。第一個為原提案，另可選擇暫緩。未知數值可留白。')), deck);
  const addPlan = button(t('+ Add alternative', '＋ 新增替代方案'), () => makePlan());
  options.append(addPlan);

  let reason;
  if (proposal) {
    reason = field(options, 'reason', t('What changed and why?', '修改內容與原因'), '', {...required, type: 'textarea'});
    options.append(note(t('Earlier evidence stays linked to its original scope. Editing the action or plan name can invalidate earlier support. Edited text is kept in the language entered.',
      '既有證據保留原適用範圍。修改提案內容或方案名稱可能使原證據不再適用。修訂文字以輸入的語言保存。')));
  }
  const error = el('p', 'we-error');
  error.hidden = true;
  error.setAttribute('role', 'alert');
  error.tabIndex = -1;
  const footer = el('div', 'we-row we-footer');
  const submit = el('button', 'we-submit', proposal ? t('Reassess proposal', '重新評估提案') : t('Evaluate proposal', '評估提案'));
  submit.type = 'submit';
  footer.append(button(t('Cancel', '取消'), onCancel), submit);
  form.append(error, footer);

  const drafts = new Map();
  let draft;
  const keyLabel = key => key === 'filing' && family.value === 'treasury'
    ? t('Prior report + central bank copy', '事前申報並副知中央銀行') : display(evidenceNames[key] || key);
  function addRecord(card, plan) {
    const node = el('div', 'we-evidence');
    const inputs = row();
    const keys = Object.keys(meta.bindings[family.value]);
    const key = field(inputs, 'key', t('Evidence for', '證明事項'), '',
      {required: true, choices: [['', t('Choose a requirement', '選擇要求')], ...keys.map(k => [k, keyLabel(k)])]});
    const state = field(inputs, 'state', t('Evidence finding', '證據判定'), 'unknown', {choices: choices(states)});
    const recorded = field(inputs, 'recorded', t('Recorded on', '紀錄日期'), cutoff.value, date);
    const ref = field(inputs, 'ref', t('Reference or reason', '參考編號或原因'), '', {...required, span: true});
    const mismatch = el('details');
    mismatch.append(el('summary', '', t('Different entity, site or date?', '證據涉及其他主體、場域或日期？')));
    const custom = row();
    const entity = field(custom, 'entityOverride', t('Evidence business ID', '證據統一編號'), '', {pattern: '[0-9]{8}'});
    const siteOverride = field(custom, 'siteOverride', t('Evidence site', '證據場域'), '');
    const period = field(custom, 'period', t('Covered date', '涵蓋日期'), '', {type: 'date'});
    mismatch.append(custom);
    const remove = button(t('Remove entry', '移除此筆'), () => {
      plan.entries.delete(node);
      node.remove();
      plan.add.focus();
    });
    node.append(inputs, mismatch, remove);
    card.append(node);
    plan.entries.set(node, () => {
      const record = {option: plan.id, key: key.value, state: state.value, recorded: recorded.value, ref: ref.value.trim()};
      for (const [name, f] of Object.entries({entity, site: siteOverride, period})) {
        if (f.value.trim()) record[name] = f.value.trim();
      }
      return record;
    });
    key.focus();
  }

  function refreshShortcuts() {
    shortcuts.replaceChildren();
    if (draft.plans.size < 2) return;
    shortcuts.append(el('span', '', t('Jump to', '快速前往')));
    for (const [card, plan] of draft.plans) {
      shortcuts.append(button(plan.label.value.trim() || plan.id, () => {
        plan.label.focus({preventScroll: true});
        card.scrollIntoView({block: 'start'});
      }));
    }
    if (reason) shortcuts.append(button(t('Revision note', '修訂說明'), () => reason.focus()));
  }

  function makePlan(original) {
    const previous = draft.plans;
    let serial = previous.size + 1;
    while (draft.used.has('plan-' + serial)) serial++;
    const id = original?.id || 'plan-' + serial;
    draft.used.add(id);
    const plan = {id, entries: new Map()};
    const card = el('fieldset', 'we-plan');
    const title = el('legend', '', (previous.size ? t('Alternative', '替代方案') : t('Proposed plan', '原提案')) + ' · ' + id);
    card.append(title);
    if (previous.size) {
      card.append(button(t('Remove plan', '移除方案'), () => {
        previous.delete(card);
        refreshShortcuts();
        card.remove();
        addPlan.disabled = false;
        addPlan.focus();
      }));
    }
    const terms = row();
    const label = field(terms, 'label', t('Plan name', '方案名稱'), display(original?.label), {...required, span: true});
    plan.label = label;
    label.addEventListener('change', refreshShortcuts);
    const days = field(terms, 'days', t('Estimated days to complete overall plan', '整體方案預估完成天數'), original?.days, number);
    const low = field(terms, 'low', t('Low cost · TWD', '成本下限 · 新臺幣元'), original?.low, number);
    const high = field(terms, 'high', t('High cost · TWD', '成本上限 · 新臺幣元'), original?.high, number);
    const inputs = row();
    const fields = {};
    for (const [name, [kind, en, tw]] of Object.entries(meta.fields[family.value])) {
      const config = kind === 'bool' ? {choices: [['', t('Unknown', '未知')], ['true', t('Yes', '是')], ['false', t('No', '否')]]}
        : kind === 'int' ? {...number, max: 1e9} : {type: kind};
      const caption = family.value === 'environment' && name === 'completion'
        ? t('Commitment milestone date', '承諾事項預定完成日') : t(en, tw);
      fields[name] = field(inputs, name, caption, original?.inputs?.[name], config);
    }
    card.append(terms, el('h4', '', t('Operating assumptions', '營運假設')), inputs);
    const prior = records.filter(r => r.option === id);
    if (prior.length) {
      const log = el('details', 'we-log');
      log.append(el('summary', '', t('Earlier records', '歷次證據') + ' · ' + prior.length));
      for (const r of prior) {
        log.append(note([r.recorded, keyLabel(r.key), display(states[r.state]), r.ref].join(' · ')));
      }
      card.append(log);
    }
    const additions = el('div');
    plan.add = button(t('+ Add evidence', '＋ 新增證據'), () => addRecord(additions, plan));
    card.append(el('h4', '', t('Evidence', '證據')), note(t(
      'New entries apply to the submitted plan. Use a later recorded date to supersede a finding. Opposing entries on the same day remain in conflict.',
      '新增紀錄適用於本次送出的方案。更新判定請填較晚的紀錄日期。同日相反的證據將保留衝突。')), additions, plan.add);
    plan.read = () => {
      if ((low.value === '') !== (high.value === '') || low.valueAsNumber > high.valueAsNumber) {
        low.focus();
        throw new Error(t('Give both costs, lower first, or leave both blank.', '請依低至高填入成本上下限，或兩者皆留白。'));
      }
      const value = input => {
        if (!input.value.trim()) return null;
        if (input.type === 'number') return input.valueAsNumber;
        if (input.tagName === 'SELECT') return input.value === 'true';
        return input.value.trim();
      };
      return {id, label: edited(label, original?.label), days: value(days), low: value(low), high: value(high),
        inputs: Object.fromEntries(Object.entries(fields).map(([k, f]) => [k, value(f)]))};
    };
    previous.set(card, plan);
    deck.append(card);
    refreshShortcuts();
    addPlan.disabled = previous.size >= 4;
    if (!original) label.focus();
  }

  function chooseFamily() {
    if (draft) draft.site = site.value;
    const kind = family.value;
    limits.textContent = display(meta.limits[kind]);
    if (kind === 'environment') {
      limits.textContent += t(' The commitment milestone may precede completion of the overall plan. Enter the milestone date separately from estimated project days.',
        '承諾事項可能早於整體方案完成。請分別填寫該事項的預定完成日與整體方案預估天數。');
    }
    if (drafts.has(kind)) {
      draft = drafts.get(kind);
      actorHolder.replaceChildren(...draft.controls);
      site.value = draft.site;
      draft.toggle();
      refreshShortcuts();
      deck.replaceChildren(...draft.plans.keys());
      addPlan.disabled = draft.plans.size >= 4;
      return;
    }
    if (draft) site.value = '';
    actorHolder.replaceChildren();
    deck.replaceChildren();
    const ids = Object.keys(meta.actors[kind]);
    const choices = ids.map(id => {
      const company = companies.get(id);
      const unit = kind === 'treasury' ? ' · OBU ' + company.obuCode : '';
      return [id, id + ' · ' + t(company.name, company.nameZh) + unit];
    });
    const actor = field(actorHolder, 'entity', t('Acting legal entity', '行動法律主體'),
      old.entity && !ids.includes(old.entity) ? 'other' : old.entity,
      {required: true, choices: [['', t('Select an entity', '選擇主體')], ...choices, ['other', t('Other business ID', '其他統一編號')]]});
    const custom = field(actorHolder, 'businessId', t('Eight-digit business ID', '八碼統一編號'),
      actor.value === 'other' ? old.entity : '', {pattern: '[0-9]{8}', inputMode: 'numeric', maxLength: 8});
    const toggle = () => {
      custom.required = actor.value === 'other';
      custom.parentElement.hidden = custom.disabled = !custom.required;
      const company = companies.get(actor.value);
      site.placeholder = kind === 'treasury' && company ? 'OBU ' + company.obuCode : '';
    };
    toggle();
    actor.addEventListener('change', toggle);
    draft = {toggle, controls: [...actorHolder.children], entity: () => actor.value === 'other' ? custom.value : actor.value,
      plans: new Map(), used: new Set(records.map(r => r.option))};
    drafts.set(kind, draft);
    for (const o of old.options || [{}]) makePlan(o);
  }
  family.addEventListener('change', chooseFamily);
  chooseFamily();
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (submit.disabled) return;
    submit.disabled = true;
    error.hidden = true;
    try {
      if (priceDate.value > cutoff.value) throw new Error(t('The estimate date must be on or before the evidence cutoff.',
        '估價基準日不可晚於證據截止日。'));
      const plans = [...draft.plans.values()];
      const p = {id: identifier.value.trim(), family: family.value, entity: draft.entity(), site: site.value.trim(),
        jurisdiction: jurisdiction.value.trim().toUpperCase(), action: edited(action, old.action), date: actionDate.value,
        cutoff: cutoff.value, objectives: edited(objectives, old.objectives), owner: edited(owner, old.owner),
        route: edited(route, old.route), preference: preference.value, currency: 'TWD', priceDate: priceDate.value,
        capBps: cap.value ? cap.valueAsNumber : null, options: plans.map(plan => plan.read()), records: structuredClone(records)};
      const add = plans.flatMap(plan => [...plan.entries.values()].map(read => read()));
      await onSubmit({proposal: p, reason: reason?.value.trim() || '', add});
    } catch (err) {
      error.textContent = err.message || String(err);
      error.hidden = false;
      error.focus();
    } finally {
      submit.disabled = false;
    }
  });
  container.replaceChildren(form);
  heading.focus();
}
