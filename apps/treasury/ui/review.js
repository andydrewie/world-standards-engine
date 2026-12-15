// Everything financial and every disposition comes from the local service.
// A tab is a temporary simulation. No persistence, third-party scripts or telemetry.
'use strict';
let model, anchor, tab = 'overview', scenario = 'limit', busy = false, dirty = false;
const samples = {
  initial:['Original request','原始申請'],
  change:['Payee changed','變更收款人'],
  limit:['Advance increased','提高預付款'],
  renewed:['New evidence received','收到新佐證'],
  conflict:['Conflicting legal opinions','法律意見相左'],
  withdrawn:['Confirmation withdrawn','撤回帳戶確認']
};
const tabs = {overview:['Summary','摘要'], terms:['Terms','條件'], checks:['Checks','查核'],
              history:['History','沿革'], files:['Files','檔案']};
const terms = {
  advanceMinor:['Proposed advance','本次預付'], existingMinor:['Outstanding','未結清金額'],
  limitMinor:['Gross limit','總額上限'], claimedGuaranteeMinor:['Claimed guarantee','申報擔保金額']
};
const actions = {
  account:['Account confirmation','帳戶確認'],authority:['Approval authority','核准權限'],
  capacity:['Financial capacity','財務能力'],conduct:['Business conduct','商業行為'],
  discharge:['Does payment settle the debt?','付款能否清償債務？'],exposure:['Exposure review','曝險審查'],
  identity:['Supplier identity','供應商身分'], operations:['Delivery and recovery','交付及復原'],
  ownership:['Ownership and control','所有權及控制權'],provider:['Payment provider','付款服務商'],
  recourse:['Recovery rights','追償權'], restrictions:['Trade restrictions','交易限制']
};
const states = {yes:['Yes','是'], no:['No','否'], unknown:['Unknown','不明'],
  conflict:['Conflicting','意見相左'], withdrawn:['Withdrawn','已撤回']};
