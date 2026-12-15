// Separate, read-only workspace for a second reviewer. Never reuse a tab's register claim.
'use strict';
const cause = {
  ...reasons,
  'different-review-day':['The saved review is for another day.','保存結果的審查日不同。'],
  'no-independent-statement':['No separate register statement was supplied.','未收到另行提供的登錄證明。'],
  'statement-newer':['The custodian reports a newer revision.','保管人回報已有更新版本。'],
  'statement-unknown':['The custodian cannot confirm the revision.','保管人無法確認版本。'],
  'different-buyer-policy':['The buyer policy differs.','買方政策不同。'],
  'different-proposal':['The statement concerns a different proposal.','證明對應其他提案。'],
  'different-statement-day':['The register check is for another day.','登錄簿核對日不同。'],
  'different-action-date':['The scheduled payment date differs.','預定付款日不同。'],
  'different-revision':['The registered file differs.','登錄的檔案不同。'],
  'reviewer-is-custodian':['A reviewer is also the named custodian.','保管人與審查人員身分重疊。']
};
let result = null, demo = false;
function setup(){
  const lang=t('en','zh-Hant');
  document.documentElement.lang=lang;
  document.title=t('Recheck a saved review · WSE','核對保存的審查 · WSE');
  $('private').textContent=t('Local simulation','本機模擬');
  $('language').textContent=t('繁體中文','English');
  $('language').lang=t('zh-Hant','en');
  $('home').href=t('/reviews/','/reviews/zh-Hant.html');
  const back=t('/treasury/','/treasury/?lang=zh-Hant');
  $('receiver').innerHTML=`<section id="page-head">
    <p class="eyebrow">${t('For the next reviewer','交接覆核')}</p>
    <h1>${t('Is this review current?','這份審查還有效嗎？')}</h1></section>
    <div class="cols">
    <div class="card"><h2 class="card-title">${t('Check a saved review','核對保存的審查')}</h2>
    <p class="sub">${t('Use fictional JSON files only. The result must reproduce on this installation.','僅供虛構 JSON 檔案使用。審查結果須能由本機版本完整重現。')}</p>
    <form id="check-form" class="stack" tabindex="-1">
      <label>${t('Day you are checking','重新核對日')}<input name="on" type="date" value="2026-12-16" required></label>
      <label>${t('1 · Trusted request','1 · 可信輸入檔')}<input name="request" type="file" accept=".json" required></label>
      <label>${t('2 · Saved result','2 · 保存的審查結果')}<input name="saved" type="file" accept=".json" required></label>
      <label>${t('3 · Separate statement from the file owner','3 · 檔案保管人另行提供的證明')}<input name="statement" type="file" accept=".json"><small>
      ${t('Without a dated statement, a new review is required.','缺少具日期的證明時，須重新審查。')}</small></label>
      <button class="primary">${t('Check files','核對檔案')}</button>
    </form></div>
    <div class="stack">
      <div class="card"><h2 class="card-title">${t('Try the training case','試用教學案例')}</h2>
      <p>${t('A payment is on hold on 16 December. The file owner supplies a matching statement that day. See what changes on 17 December.','12 月 16 日，這筆預付款須暫緩。保管人同日提供相符的證明。隔天再查會有什麼不同？')}</p>
      <p class="sub">${t('These buttons use the built-in example only.','下列按鈕只會使用內建案例。')}</p>
      <div class="action">${['2026-12-16','2026-12-17'].map(v=>`<button type="button" data-test-day="${v}">${iso(v)}</button>`).join('')}</div></div>
      <div class="info"><h2 class="card-title">${t('Check the source separately','請另行確認來源')}</h2>
      <p>${t('Verify the file owner and channel yourself. Matching bytes cannot establish identity, authenticity or completeness.','請獨立確認檔案保管人及來源管道。檔案內容吻合仍無法確認身分、真偽或紀錄是否齊全。')}</p></div>
    </div></div>`;
  $('footer').innerHTML=`<p>${t('Local exercise only. WSE cannot authorize or send a payment.','僅供本機模擬。WSE 無法授權或執行付款。')}</p>
    <a href="${back}">${t('Start a supplier review','開始供應商審查')} →</a>`;
}
function clear(){
  result=null;
  for(const b of document.querySelectorAll('[data-test-day]'))b.removeAttribute('aria-current');
  $('error').hidden=$('outcome').hidden=true;
  $('outcome').replaceChildren();
}
function display(){
  const r=result, x=r.savedPayment;
  for(const b of document.querySelectorAll('[data-test-day]')){
    if(demo && b.dataset.testDay===r.reviewedOn)b.setAttribute('aria-current','date');
    else b.removeAttribute('aria-current');
  }
  const excess=x.minimumExcessMinor>0?
    (x.grossMinor===null?t('At least ','至少'):'')+
    t(amount(x.minimumExcessMinor)+' over limit','超限 '+amount(x.minimumExcessMinor)):'';
  $('outcome').hidden=false;
  $('outcome').ariaLabel=tr(routes[r.handoff]);
  $('outcome').innerHTML=`<div class="hero" data-state="${r.handoff}"><div>
    <div class="flag">${demo?t('Training case','教學案例'):t('File comparison','檔案比對')} · ${iso(r.reviewedOn)}</div>
    <h2>${tr(routes[r.handoff])}</h2>
    <p class="lead">${r.staleReasons.map(key=>tr(cause[key])).join(' ')}</p>
    <p class="lead">${tr(r.nextStep)}</p><p class="owner">${t('Next owner','接手人')} · <b>${tr(r.owner)}</b></p></div>
    <div class="ledger"><div class="sub">${t('Saved review','保存結果')} · ${iso(r.cutoff)}</div>
      <strong>${tr(routes[r.savedHandoff])}</strong>
      <div class="equation">${[['Proposed','本次預付',x.advanceMinor],['Gross','總曝險',x.grossMinor],['Limit','上限',x.limitMinor]]
        .map(([a,b,c])=>`<div><span class="sub">${t(a,b)} · USD</span><b>${amount(c)}</b></div>`).join('')}</div>
      ${excess?`<p class="accent">${excess}</p>`:''}
      <p>${t('Scheduled payment','預定付款日')} · ${iso(r.actionDate)}</p>
      <p class="tally">${t('Mandatory holds','必要暫緩')} · ${r.blocking.length}　${t('Open checks','待查')} · ${r.open.length}</p>
    </div>
    <div class="identity">
      <div>${t('Saved payee','存檔收款人')} <strong>${esc(x.beneficiaryId)}</strong></div>
      <div>${t('Account','帳戶')} <strong>${esc(x.accountToken)}</strong></div>
      <div>${t('Instruction','指示')} <strong>${esc(x.instructionRef)}</strong></div>
      <div>${t('Recorded','登錄日')} <strong>${iso(x.recordedOn)}</strong></div>
    </div></div>
    <details class="card reading"><summary>${t('Compare file fingerprints','比對檔案摘要值')} · SHA-256</summary>
      ${[['File','檔案',r.fileSha256],['Request','輸入',r.requestSha256],['Saved result','原結果',r.savedResultSha256],
        ['Statement','登錄證明',r.statementSha256],['This comparison','本次比對',r.digest]]
        .map(([a,b,c])=>`<p class="sub">${t(a,b)}</p><code class="hash">${c||t('No statement','無登錄證明')}</code>`).join('')}
    </details>
    <div class="action"><button id="save-check">${t('Save comparison JSON','儲存比對 JSON')}</button></div>`;
  $('outcome').focus();$('outcome').scrollIntoView({block:'start'});
}
async function read(file,limit){
  if(!file.name || !file.size || file.size>limit)throw Error();
  return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer());
}
async function submit(when){
  clear();
  demo=Boolean(when);
  $('receiver').inert=true;
  $('language').disabled=true;
  $('loading').hidden=false;
  $('loading').textContent=t('Reproducing the original review…','正在重現原審查…');
  try{
    const form=new FormData($('check-form'));
    const body=demo?{op:'exercise',on:when}:{op:'receive',on:form.get('on'),
      request:await read(form.get('request'),2097152),saved:await read(form.get('saved'),16777216),
      statement:form.get('statement').name?await read(form.get('statement'),16384):null};
    const response=await fetch('/api/treasury-recheck',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(body),cache:'no-store',redirect:'error',credentials:'omit',signal:AbortSignal.timeout(35000)});
    const r=await response.json();
    if(!response.ok||r?.version!=='treasury-recheck/1'||!Object.hasOwn(routes,r.handoff)||
       ['approve','execute','publish'].some(k=>r.permissions?.[k]!==false))throw Error();
    result=r;display();
  }catch{
    clear();
    $('error').textContent=t('No result. Check the original request, saved result, file sizes and evaluator version. Use only the matching installation.','沒有產生結果。請核對輸入及審查檔案、大小和評估版本，並使用相同版本重現。');
    $('error').hidden=false;$('error').focus();
  }finally{
    $('loading').hidden=true;$('language').disabled=false;$('receiver').inert=false;
  }
}
document.addEventListener('submit',event=>{event.preventDefault();submit(null);});
document.addEventListener('input',clear);
document.addEventListener('change',clear);
document.addEventListener('click',event=>{
  const button=event.target.closest('button');
  if(!button)return;
  if(button.dataset.testDay)submit(button.dataset.testDay);
  if(button.id==='language'){
    const field=$('check-form').elements;
    const names=['request','saved','statement'];
    const selections=names.map(n=>field[n]);
    const day=field.on.value;
    locale=1-locale;
    history.replaceState(null,'',t('/treasury/receive.html','/treasury/receive.html?lang=zh-Hant'));
    setup();
    const updated=$('check-form').elements;
    updated.on.value=day;
    names.forEach((n,i)=>keepFile(updated[n],selections[i]));
    if(result)display();else clear();
  }
  if(button.id==='save-check'&&result){
    const a=document.createElement('a');
    const u=URL.createObjectURL(new Blob([JSON.stringify(result)+'\n'],{type:'application/json'}));
    a.href=u;a.download=`recheck-${result.reviewedOn}-${result.digest.slice(0,10)}.json`;
    a.click();setTimeout(()=>URL.revokeObjectURL(u),30000);
  }
});
setup();