const details = {
  'wrong-scope':['Applies to other terms','與本次條件不符'], matched:['Matches','相符'],
  expired:['Expired','已過期'], missing:['Missing','缺少紀錄'],...states
};
const titleFor = id => tr(actions[id.split('.')[1]] || [id,id]);
function option(value, label, selected){
  return `<option value="${esc(value)}"${selected?' selected':''}>${label}</option>`;
}
function btn(action, name, style='secondary'){
  return `<button type="button" data-do="${esc(action)}" class="${style}">${name}</button>`;
}
const go = (key,title=tr(tabs[key]),style) => btn('tab-'+key,title,style);
function dataList(rows) {
  return `<dl class="data">${rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
}
function symbol(state){
  const mark = {block:'M7 12h10',open:'M12 6v7m0 4v.5',supported:'M7 12l3 3 7-7',history:'M12 6v6l4 2'}[state];
  return `<svg aria-hidden="true" class="symbol" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="${mark}"/></svg>`;
}
const stateNames = {block:['Hold','暫緩'],open:['Open','待查'],supported:['Supported','有佐證'],history:['History','歷史']};
function badge(state) { return `<span class="tag ${state}">${symbol(state)}${tr(stateNames[state])}</span>`; }
function meter(x){
  if(x.grossMinor == null || x.limitMinor == null) return '';
  // Scale already evaluated figures for display only. No totals or policy tests here.
  const pos = val => (500 * val / Math.max(x.grossMinor,x.limitMinor)).toFixed(4);
  const split=pos(x.existingMinor), end=pos(x.limitMinor);
  return `<div class="meter" aria-hidden="true"><svg viewBox="0 0 500 12" preserveAspectRatio="none">
    <rect width="500" height="12" rx="3" fill="#40645c"/><rect width="${pos(x.grossMinor)}" height="12" rx="3" fill="#edbb75"/>
    <rect width="${split}" height="12" rx="3" fill="#86cbbb"/>
    ${x.limitStatus==='exceeded'?`<path d="M${end} 0H500V12H${end}Z" fill="#fa9572"/>`:''}
    <path d="M${end} -4v20" stroke="white" stroke-width="2"/></svg></div>`;
}
function hero(r) {
  const x = r.exposure;
  const current = r.base.native.context.advances.at(-1);
  const state={'hold-proposal':'block','seek-evidence':'open','human-review':'supported',reassess:'history'}[r.handoff];
  const qualifier = x.grossMinor==null?t('At least ','至少 '):'';
  const label = x.limitStatus==='exceeded' ?
    qualifier+amount(x.minimumExcessMinor)+t(' over limit',' 超出上限') :
    x.limitStatus==='within' ? t('Within limit','未超過上限') : t('Limit check open','上限待確認');
  const flag = r.historicalOnly?t('History only','僅供追溯'):t('As of','審查截至');
  const counted = !x.claimedGuaranteeMinor?t('This policy counts the full exposure.','本政策以總曝險計入。'):
    t(`The claimed ${amount(x.claimedGuaranteeMinor)} guarantee reduces this total by ${amount(x.guaranteeCreditedMinor)}.`,
      `申報擔保 ${amount(x.claimedGuaranteeMinor)}，依本政策可抵減 ${amount(x.guaranteeCreditedMinor)}。`);
  return `<div class="hero" data-state="${r.handoff}">
    <div><div class="flag">${symbol(state)}${flag} ${iso(r.cutoff)}</div>
    <h2>${tr(routes[r.handoff])}</h2><p class="lead">${r.historicalOnly?r.staleReasons.map(k=>tr(reasons[k])).join(' ')+' ':''}${tr(r.nextStep)}</p>
    <p class="owner">${t('Next owner','接手人')} · <strong>${tr(r.owner)}</strong></p></div>
    <div class="ledger"><div class="upper"><div><div class="sub">${t('Gross exposure','總曝險')} · USD</div>
    <b class="big">${qualifier}${amount(x.grossMinor??x.lowerBoundMinor)}</b></div><span class="accent">${label}</span></div>
    ${meter(x)}<div class="equation">${['existingMinor','advanceMinor','limitMinor'].map(k=>`<div><span class="sub">${k==='advanceMinor'?t('Proposed','本次預付'):k==='limitMinor'?t('Limit','上限'):tr(terms[k])}</span><b>${amount(x[k])}</b></div>`).join('')}</div>
    <div class="tally">${counted}</div></div>
    <div class="identity">
    <div>${t('Payee','收款人')} <strong>${esc(current.beneficiaryId)}</strong></div>
    <div>${t('Account','帳戶')} <strong>${esc(current.accountToken)}</strong></div>
    <div>${t('Instruction','指示')} <strong>${esc(current.instructionRef)}</strong></div>
    <div>${t('Due','付款日')} <strong>${iso(r.actionDate)}</strong></div></div></div>`;
}

function worklist(r){
  const tasks=r.followUp.matters;
  if(!tasks.length)return '';
  return `<section class="card" id="worklist">
      <h3>${r.historicalOnly?t('Earlier follow-ups','當時待辦事項'):t('Who follows up','後續分工')} · ${tasks.length}</h3>
      <p class="sub">${t('Ask once about related records. Resolve each finding separately.','相關佐證可一併索取，每項判斷仍須分別處理。')}</p>
      <div class="details-list">${tasks.map(m=>`<details><summary><span>${tr(m.owner)}<br><small>
         ${m.reasons.map(k=>factsLabel(r,k.id)).join(' · ')}</small></span></summary>
         <div><p>${tr(m.request)}</p>${m.reasons.map(item=>`<div class="branch">
          ${badge(item.state)} ${factsLabel(r,item.id)}
          <p class="note">${esc(item.clause)}</p>
          ${r.checks.some(v=>v.id===item.id)||r.base.native.findings.some(v=>v.ruleId===item.id)?
            btn('find-'+item.id,t('Inspect records →','查閱紀錄 →'),'plain'):''}
         </div>`).join('')}</div>
      </details>`).join('')}</div>
    </section>`;
}
function caseFacts(r){
  const a=r.base.native.context.advances, latest=a.at(-1);
  const fields={supplierId:['Supplier','供應商'],providerId:['Payment provider','支付服務商'],
    contractRef:['Contract','合約'],marketsRef:['Trade route','交易路徑']};
  return `<div class="card"><h3>${t('Order details','訂單資料')}</h3>${dataList([
    ...Object.entries(fields).map(([k,label])=>[tr(label),esc(latest[k])]),
    [t('Terms recorded','條件登錄日'),iso(latest.recordedOn)]])}</div>`;
}
function factsLabel(r,id){
  const other=r.checks.find(x=>x.id===id);
  if(other) return tr(other.title);
  if(id==='gross-limit')return tr(terms.limitMinor);
  if(id==='past-action-date')return t('Payment date passed','已過預定付款日');
  return titleFor(id);
}
function reviewState(r, item){
  if (r.blocking.includes(item.ruleId)) return 'block';
  if (r.open.includes(item.ruleId)) return 'open';
  return item.evaluation==='satisfied'?'supported':'excluded';
}
function summaryCount(r){
  const core = r.base.native.findings.filter(x=>x.sourceId==='wse-advance');
  const supplementary=r.checks;
  const summaries = [ [t('Original advance checks','原預付條件'), core.map(x=>reviewState(r,x))],
    [t('Buyer checks','買方查核'), supplementary.map(x=>x.state)] ];
  return summaries.map(([label,counts])=>`<section class="card"><h3>${label} · ${counts.length}</h3>
    <div class="counter">${['supported','open','block'].filter(k=>k!=='block'||counts.includes('block')).map(k=>
      `<div class="${k}"><strong>${counts.filter(v=>v===k).length}</strong><span>${tr(stateNames[k])}</span></div>`).join('')}</div>
    </section>`).join('');
}
function changed(r,c) {
  const snapshots = r.base.native.context.advances;
  const latest = snapshots.at(-1), older = snapshots.at(-2);
  const rows=[];
  function delta(label,oldVal,newVal){
    if(oldVal!==newVal) rows.push(`<div class="delta"><span class="sub">${label}</span>
        <strong><span class="sr-only">${t('Prior','原值')} </span>${esc(oldVal)}</strong><span class="arrow" aria-hidden="true">→</span>
        <strong><span class="sr-only">${t('Revised','本次')} </span>${esc(newVal)}</strong></div>`);
  }
  if (older && latest.recordedOn===r.cutoff) {
    for (const [k,label] of Object.entries({beneficiaryId:['Payee','收款人'],accountToken:['Account','帳戶'],
          instructionRef:['Instruction','付款指示'],supplierId:['Supplier','供應商'],providerId:['Provider','支付服務商'],
          ownershipRef:['Ownership','所有權'],contractRef:['Contract','合約'],operationsRef:['Sites','廠區'],marketsRef:['Trade route','交易路徑']})){
      delta(tr(label),older[k],latest[k]);
    }
    for(const [k,label] of Object.entries(terms)) delta(tr(label),amount(older.exposure[k]),amount(latest.exposure[k]));
  }
  if (c) delta(t('Gross exposure','總曝險'),amount(c.beforeGross),amount(c.afterGross));
  return rows.join('');
}
function overview(r){
  const c=model.comparison;
  const extra = r.checks.filter(x=>x.state!=='supported');
  const changes=changed(r,c);
  const core = k=>c[k].filter(s=>s.startsWith('wse-advance.'));
  const holds=r.blocking.map(id=>{
    const x=r.checks.find(v=>v.id===id);
    const native=r.base.native.findings.find(v=>v.ruleId===id);
    const disagreement=native?.evidenceReview.fit==='conflict';
    let message=x ? tr(x.reason) : native ? (disagreement ?
      t('Two records disagree. Reconcile the original opinions before resubmission.','兩筆紀錄不一致。請核對原始意見再重新送審。'):
      t('The records include an adverse finding.','紀錄包含不利判斷。')) :
      t('The gross test counts the full advance and all outstanding advances.','額度查核包含本次及所有未結清的預付款。');
    return `<li><b>${factsLabel(r,id)}</b><p>${message}</p>
      ${(x||native)?btn('find-'+id,t('Inspect records →','查閱紀錄 →'),'plain'):''}</li>`;
  }).join('');
  let explanation;
  if (r.historicalOnly){
    explanation=`<div class="info warning"><h3>${t('Do not use this result for action','請勿依此結果行動')}</h3>
      <p>${t('The finding at the cutoff was','當時結果為')} <strong>${tr(routes[{'hold':'hold-proposal','investigate':'seek-evidence','human-review':'human-review'}[r.status]])}</strong>.
      ${t('Check the current revision with the file owner.','請向檔案負責人核對最新版本。')}</p>
      ${go('history',t('Check history','核對沿革'))}</div>`;
  }else explanation='';
  const followUp = r.historicalOnly ? '' : r.open.length || r.manualSources.length ?
    `<section class="card"><h3>${t('Still to resolve','尚待釐清')} · ${r.open.length + r.manualSources.length}</h3>
      <p class="sub">${r.open.slice(0,3).map(id=>factsLabel(r,id)).join(t(', ','、'))}${r.open.length>3?'…':''}</p>
      ${extra.length?`<p>${tr(extra[0].owner)} · ${tr(extra[0].nextStep)}</p>`:''}
      <div class="action">${go('checks',t('Evidence','檢視佐證'))}
      ${btn('tasks',t('Follow-ups','查看分工')+' · '+r.followUp.matters.length)}</div></section>`:
    r.handoff!=='human-review'?'':`<div class="info"><h3>${t('Separate authorization required','須另行授權')}</h3><p>${t('Only an authorized person can decide whether to proceed. No payment instruction has been sent.','須由權責人員決定是否繼續。系統未送出付款指示。')}</p></div>`;
  const delta=c?`<p>${t(`${core('retained').length} original checks stayed supported. ${core('reopened').length} reopened.`,
     `原預付條件中，${core('retained').length} 項仍有佐證，${core('reopened').length} 項須重查。`)}
     ${core('alreadyOpen').length?t(`${core('alreadyOpen').length} were already open.`,`另有 ${core('alreadyOpen').length} 項原已待查。`):''}
     ${core('restored').length?t(`${core('restored').length} regained support.`,`另有 ${core('restored').length} 項重新取得佐證。`):''}</p>
     ${core('reopened').length?`<p class="note">${core('reopened').map(titleFor).join(t(' · ','、'))}</p>`:''}
     ${c.clearedBlocks.length?`<p>${t('No longer blocking','已解除的阻礙')} · ${c.clearedBlocks.map(id=>factsLabel(r,id)).join(' · ')}</p>`:''}`:
    `<p>${t('This is the first recorded version of the request.','這是本次申請的第一筆版本。')}</p>`;
  return `${explanation}<div class="cols"><div class="stack">
    <section class="card"><h2>${c?t('What changed','變更摘要'):t('First review','首次審查')}</h2>
    ${c?`<p class="sub">${iso(c.beforeCutoff)} → ${iso(r.cutoff)}</p>`:''}${changes}<div class="reading">${delta}</div>
    <div class="action">${model.form?go('terms',t('Compare terms','比較條件'),'primary'):go('history',t('Review dates','核對日期'),'primary')}
    ${go('checks',t('All checks','全部查核'))}</div></section>
    ${holds?`<section class="card"><h3>${r.historicalOnly?t('Holds at this cutoff','當時須暫緩'):t('Mandatory holds','必須暫緩的原因')} · ${r.blocking.length}</h3><ul class="todo">${holds}</ul></section>`:''}
    ${followUp}
  </div><div class="stack">${caseFacts(r)}${summaryCount(r)}
    <p class="note">${t('Counts describe evidence. The gross limit is a separate test. One mandatory hold stops referral.','件數反映佐證狀況。總額上限另計，任一必須暫緩的原因都會阻止送審。')}</p>
  </div></div>`;
}
function noEdits(r){
  return `<div class="info warning">${r.historicalOnly?t('Reassess the current file before making changes.','請重新審查最新檔案後再變更。'):
    t('No further review day remains before payment. Open another exercise to compare terms.','付款前已無其他審查日，請另選模擬案例比較。')} ${go('history',t('View history','查看沿革'))}</div>`;
}
function editTerms(r) {
  const f = model.form;
  if(!f) return noEdits(r)+caseFacts(r);
  const variants={
    cap:[t('Reduce to the limit','調降至上限'),t('Keep the same payee and use the remaining headroom.','維持收款人，僅使用剩餘額度。')],
    'original-amount':[t('Restore the first amount','恢復原始金額'),t('Keep the latest instruction and payee.','保留最新付款指示與收款人。')],
    seller:[t('Pay the supplier directly','改付供應商'),t('Restore the original account and instruction. The evidence is checked again.','恢復原帳戶與指示，重新核對佐證。')]
  };
  return `<div class="cols"><div class="card"><h2>${t('Revise the proposal','調整提案')}</h2>
    <p class="sub">${t('A change creates a new dated entry. All amounts in USD.','每次變更皆新增一筆有日期的紀錄。幣別為美元。')}</p>
    <form id="terms-form"><fieldset class="pair">
    <label>${t('Proposed payee','擬收款人')}<select name="beneficiaryId">
    ${Object.entries({'vendor-17':['Supplier · vendor-17','供應商 · vendor-17'],'affiliate-39':['Affiliate · affiliate-39','關係企業 · affiliate-39'],
        ...(!['vendor-17','affiliate-39'].includes(f.beneficiaryId)?{[f.beneficiaryId]:[f.beneficiaryId,f.beneficiaryId]}:{})}).map(([k,label])=>option(k,tr(label),k===f.beneficiaryId)).join('')}</select></label>
    ${['advanceMinor','existingMinor','limitMinor'].map(k=>`<label>${tr(terms[k])}<input type="text" name="${k}" inputmode="decimal" maxlength="18" pattern="[0-9]+([.][0-9]{1,2})?" placeholder="${tr(states.unknown)}" value="${amount(f[k],true)}" ${k==='advanceMinor'?'required':''}></label>`).join('')}
    </fieldset><p class="note">${t('Use dollars with up to two decimals. A blank balance or limit means unknown. Changing payee switches the account and instruction together.','以美元輸入，最多兩位小數。餘額或上限留白表示不明。變更收款人時一併切換帳戶及指示。')}</p>
    <div class="action"><button class="primary">${t('Review on','重新審查於')} ${iso(model.nextDay)}</button></div></form>
    </div><div class="card"><h3>${t('Try one change','試算單一變更')}</h3>
    ${model.alternatives.map(({id,fields})=>`<div class="branch"><b>${variants[id][0]}</b>
    <p class="sub">${variants[id][1]}</p>${btn('branch-'+id,t('Review','試算')+' '+amount(fields.advanceMinor)+' →')}</div>`).join('')||
        `<p class="sub">${t('Enter a different amount or payee to compare.','請更改金額或收款人進行比較。')}</p>`}
    </div></div>`;
}

function recordLane(lane,title) {
  const status = details[lane.fit] ? tr(details[lane.fit]) : esc(lane.fit);
  return `<h3>${title} · ${status}</h3>${lane.latest.map(v=>`<p>${iso(v.recorded)} · <b>${tr(states[v.state])}</b> · ${esc(v.reviewer)}
    ${v.validThrough?`<br>${t('Valid through','有效至')} ${iso(v.validThrough)}`:''}<br><code>${esc(v.ref)}</code></p>`).join('')||
    `<p>${t('No record at this cutoff.','本次截止日無紀錄。')}</p>`}`;
}
function evidenceRow(r,f){
  const state=reviewState(r,f);
  const name=f.sourceId==='wse-advance'?titleFor(f.ruleId):esc(f.locator);
  return `<details data-id="${esc(f.ruleId)}"><summary><span>${name}</span>${state==='excluded'?t('Outside scope','範圍外'):badge(state)}</summary><div>
    <p class="note">${esc(f.interpretationId)} · ${esc(f.locator)}</p>
    <p>${tr(f.question)}</p>
    ${recordLane(f.scopeReview,t('Applies here','適用性'))}
    ${recordLane(f.evidenceReview,t('Evidence','佐證'))}
    ${f.evidenceReview.reportedAdverse?`<p class="info warning">${t('An adverse record is live. Resolve the disagreement before referral.','仍有不利紀錄，送審前須先釐清爭議。')}</p>`:''}
    ${f.nextStep?`<p>${tr(f.nextStep)}</p>`:''}
    ${model.form && f.sourceId==='wse-advance'?btn('note-'+f.ruleId,t('Record a review','新增審查紀錄')):''}</div></details>`;
}
function partyRow(c,dossier) {
  const sources=[];
  for(const area of dossier?[dossier.party,dossier.capital]:[]){
    for (const [key,group] of Object.entries(area)) {
      if(key==='policy')continue;
      for(const v of Array.isArray(group)?group:[group]){
        if(c.refs.includes(v.ref)) sources.push(`<details><summary><span><code>${esc(v.ref)}</code><br>
          <small>${iso(v.recordedOn)} ${v.withdrawnOn?' · '+tr(states.withdrawn):''}</small></span></summary>
          <pre tabindex="0">${esc(JSON.stringify(v,null,2))}</pre></details>`);
      }
    }
  }
  return `<details data-id="${esc(c.id)}"><summary><span>${tr(c.title)}</span>${badge(c.state)}</summary><div>
    <p class="note">${esc(c.clause)} · ${tr(c.owner)}</p><p>${tr(c.reason)}</p>
    ${c.state==='supported'?'':`<p><strong>${t('Next','下一步')}</strong> · ${tr(c.nextStep)}</p>`}
    ${sources.length?`<h3>${t('Records examined','已查閱紀錄')} · ${sources.length}</h3>${sources.join('')}`:''}
    </div></details>`;
}
function formNote(questions) {
  const choices = (v)=>Object.entries(states).map(([key,label])=>option(key,tr(label),key===v)).join('');
  return `<details class="card" id="record-note"><summary><span>${t('Record a reviewer finding','新增審查人員判斷')}</span></summary>
    <div><p class="sub">${t('Only the chosen original question changes. Reopening this exercise resets your edits.','只更新選定的原始問題。重新開啟本範例會重設變更。')}</p>
    <form id="note-form"><fieldset class="pair"><label class="span">${t('Check','查核項目')}
    <select name="key">${questions.map(f=>option(f.ruleId,titleFor(f.ruleId),false)).join('')}</select></label>
    <label>${t('Applies to these terms','適用本次條件')}<select name="scope">${choices('unknown')}</select></label>
    <label>${t('Evidence supports it','有佐證支持')}<select name="evidence">${choices('unknown')}</select></label>
    <label>${t('Reviewer ID','審查人編號')}<input name="reviewer" maxlength="64" pattern="[a-z0-9][a-z0-9.\\-]*" placeholder="reviewer-4" required></label>
    <label>${t('Record ID','紀錄編號')}<input name="ref" maxlength="64" pattern="[a-z0-9][a-z0-9.\\-]*" placeholder="record-18" required></label>
    <label class="span" id="expiry" hidden>${t('Evidence valid through','佐證有效至')}<input name="validThrough" type="date" min="${model.nextDay}" disabled></label>
    </fieldset><p class="note">${t('Invent identifiers using lowercase letters, numbers, periods or hyphens. No private information.','僅限虛構代碼，請使用小寫英文字母、數字、句點或連字號。請勿輸入私人資訊。')}</p>
    <div class="action"><button class="primary">${t('Add record','新增紀錄')} · ${iso(model.nextDay)}</button></div>
    </form></div></details>`;
}
function formControls(){
  if(!model.controls.length) return '';
  const widgets=model.controls.map((c,i)=>{
    const blank=!c.options.some(([v])=>v===c.value);
    return `<label>${tr(c.label)}<select name="v${i}">
      ${blank?option(-1,t('Keep existing value','保留現有值'),true):''}
      ${c.options.map(([v,en,zh],j)=>option(j,esc(t(en,zh)),v===c.value)).join('')}</select></label>`;
  });
  return `<details class="card" id="record-controls"><summary><span>${t('Change buyer records','調整買方紀錄')}</span></summary>
    <div><p class="sub">${t('This adds a dated buyer file. Older objections stay active until explicitly withdrawn. Editing a past instruction cannot confirm a different one.','這會新增有日期的買方檔案。先前的異議須明確撤回才會失效。更改先前的指示紀錄無法證明本次的新指示。')}</p>
    <form id="controls-form">${['party','capital'].map(area=>`<fieldset class="stack"><legend>${area==='party'?t('Counterparty','交易對手'):t('Treasury and supply','資金與供應')}</legend>
      ${widgets.filter((_,i)=>model.controls[i].section===area).join('')}</fieldset>`).join('')}
    <div class="action"><button class="primary">${t('Recheck','重新查核')} · ${iso(model.nextDay)}</button></div>
    </form></div></details>`;
}
function checksView(r){
  const dossier=model.input.dossiers.find(d=>d.ref===r.buyerFile);
  const all=r.base.native.findings;
  const core=all.filter(f=>f.sourceId==='wse-advance');
  const other=all.filter(f=>f.sourceId!=='wse-advance');
  const rank = s=>['block','open','supported','excluded'].indexOf(s);
  const sortFirst = (items,state)=>[...items].sort((a,b)=>rank(state(a))-rank(state(b)));
  const group=(title,subtitle,rows)=>rows.length?`<section class="card"><h3>${title} · ${rows.length}</h3><p class="sub">${subtitle}</p><div class="details-list">${rows.join('')}</div></section>`:'';
  const original = items=>sortFirst(items, x=>reviewState(r,x)).map(f=>evidenceRow(r,f));
  const buyer = p=>sortFirst(r.checks.filter(c=>c.id.startsWith(p)),x=>x.state).map(f=>partyRow(f,dossier));
  return `<div class="cols"><div class="stack">
    ${group(t('Advance checks','預付款查核'),t('Open a question for the record, reviewer and scope.','點選問題即可查看紀錄、審查人與適用範圍。'),original(core))}
    ${group(t('Additional requirements','其他要求'),t('Supplementary sources in this file.','此檔案的補充來源。'),original(other))}
    ${group(t('Counterparty','交易對手'),'buyer-party/1',buyer('party-'))}
    ${group(t('Treasury and supply','資金與供應'),'buyer-capital/1',buyer('capital-'))}
    ${group(t('Missing buyer file','缺買方檔案'),t('Awaiting documentation','待補文件'),buyer('buyer-'))}
    </div><div class="stack">
    ${r.manualSources.length?`<section class="card"><h3>${t('Manual review required','須人工審查')}</h3><p>${r.manualSources.map(esc).join(' · ')}</p></section>`:''}
    ${model.form?formNote(core)+formControls():noEdits(r)}
    ${worklist(r)}
    <section class="card"><h3>${t('About these checks','查核範圍')}</h3>
    <p>${t('A fictional order and buyer policy define the checks. The review uses statements in the supplied file. It cannot verify the account, screen live lists or settle a legal question.','查核範圍由模擬訂單及買方政策界定。審查依據檔案中的陳述，無法驗證帳戶、查詢即時名單或判定法律效力。')}</p>
    <p class="note">${t('The gross exposure limit is checked separately.','總曝險上限另行查核。')}</p></section>
  </div></div>`;
}

const registry = {matched:['Matches','相符'],newer:['Newer file exists','另有新版'],unknown:states.unknown};
const previousViews = [];
function viewDays(){
  return anchor.days;
}
function historyView(r) {
  const a = r.base.native.context.advances;
  const reg=model.input.register;
  return `<div class="cols"><div class="stack"><section class="card">
    <h2>${t('As of each day','依日期重看')}</h2><p class="sub">${t('Choose a date. Later records stay in the file and prevent reliance on the old result.','選擇審查截止日。之後的紀錄仍保存在檔案中，因此不能沿用舊結果。')}</p>
    <ol class="timeline">${viewDays().map(day=>`<li><button type="button" data-day="${day}" ${day===r.cutoff?'aria-current="date"':''}>${iso(day)}</button></li>`).join('')}</ol>
    <p class="note">${t('Later entries excluded','已排除較晚的紀錄')} · ${r.excludedLater}</p>
    <div class="action">${go('overview',t('Read this summary','檢視本日摘要'))}</div></section>
    <section class="card"><h3>${t('Terms through this date','截至當日的提案條件')}</h3>
    <ul class="todo">${[...a].reverse().map(v=>`<li><b>${iso(v.recordedOn)} · ${amount(v.exposure.advanceMinor)}</b>
       <p>${esc(v.beneficiaryId)} · ${esc(v.accountToken)} · ${esc(v.instructionRef)}</p></li>`).join('')}</ul>
    </section><section class="card"><h3>${t('Buyer files through this date','截至當日的買方檔案')}</h3>
    ${r.reviewedFiles.map(v=>`<details><summary><span>${iso(v.recordedOn)} · ${esc(v.ref)}</span></summary><div>
       <p>${esc(v.reviewer)} · ${esc(v.reason)}</p><code>${v.sha256}</code></div></details>`).join('')||tr(states.unknown)}
    </section></div><div class="card">
    <h3>${t('File register','檔案登錄簿')}</h3><p>${t('Simulate what the file owner reports. A match here is a claim. WSE has no live register connection.','模擬檔案負責人所提供的狀態。相符僅代表所填陳述，WSE 未連線至真實登錄簿。')}</p>
    ${reg.state==='matched' && model.result.cutoff===anchor.result.cutoff ?
      `<form id="register-form"><fieldset><label>${t('Reported revision','通報的版本狀態')}<select name="state" required>
    <option value="" selected disabled>${t('Report a change…','回報變更…')}</option>
    ${Object.entries(registry).filter(([v])=>v!=='matched').map(([v,k])=>option(v,tr(k),false)).join('')}</select></label></fieldset>
    <div class="action"><button class="primary">${t('Flag this file','標記此檔案')}</button></div></form>` :
       `<p class="info">${t('Recorded state','登錄狀態')} · ${tr(registry[reg.state])}</p>`}
    <p class="note">${t('File digest','檔案摘要值')} · SHA-256</p><code class="hash">${r.fileSha256}</code></div></div>`;
}
function filesView(r){
  return `<div class="cols"><section class="card" id="new-file" hidden>
      <h2>${t('File awaiting review','檔案待查核')}</h2>
      <p></p>
      ${btn('cancel-file',t('Return to prior result','返回上次結果'))}
    </section><div class="stack" id="saved-copy">
    <section class="card"><h2>${t('Keep a review copy','保留審查副本')}</h2>
    <p>${t('Save both files for independent replay. The request includes the full fictional history, even when the result shows an earlier cutoff.','請同時保存兩份檔案以便獨立重現。即使結果採用較早的截止日，輸入檔仍會包含完整模擬紀錄。')}</p>
    <div class="action save-options">${btn('download-input',t('Request JSON','輸入 JSON'),'primary')}${btn('download-result',t('Result JSON','結果 JSON'),'primary')}
    ${btn('print',t('Print summary','列印摘要'))}</div>
    ${[['input',t('Request','輸入'),r.requestSha256],['result',t('Result','結果'),r.digest]].map(([key,label,hash])=>`<div class="reading"><p class="sub">${label} · SHA-256</p><code class="hash">${hash}</code>
    <details><summary><span>${t('Inspect','檢視')} · ${label}</span></summary><pre tabindex="0" dir="ltr">${esc(JSON.stringify(model[key],null,2))}</pre></details></div>`).join('')}
    <p class="note">${t('Digests identify canonical content. Keep the trusted request separately.','摘要值用於辨識標準化內容，請另存可信的原始輸入。')}</p></section></div>
    <div class="stack"><section class="card">
      <h3>${t('Taking over a review?','要接手審查嗎？')}</h3>
      <p>${t('Compare a trusted request and saved result with a dated file statement in a separate tab.','請在另一分頁以可信輸入、已儲存的結果及當日登錄證明進行比對。')}</p>
      <p><a id="receiver-link" href="${t('receive.html','receive.html?lang=zh-Hant')}" target="_blank" rel="noopener noreferrer">${t('Check a saved review','核對保存的審查')} <svg width="14" height="14" aria-hidden="true" viewBox="0 0 16 16"><path d="M4 12 13 3 M4 3h9v9" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></a></p></section>
    <section class="card"><h3>${t('Open a fictional request','開啟模擬輸入檔')}</h3>
    <p>${t('Only use fictional treasury-request/1 records. The local server reads the file in memory. Opening a file replaces this exercise.','僅使用虛構的 treasury-request/1 資料。本機伺服器在記憶體中讀取檔案。開啟檔案將取代本次模擬。')}</p>
    <form id="open-form"><fieldset><label>${t('Request JSON · up to 2 MiB','輸入 JSON · 上限 2 MiB')}<input type="file" accept=".json,application/json" name="file" required></label></fieldset>
      <div class="action"><button class="primary">${t('Open and check','開啟並查核')}</button></div></form>
    </section></div></div>`;
}

let modified = false;
function shell(){
  document.documentElement.lang=t('en','zh-Hant');
  document.title=t('Supplier advance · WSE','供應商預付款 · WSE');
  $('home').href=t('/reviews/','/reviews/zh-Hant.html');
  $('private').textContent=t('Local simulation','本機模擬');
  $('language').textContent=t('繁體中文','English');
  $('language').lang=t('zh-Hant','en');
  $('footer').innerHTML=`<p>${t('Fictional data only. This review cannot approve, release funds or publish. Save the JSON before closing the tab.','僅限模擬資料。本次審查無法核准、撥款或發布。關閉分頁前請另存 JSON。')}</p>
    <a href="${t('/reviews/','/reviews/zh-Hant.html')}">${t('All reviews','所有審查')} →</a>`;
  $('views').ariaLabel=t('Review sections','審查區段');
}
function drawHead(){
  const scenarios={...samples,...(scenario==='file'?{file:['Opened file','已開啟的檔案']}:{})};
  $('page-head').innerHTML=`<div class="row"><div>
  <div class="eyebrow">${scenario==='file'?t('Treasury · Local file','資金部 · 本機檔案'):t('Treasury · Order 42','資金部 · 訂單 42')}</div>
  <h1>${t('Supplier advance','供應商預付款')}</h1></div>
  <label class="picker">${t('Scenario','模擬案例')}${modified?t(' · edited',' · 已修改'):''}<select id="sample">
  ${Object.entries(scenarios).map(([key,label])=>option(key,tr(label),scenario===key)).join('')}</select></label></div>`;
}
function drawPanel(){
  const r=model.result;
  $('views').innerHTML=Object.entries(tabs).map(([id,label])=>`<button data-do="tab-${id}" type="button" ${tab===id?'aria-current="page"':''}>${tr(label)}</button>`).join('');
  const html={overview,terms:editTerms,checks:checksView,history:historyView,files:filesView}[tab](r);
  $('panel').innerHTML=`<div id="pending" class="info warning" role="status" hidden>${t('Unsaved changes. The last review no longer describes this draft. Submit or discard edits.','尚有未儲存的變更。上次結果不適用於草稿。請送出或捨棄變更。')}
  ${btn('discard',t('Discard edits','捨棄變更'))}</div>${html}
  ${modified?`<div class="action">${previousViews.length && !r.historicalOnly?
     btn('undo',t('Compare from the earlier terms','回原條件另做試算')):''}
    ${scenario!=='file'?btn('restart',t('Restart fictional scenario','重設本模擬案例'),'plain'):''}</div>`:''}`;
  $('panel').ariaLabel=tr(tabs[tab]);
}
function draw(selected=null){
  shell(); drawHead();
  $('outcome').classList.remove('draft');
  drawPanel();
  if(selected){
    keepFile($('open-form').elements.file,selected);
    pendingFile(selected);
  }else{
    $('outcome').innerHTML=hero(model.result);
    $('outcome').setAttribute('aria-label',tr(routes[model.result.handoff])+' · '+iso(model.result.cutoff));
    announce(false);
    $('outcome').hidden=false;
  }
  $('work').hidden=false;
  dirty=false;
}
function announce(draft){
  $('notice').textContent=draft?t('Draft. Review again.','草稿，請重新查核。'):
    tr(routes[model.result.handoff])+' · '+iso(model.result.cutoff)+' · '+tr(model.result.owner);
}
function failure(message){
  $('notice').textContent='';
  // No stale instructions or exports while an import or review is unresolved.
  if($('open-form'))$('open-form').reset();
  $('work').hidden=true;
  $('page-head').inert=true;
  $('language').disabled=true;
  $('error').innerHTML=`<b>${t('No new result.','未產生新結果。')}</b> ${esc(message)} ${btn('dismiss',model?(dirty?t('Return to draft','返回草稿'):t('Return to prior result','返回上次結果')):t('Retry','重試'))}`;
  $('error').hidden=false;
  $('error').focus();
}
function clearEdits(){
  return !dirty || window.confirm(t('Discard your unsubmitted changes?','要捨棄尚未送出的變更嗎？'));
}
function showReview(){
  $('outcome').focus({preventScroll:true});
  window.scrollTo(0,0);
}
async function run(op,fields) {
  if(busy)return;
  busy=true;
  $('notice').textContent='';
  $('error').hidden=true;
  $('loading').textContent=t('Checking the dated evidence…','正在核對具日期的佐證…');
  $('loading').hidden=false;
  $('loading').focus({preventScroll:true});
  $('work').inert=true; $('work').hidden=true;
  $('page-head').inert=true;
  $('language').disabled=true;
  try {
    const opening=op==='open'||op==='restore';
    const base=op==='view'?anchor:model;
    const req=op==='start'?{op,example:fields}:
      opening?null:{op,fields,digest:base.result.digest,input:base.input};
    // File bytes go unparsed to the same strict decoder as the CLI (including duplicate keys).
    const resp=await fetch(opening?'/api/treasury-open':'/api/treasury-lab',{
      method:'POST',headers:{'Content-Type':'application/json'},body:opening?fields:JSON.stringify(req),
      cache:'no-store',redirect:'error',credentials:'omit',signal:AbortSignal.timeout(35000)});
    const received=await resp.json();
    if(!resp.ok){
      const msg=received.version==='treasury-error/1'?received.message[locale]:t('Check your request.','請檢查輸入。');
      if(model)$('sample').value=scenario;
      failure(msg);return;
    }
    const r=received.result;
    if(r?.version!=='treasury-result/1'||!Object.hasOwn(routes,r.handoff)||
      ['publish','approve','execute'].some(k=>r.permissions[k]!==false)) throw Error();
    if(op==='restore'){
      const saved=previousViews.pop();
      modified=saved.modified;
    }else if(op==='start'||opening){
      previousViews.length=0;
      scenario=opening?'file':fields; modified=false;
    }else{
      if(op==='terms'){
        previousViews.push({input:model.input,modified});
        if(previousViews.length>16)previousViews.shift();
      }else if(op!=='view'){
        // A register warning or evidence revision cannot be reversed by history navigation.
        previousViews.length=0;
      }
      if(op!=='view')modified=true;
    }
    if(op!=='view')anchor=received;
    model=received; tab=op==='view'||op==='register'?'history':'overview';
    draw();
    $('work').inert=false;
    showReview();
  }catch {
    if(model && $('sample'))$('sample').value=scenario;
    failure(t('The local review could not be completed. Check the server and retry.','本機審查未完成。請檢查伺服器後重試。'));
  }finally{
    const failed=!$('error').hidden;
    $('language').disabled=failed;
    $('work').inert=false; $('work').hidden=failed||!model;
    $('page-head').inert=failed;
    $('loading').hidden=true;
    busy=false;
  }
}
function download(key){
  const r=model.result;
  const url=URL.createObjectURL(new Blob([JSON.stringify(model[key])+'\n'],{type:'application/json'}));
  const link=document.createElement('a');
  link.href=url;link.download=`wse-${key}-${r.cutoff}-${r.digest.slice(0,10)}.json`;
  link.click(); setTimeout(()=>URL.revokeObjectURL(url),30000);
}
function parseAmount(s){
  if(!s)return null;
  if(!/^\d+([.]\d{1,2})?$/.test(s))throw Error();
  const [whole,frac='']=s.split('.');
  const n=Number(BigInt(whole)*100n+BigInt(frac.padEnd(2,'0')));
  if(!Number.isSafeInteger(n))throw Error();
  return n;
}
function pendingFile(input){
  // Only a fresh evaluation or a deliberate return can restore instructions.
  const selected=input.files.length>0;
  $('notice').textContent=selected?t('New file selected. Open to check it.','已選擇新檔，請開啟並查核。'):
    t('Selection cleared. Choose a file or return to the prior result.','已清除選擇。請選擇檔案或返回上次結果。');
  $('outcome').hidden=true;
  $('outcome').removeAttribute('aria-label');
  $('outcome').replaceChildren();
  $('saved-copy').hidden=true;
  $('new-file').hidden=false;
  $('new-file').querySelector('p').textContent=selected?
    t('Open the selected file to check it. The prior result applies only to the previous request.','請開啟所選檔案進行查核。之前的結果只適用於原輸入。'):
    $('notice').textContent;
  $('sample').disabled=true;
  for(const button of $('views').querySelectorAll('button'))button.disabled=true;
  const alternatives=document.querySelector('#panel > .action');
  if(alternatives)alternatives.hidden=true;
}
function markDirty(event){
  if(!model||busy||!event.target.closest('form'))return;
  const f=event.target.closest('form');
  if(f.id==='open-form'){
    pendingFile(event.target);
    return;
  }
  dirty=true;
  $('pending').hidden=false;
  // Keep the layout stable while editing and hide stale action instructions.
  $('outcome').classList.add('draft');
  $('outcome').removeAttribute('aria-label');
  announce(true);
  $('outcome').innerHTML=`<div class="info warning">${t('Draft · Run the review before relying on a result.','草稿 · 請先重新查核再檢視結果。')}</div>`;
  for(const other of document.querySelectorAll('#panel form')) if(other!==f)other.inert=true;
  if(event.target.name==='evidence'){
    const yes=event.target.value==='yes';
    $('expiry').hidden=!yes;
    f.elements.validThrough.disabled=!yes;
    f.elements.validThrough.required=yes;
  }
}

document.addEventListener('input',markDirty);
document.addEventListener('change',e=>{
  if(e.target.id==='sample'){
    if(!clearEdits()||(modified&&!window.confirm(t('Replace this exercise? Save the JSON first if you need your changes.','要取代本次模擬嗎？如需保留修改，請先儲存 JSON。')))){
      e.target.value=scenario;return;
    }
    run('start',e.target.value);
  }else markDirty(e);
});
document.addEventListener('submit',e=>{
  e.preventDefault();
  if(busy)return;
  const form=e.target, v=Object.fromEntries(new FormData(form));
  $('error').hidden=true;
  if(form.id==='terms-form'){
    try{
      for(const k of ['advanceMinor','existingMinor','limitMinor']) v[k]=parseAmount(v[k]);
      if(v.advanceMinor===null || v.advanceMinor<=0)throw Error();
    }catch{
      failure(t('Enter a positive advance in USD. Use at most two decimal places.','預付款須為正數，以美元輸入，最多兩位小數。'));return;
    }
    if(Object.keys(v).every(k=>v[k]===model.form[k])){
      failure(t('Change an amount or payee before comparing.','比較前請更改金額或收款人。'));return;
    }
    run('terms',v);
  }else if(form.id==='controls-form'){
    const choices=model.controls.map((entry,i)=>{const k=Number(v['v'+i]);return k===-1?entry.value:entry.options[k][0];});
    if(choices.every((x,i)=>x===model.controls[i].value)){
      failure(t('Choose a different buyer record before submitting.','請先修改買方紀錄再送出。'));return;
    }
    run('controls',choices);
  }else if(form.id==='note-form'){
    if(!v.validThrough)v.validThrough=null;
    run('note',v);
  }else if(form.id==='register-form'){
    run('register',v.state);
  }else if(form.id==='open-form'){
    if(!v.file.size||v.file.size>2097152){failure(t('Select a nonempty file no larger than 2 MiB.','請選擇非空白且未超過 2 MiB 的檔案。'));return;}
    if(!modified||window.confirm(t('Open this file and replace your current work?','要開啟檔案並取代目前模擬嗎？')))run('open',v.file);
  }
});
document.addEventListener('click',event=>{
  const button=event.target.closest('button');
  if(!button||busy)return;
  const action=button.dataset.do;
  if(action==='dismiss'||action==='cancel-file'){
    $('error').hidden=true;
    $('language').disabled=false;
    $('page-head').inert=false;
    if(model){
      $('work').hidden=false;
      if(dirty){announce(true);$('panel').focus();}else{draw();showReview();}
    }else run('start',scenario);
    return;
  }
  if(!model)return;
  if(button.id==='language'){
    if(!clearEdits())return;
    const selected=$('new-file')?.hidden===false ? $('open-form').elements.file : null;
    locale=1-locale;
    history.replaceState(null,'',t('/treasury/','/treasury/?lang=zh-Hant'));
    $('error').hidden=true;
    draw(selected);return;
  }
  if(!action&&!button.dataset.day)return;
  if(action!=='discard'&&!clearEdits())return;
  $('error').hidden=true;
  if(dirty)draw();
  if(button.dataset.day){
    if(button.dataset.day!==model.result.cutoff)run('view',button.dataset.day);
  }else if(action.startsWith('tab-')){
    tab=action.slice(4);
    if($('outcome').hidden)draw();else drawPanel();
    $('panel').focus({preventScroll:true});
    $('views').scrollIntoView({block:'nearest'});
    if($('views').getBoundingClientRect().bottom>innerHeight*.8 || $('views').getBoundingClientRect().top<0)$('views').scrollIntoView();
  }else if(action.startsWith('branch-')){
    run('terms',model.alternatives.find(a=>a.id===action.slice(7)).fields);
  }else if(action==='tasks'){
    tab='checks';drawPanel();
    const row=$('worklist');row.querySelector('summary').focus();row.scrollIntoView();
  }else if(action.startsWith('find-')){
    tab='checks';drawPanel();
    const row=document.querySelector('[data-id="'+CSS.escape(action.slice(5))+'"]');
    row.open=true;row.querySelector('summary').focus();row.scrollIntoView();
  }else if(action.startsWith('note-')){
    $('record-note').open=true;
    const field=$('note-form').elements.key;
    field.value=action.slice(5);field.focus();$('record-note').scrollIntoView();
  }else if(action.startsWith('download-')){
    download(action.slice(9));
  }else if(action==='print'){
    const before=tab;
    tab='overview';drawPanel();window.print();
    tab=before;drawPanel();
  }else if(action==='undo'){
    const last=previousViews.at(-1);
    if(last && !model.result.historicalOnly && window.confirm(t(
       'Set this alternative aside and run a new simulation from the earlier terms? Save both files first if needed.',
       '要捨棄此試算並依原條件另做模擬嗎？如需保留本次結果，請先保存兩份檔案。')))run('restore',JSON.stringify(last.input));
  }else if(action==='restart'){
    if(window.confirm(t('Start the original exercise again? This replaces all simulated changes.',
       '要重新開始原始案例嗎？這將取代所有模擬的變更。')))run('start',scenario);
  }
});
shell();
run('start',scenario);
