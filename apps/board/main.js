import {editor, evidenceNames} from './editor.js'
import {ledger} from './ledger.js'

const $ = s => document.querySelector(s)
const local = document.documentElement.dataset.mode === 'local'
const repo = 'https://github.com/andydrewie/world-standards-engine'
const guide = repo+'/blob/240cd51b70cf3981affcafab408d5216684d5550/docs/BOARD.md'
const langKey = () => zh ? "zh-Hant" : "en"
const t = (en,tw) => zh ? tw : en
const raw = s => Array.isArray(s) ? s[+zh] : s
const esc = v => String(v).replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[x])
const tr = s => esc(raw(s) ?? t('Unknown','未知'))
const w = s => tr(Object.hasOwn(meta.words,s) ? meta.words[s] : s)
const val = x => x==null ? w("unknown") : typeof x==='boolean' ? w(x?'yes':'no') : tr(x)
const money = x => x==null ? w('unknown') : x.toLocaleString('en-US')
const link = (u,title) => `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(title)} ↗</a>`
const list = xs => xs.join(' · ')
const opt = (v,title,chosen) => `<option value="${esc(v)}" ${chosen?'selected':''}>${title}</option>`
const btn = (id,text,cls='plain') => `<button id="${id}" class="${cls}">${text}</button>`
const tag = status => `<span class="tag ${esc(status)}">${w(status)}</span>`
const selected = b => `aria-pressed="${b}"`
const issue = f => !['satisfied','not-applicable'].includes(f.evaluation)
let zh = new URLSearchParams(location.search).get('lang')==='zh-Hant'
let meta, stages, index, current, doc, v, p, a, active, rule, tab='meeting', revision, generation=0
let busy = false, modified = false

async function request(url,data,blob=false) {
  const res = await fetch(url, data ? {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)} : {})
  if (!res.ok) {
    const err=await res.text()
    throw Error(res.status===422?JSON.parse(err).error:err.slice(0,200))
  }
  return blob ? res.blob() : res.json()
}
function fail(err) {
  if(!doc) $('#record').replaceChildren()
  const el=$('#error')
  el.hidden=false
  el.textContent=t('Unable to apply this change. ','無法完成此操作。')+err.message
  el.focus()
}
async function guard(run) {
  if(busy) return
  busy=true
  $('#error').hidden=true
  $('#record').setAttribute('aria-busy','true')
  try {await run()} catch(err){fail(err)}
  finally {busy=false;$('#record').setAttribute('aria-busy','false')}
}
function download(data,suffix,kind) {
  const u=URL.createObjectURL(data instanceof Blob ? data : new Blob([data],{type:kind}))
  const b=document.createElement('a')
  b.href=u
  b.download=p.id+'-v'+doc.versions.length+'-'+doc.head.slice(0,8)+suffix
  b.click()
  setTimeout(()=>URL.revokeObjectURL(u),3000)
}
function clearForExample() {
  return !modified || confirm(t('Replace the current proposal? Save JSON first to keep your work.','確定取代提案？請先儲存 JSON 以保留工作。'))
}
async function choose(key) {
  const id=++generation
  let data
  if(local) data=await request(key+'.json')
  else {
    const blob=await request(key+'.json',null,true)
    const bytes=await blob.arrayBuffer()
    const hash=await crypto.subtle.digest('SHA-256',bytes)
    const sum=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('')
    if(sum!==meta.packets[key]) throw Error(t('Packet version mismatch. Reload to retry.','資料版本不符，請重新載入。'))
    data=JSON.parse(new TextDecoder().decode(bytes))
  }
  if(id!==generation) return
  stages=data
  modified=false
  history.replaceState(null,'','#'+key)
  stage(0)
}
function stage(n) {
  index=n
  tab=n===2 || n===3 ? 'actions' : 'meeting'
  install(stages[n])
}
function install(packet,edited=false,focusId) {
  current=packet
  doc=packet.doc
  revision=doc.versions.length-1
  if(edited){ index=-1;modified=true }
  selectVersion(revision,focusId)
}
function selectVersion(n,focusId) {
  revision=n
  v=doc.versions[n];p=v.proposal;a=v.assessment
  const focus=focusId || v.changes[0]?.option
  active=a.alternatives.find(o=>o.id===focus)||a.alternatives[0]
  rule=active.findings.find(issue)||active.findings[0]
  draw()
}
async function event(e,add=[]) {
  const packet=await request('api/step',{doc:e.type==='create'?null:doc,event:e,add})
  const focus=e.type==='create'?undefined:e.type==='revise'?null:active.id
  tab=['revise','create'].includes(e.type)?'meeting':'actions'
  install(packet,true,focus)
}
function edit(revise) {
  if(!revise && !clearForExample()) return
  $('#editor').hidden=false; $('#desk').hidden=true;$('#tools').hidden=true
  const cancel=()=>{$('#editor').hidden=true;$('#desk').hidden=false;$('#tools').hidden=false;$('#record').focus()}
  editor($('#editor'),{meta,proposal:revise?doc.versions.at(-1).proposal:null,lang:langKey(),onCancel:cancel,
    onSubmit: async ({proposal,reason,add})=>{
      await event(revise ? {type:'revise',proposal,reason}:{type:'create',proposal},add)
      cancel();scrollTo(0,0)
    }})
  scrollTo(0,0)
}
function tools(){
  document.documentElement.lang=langKey()
  $('#skip').textContent=t('Skip to proposal','跳至提案')
  $('#tools').innerHTML=btn("language",t("繁體中文","English"))+(local?
    btn('open',t("Open JSON","開啟 JSON"))+'<input id="upload" type="file" accept=".json" hidden>'+btn('new',t('+ New proposal','＋ 新增提案'),'gold')
    :link(guide,t('Local review guide','本機審查指南')))
  $('#bar').innerHTML=`<div class="row"><label class="kicker" for="family">${t('Choose a case','選擇案例')}</label>
    <select id="family">${index<0?opt('',t('My proposal','我的提案'),true):''}${Object.entries(meta.names).map(([id,x])=>opt(id,tr(x),index>=0&&p.family===id)).join('')}</select>
    <span class="mode">${local?t('Local evaluator · simulation','本機評估 · 模擬'):t('Simulation · What if evidence is withdrawn?','模擬情境 · 佐證撤回後，哪些事項須重審？')}</span></div>
    <div class="row">${btn('save',t('Save JSON','儲存 JSON'))}${btn('brief',t('↓ Decision brief','↓ 決策摘要'))}${local?btn('xbrl','↓ XBRL')+btn('revise',t('Revise latest','修訂最新版'),'solid'):''}</div>`
  $('#family').onchange=e=>guard(async()=>{
    if(e.target.value && clearForExample()) {try {await choose(e.target.value)} catch(err){e.target.value=index<0?'':p.family;throw err}}
    else e.target.value=index<0?'':p.family
  })
  $('#save').onclick=()=>{download(JSON.stringify(doc)+'\n','.json','application/json');modified=false}
  $('#brief').onclick=()=>download(raw(current.brief),'-'+langKey()+'.txt','text/plain;charset=utf-8')
  $('#language').onclick=()=>{zh=!zh;draw();$('#language').focus()}
  if(local){
    $('#new').onclick=()=>edit(false)
    $('#open').onclick=()=>$('#upload').click()
    $('#upload').onchange=e=>guard(async()=>{
      const file=e.target.files[0]
      e.target.value=''
      if(!file||!clearForExample())return
      const packet=await request('api/step',{raw:await file.text()})
      tab='meeting';install(packet,true)
    })
    $('#revise').onclick=()=>edit(true)
    $('#xbrl').onclick=()=>guard(async()=>download(await request('api/export',{doc},true),'.zip'))
  }
  const archive=($('#wse-return')?'../portfolio/':'https://andydrewie.github.io/world-standards-engine/')+'?lang='+langKey()+'#2330-tool-review'
  $('#about').innerHTML=`<div>${t('Research edition · No company participation or permission to execute. Verify the law, scope and signatory before acting.','研究版 · 無公司參與，未授權執行。行動前請確認法規、範圍與簽署權限。')}</div>
    <div>${link(guide,t('Local setup','本機安裝'))}　${link(repo,t('Sources & verification','來源與驗證'))}　${link(archive,t('Taiwan 20 cases','臺灣 20 家企業案例'))}</div>`
}
function timeline(){
  const names=zh?['提案','新證據','附條件決議','條件達成','撤回佐證']:['Proposal','New evidence','Decision','Condition met','Withdrawal']
  return index<0?'':`<div id="steps">${names.map((x,i)=>`<button data-index="${i}" ${selected(i===index)}><span>0${i+1}</span> ${x}</button>`).join('')}</div>`
}
function change(){
  if(!v.reason)return ''
  return `<div class="delta"><b>${esc(v.reason)}</b> · ${v.unchangedFindings} ${t('findings unchanged','項未變')}
    <div>${v.changes.map(c=>`${esc(c.option)}/${esc(c.ruleId)}　${w(c.before)} → ${w(c.after)}`).join('　·　')}</div>
    <small>${v.changedInputs.map(esc).join(', ')}</small></div>`
}
function draw(){
  tools()
  const el=$('#record')
  const tabs={meeting:t('Compare','比較方案'),investigate:t('Evidence','追查佐證'),actions:t('Decision log','決策紀錄'),research:t('Prior cases','裁處與研究')}
  el.dataset.head=doc.head;el.dataset.version=v.version
  el.innerHTML=timeline()+`<div class="hero">
    <div class="kicker">${tr(a.organization.name)}　/　${esc(p.id)}　·　v${v.version}　/　${tr(meta.names[p.family])}</div>
    <h1>${tr(p.action)}</h1><div class="sub">${esc(p.site)}　·　${t('Action','行動')} <time>${p.date}</time>　·　${t('Evidence through','證據截至')} <time>${p.cutoff}</time></div></div>
    <nav>${Object.entries(tabs).map(([k,n])=>`<button id="${k}" ${selected(k===tab)}>${n}</button>`).join('')}
    ${doc.versions.length>1?`<label>${t('Review','檢視')} <select id="version">${doc.versions.map((x,i)=>opt(i,'v'+x.version,i===revision)).join('')}</select></label>`:''}</nav>
    ${revision!==doc.versions.length-1?`<p class="delta">${t('Earlier assessment. Downloads and the decision log retain the full history through the latest version.','正在檢視舊版評估。下載及決策紀錄仍涵蓋至最新版本。')}</p>`:''}
    ${doc.decision && tab!=='research'?`<p class="delta">${t('Recorded','已記錄')} v${doc.decision.version} · ${esc(doc.decision.option)} · ${w(doc.decision.state)} ${doc.needsReview?t('· Return for review','· 須再審'):''} · ${t('No execution authority','無執行權限')}</p>`:''}
    ${['meeting','investigate'].includes(tab)?change():''}<section id="view"></section>`
  if($('#version'))$('#version').onchange=e=>selectVersion(Number(e.target.value))
  for(const id of Object.keys(tabs)) $('#'+id).onclick=()=>{tab=id;draw();$('#'+id).focus()}
  for(const b of el.querySelectorAll('[data-index]')) b.onclick=()=>{stage(+b.dataset.index);$(`[data-index="${index}"]`).focus()}
  if(tab==='research')ledger($('#view'),{meta,lang:langKey()})
  else if(tab==='actions')actions()
  else assessment()
}

function label(id) {
  return tr(a.alternatives.find(o=>o.id===id)?.label ?? id)
}
function observed(f){
  return Object.entries(f.observed).map(([k,x])=>{
    const field=meta.fields[p.family][k]
    const key=field?tr(field.slice(1)):w(k)
    return `<span>${key}　<b>${['timely','consistent'].includes(k)?w(x):val(x)}</b></span>`
  }).join(' ')
}
function supporting(f){
  return f.support.map(s=>{
    const title=p.family==='treasury'&&s.key==='filing'?t('Prior report and copy','事前申報及副知'):tr(evidenceNames[s.key]||s.key)
    return `<span>${title}　<b>${w(s.fit==='matched'?s.state:s.fit)}</b></span>`
  }).join('')
}
function finding(){
  const f=rule
  return `<article class="detail">
    <div class="kicker">${label(active.id)}　/　${w(f.evaluation)}</div>
    <h2>${tr(f.title)}</h2>
    <div class="chips">${observed(f)}${supporting(f)}${Object.hasOwn(f,'operative')?`<span>${t('Operative','有效期限')} ${val(f.operative)}</span>`:''}</div>
    <div class="remedy"><b>${issue(f)?t('Next action','下一步'):t('Check on revision','修訂時檢查')}　·　${tr(f.owner)}</b>
    <div>${tr(f.next)}</div></div>
    ${list(f.authority.map(k=>link(a.sources[k].url,a.sources[k].locator)))}
    ${tab==='meeting'?btn('trace',t('Trace this finding →','追溯判定 →'),'plain trace'):''}</article>`
}
function sources(){
  const f=rule, wire=a.wire.rules.find(x=>x.id===f.ruleId)
  const paired=f.support.map(s=>`<div class="receipt">
    <b>${esc(s.key)} · ${w(s.state)} · ${w(s.fit)}</b>
    <div>${t('Expected','預期')}　${esc(s.expected.entity)} / ${esc(s.expected.site)} / ${s.expected.period} / ${s.expected.scope.slice(0,12)}</div>
    ${s.records.map(e=>`<p>${e.recorded} · ${esc(e.ref)} · ${w(e.state)}<br>${esc(e.entity)} / ${esc(e.site)} / ${e.period} / ${esc(e.scope.slice(0,12))}</p>`).join('')}
    </div>`).join('')
  return `<article class="box" id="sources" tabindex="-1"><div class="kicker">${t('Authority & reading','法源與解讀')}</div>
    ${f.authority.map(k=>a.sources[k]).map(s=>`<h3>${tr(s.title)}</h3>${link(s.url,s.locator)}
     <p>${tr(s.rule)}</p><p class="muted">${tr(s.limit)}</p>
     <details><summary>${t('Edition, effective date & use','版本、生效日及使用條件')}</summary>${esc(s.edition)} · ${val(s.effective)}
     <p>${t('Retrieved','擷取')} ${esc(s.retrieved)} · ${esc(s.rights)}</p><code>${esc(s.sha256)}</code></details>`).join('')}
     <h3>${t('Evidence match','佐證比對')}</h3>${paired||t('Computed from declared inputs above.','依上述申報資料計算。')}
     <details><summary>${t('Rule & calculation record','規則與計算紀錄')}</summary>
     <pre>${esc(JSON.stringify({wire,inputs:a.wire.alternatives.find(x=>x.id===active.id).facts,reason:f.reason,execution:a.execution},null,2))}</pre></details>
     <p>${t('Research interpretation · Baseline','研究解讀 · 基準日')} ${a.baseline} · ${t('Assume unchanged through the action. Recheck before reliance.','假設行動日前未變更。採用前請複核。')}</p>
     ${link(repo+'/blob/240cd51b70cf3981affcafab408d5216684d5550/research/board/'+({bank:'banks',treasury:'banks',environment:'env'}[p.family]||p.family)+'.md',t('Source investigation','來源調查'))}
    </article>`
}
function comparison(){
  const {finance:f,recommendation:r}=a
  const max=Math.max(1,...f.estimates.map(o=>o.high||0))
  return `<div class="options">${a.alternatives.map((o,i)=>{
    const row=f.estimates[i],best=r.alternativeId===o.id
    const range=row.high==null?w('unknown'):money(row.low)+' – '+money(row.high)
    return `<button class="option" data-id="${esc(o.id)}" ${selected(active.id===o.id)}>
      <span class="optionhead"><span class="ordinal">0${i+1}</span> ${tag(o.status)}</span>
      <strong>${tr(o.label)}</strong>
      <span class="optionrow"><b>${val(row.days)} ${t('days','天')}</b>${best?`<span class="pick">◆ ${t('Model pick','模型建議')}</span>`:''}</span>
      ${row.inconsistentDays?`<small>${t("Review duration before the required milestone","工期短於必要里程碑，請複查")}</small>`:""}<span class="range">TWD ${range}</span>
      ${row.high===null?'':`<svg viewBox="0 0 300 7" aria-hidden="true" preserveAspectRatio="none"><path stroke="#e5e8e2" stroke-width="7" d="M0 4H300"/><path stroke="#d6a146" stroke-width="7" d="M0 4H${300*row.high/max}"/><path stroke="#186855" stroke-width="7" d="M0 4H${300*row.low/max}"/></svg>`}
      ${f.capBps!==null?`<small>${w(row.capFit)} · ${t('needs','需')} ${val(row.minimumBps)} bp</small>`:''}
    </button>`}).join('')}</div>
    <div class="choice"><div><b>${r.alternativeId?label(r.alternativeId):w(r.status)}</b>　${w(r.preference)} · ${r.alternativeId?w(r.status):t('No preference winner','無優先建議')}
    ${f.capBps===null?'':` · ${f.capBps} bp ${t('limit','上限')} TWD ${money(f.capTWD)}`}</div>
    <details id="economics"><summary>${t('Trade-offs & assumptions','取捨與假設')}</summary>
     <p>${tr(p.objectives)}</p>
     ${Object.entries(r.sensitivity).map(([key,names])=>`<div>${({days:t('Fastest','最快'),low:t('Lowest floor','最低下限'),high:t('Lowest ceiling','最低上限')})[key]}　<b>${names.map(label).join(', ')}</b></div>`).join('')}
     <p>${t('Only eligible options whose entire range fits the chosen cap are ranked. Bars show hypothetical incremental outlay, base to low and gold to high, on one scale. Days cover the overall plan. Deferral is unpriced. No verified return, avoided loss or fine estimate.','只比較已符合且估計全額在自訂額度內的方案。長條以相同比例顯示假設增額支出，金色區間自下限至上限。天數指整體計畫。延期未估價。未核實收益、避免損失或罰款估值。')} ${f.asOf}</p>
     ${f.assets?`<p>${link(f.assets.provenance.entryPoint,t('FY2025 consolidated assets','2025 年合併資產'))} · TWD ${money(Number(f.assets.value))} · ${esc(f.assets.contextId)} #${esc(f.assets.factId)} · ${t('Group size does not establish cash or spending authority.','集團規模無法證明現金或支出權限。')}</p>`:''}
     <p>${t('Owner','負責人')} · ${tr(p.owner)}　${tr(p.route)}</p></details></div>`
}
function assessment(){
  const focus=tab==='investigate'
  const items=[...active.findings].sort((x,y)=>Number(issue(y))-Number(issue(x)))
  const open=items.filter(issue).length
  $('#view').innerHTML=comparison()+`<div class="pair"><div class="box" id="findings">
    <div class="kicker">${label(active.id)} · ${open} ${t('open','項待處理')}</div>
    ${items.map(f=>`<button data-rule="${f.ruleId}" ${selected(rule===f)}><span>${tr(f.title)}</span>${tag(f.evaluation)}</button>`).join('')}
    <p>${tr(a.scope)}</p></div>
    <div>${finding()}${focus?sources():''}</div></div>
    <div class="strip">${tr(p.owner)}　·　${tr(p.route)}
    ${doc.comments.map(c=>`<p>v${c.version}　${w(c.kind)}　${esc(c.author)}　${esc(c.text)}</p>`).join('')}
    ${doc.tasks.map(x=>`<p>${w(x.phase)} · ${esc(x.text)} · ${x.state==='done'?w('done'):t('Open','待辦')} · ${esc(x.owner)} · ${x.due}</p>`).join('')}
    ${btn('discuss',t('Questions & conditions →','問題與條件 →'))}</div>`
  for(const b of document.querySelectorAll('.option'))b.onclick=()=>{
    active=a.alternatives.find(o=>o.id===b.dataset.id)
    rule=active.findings.find(issue)||active.findings[0]
    assessment()
    $(`[data-id="${active.id}"]`).focus({preventScroll:true})
    if(innerWidth<780)$('#findings').scrollIntoView()
  }
  function inspect(){
    tab='investigate';draw();$('#sources').focus({preventScroll:true})
    $('.detail').scrollIntoView({block:'start'})
  }
  for(const b of document.querySelectorAll('[data-rule]')) b.onclick=()=>{
    rule=active.findings.find(f=>f.ruleId===b.dataset.rule)
    inspect()
  }
  if($('#trace'))$('#trace').onclick=inspect
  $('#discuss').onclick=()=>{$('#actions').click();$('#view').scrollIntoView()}
}

function actions() {
  const latest=doc.versions.at(-1)
  const field=(name,title,type='text',req=true)=>`<label>${title}<input type="${type}" name="${name}" ${req?'required':''}></label>`
  const select=(name,title,opts)=>`<label>${title}<select name="${name}">${opts}</select></label>`
  const choose=keys=>keys.map(k=>opt(k,w(k))).join('')
  const stamps=doc.events.filter(x=>x.event.type==='decision')
  const target=active.id+'/'+rule.ruleId
  const targets=[opt('proposal',t('Proposal','提案')),opt('assumptions',t('Assumptions','假設')),...latest.assessment.alternatives.flatMap(o=>o.findings.map(f=>{
    const key=o.id+'/'+f.ruleId
    return opt(key,esc(o.id)+' / '+tr(f.title),target===key)
  }))]
  const terms=(phase,title)=>`<fieldset><legend>${title}</legend>${field(phase,t('Action','行動'),'text',false)}
     <div class="duo">${field(phase+'Owner',t('Owner','負責人'),'text',false)}${field(phase+'Due',t('Due','到期日'),'date',false)}</div></fieldset>`
  const tasks=doc.tasks.map(task=>`<div class="receipt"><b>${w(task.phase)} · ${task.state==='done'?w('done'):t('Open','待辦')}</b>
    <p>${esc(task.id)} · v${task.version} · ${esc(task.option)} · ${esc(task.text)}</p>${esc(task.owner)} · ${task.due}　${esc(task.ref||'')}</div>`).join('')
  const enabled=local&&revision===doc.versions.length-1
  $('#view').innerHTML=`<p class="delta">${t('Simulated discussion only. Closing a task leaves the original vote in place. Only a new assessment can change findings.','僅為模擬討論。完成待辦不改變原決定。須重新評估才能改變判定。')}
    ${local?'':link(guide,t('Record your decision locally','在本機記錄決定'))}</p>
    <div class="pair"><article class="box"><h2>${t('Questions & dissent','提問及異議')}</h2>
    ${doc.comments.map(c=>`<div class="receipt"><b>v${c.version} · ${esc(c.target)} · ${w(c.kind)}</b><p>${esc(c.text)}</p>${esc(c.author)} · ${c.knowledgeDate}</div>`).join('')||t('None recorded.','尚無紀錄。')}
    ${enabled?`<form id="noteForm">${select('target',t('Attach to','關聯項目'),targets.join(''))}
      ${select('kind',t('Type','類別'),choose(['question','fact','interpretation','preference','dissent']))}
      ${field('author',t('Role','角色'))}${field('text',t('Statement','意見'))}<button>${t('Add to record','加入紀錄')}</button></form>`:''}
    <h2>${t('Conditions & follow-up','條件與追蹤')}</h2>${tasks||t('None recorded.','尚無紀錄。')}
    ${enabled&&tasks?`<form id="taskForm">
      ${select('id',t('Complete or reopen','完成或重啟'),doc.tasks.map(x=>opt(x.id,esc(x.id)+' · '+esc(x.text))).join(''))}
      ${field('ref',t('Receipt or reason','證明或原因'))}<button>${t('Update task','更新待辦')}</button></form>`:''}</article>
    <article class="box"><h2>${t('Human decision','人工決定')}</h2>
    ${stamps.map(({event:d,version})=>`<div class="receipt"><b>v${version} · ${esc(d.option)} · ${w(d.state)}</b>
      <p>${esc(d.rationale)}</p>${esc(d.owner)} · ${t('Model at vote','當時模型建議')} ${esc(doc.versions[version-1].assessment.recommendation.alternativeId||'—')}</div>`).join('')||t('No decision recorded.','尚無決定。')}
    ${enabled?`<form id="voteForm">
      ${select('option',t('Option','方案'),a.alternatives.map(o=>opt(o.id,tr(o.label),o.id===active.id)).join(''))}
      ${select('state',t('Record a choice','記錄決定'),choose(['conditional','approved','declined','deferred']))}
      ${field('owner',t('Decision owner','決策人'))}${field('rationale',t('Reason for choice','決策理由'))}
      <small>${t('Conditional choices need a precondition. Give each action an owner and due date. Approval requires an eligible plan and no open preconditions.','有條件決定須有前置事項。各項均須負責人和到期日。通過限可行方案且所有前置事項須完成。')}</small>
      ${terms('before',t('Before commitment','承諾前'))}${terms('after',t('After commitment','承諾後'))}
      <button>${t('Record simulated decision','記錄模擬決定')}</button></form>`:''}
    <h3>${t('Event history','事件紀錄')}</h3>
    ${doc.events.map(x=>`<details><summary>${x.sequence} · v${x.version} · ${({create:t('Created','新增'),revise:t('Reassessed','重評'),decision:t('Choice','決定'),task:t('Task','待辦'),comment:t('Statement','意見')})[x.event.type]}</summary><pre>${esc(JSON.stringify(x,null,2))}</pre></details>`).join('')}
    </article></div>`
  for(const form of $('#view').querySelectorAll('form'))form.onsubmit=e=>{
    e.preventDefault()
    const data=Object.fromEntries(new FormData(form))
    guard(async()=>{
      if(form.getAttribute('id')==='noteForm')return event({type:'comment',...data})
      if(form.getAttribute('id')==='taskForm')return event({type:'task',...data,state:doc.tasks.find(x=>x.id===data.id).state==='done'?'open':'done'})
      const {option,state,owner,rationale}=data
      const tasks=['before','after'].filter(k=>data[k]||data[k+'Owner']||data[k+'Due']).map(k=>({
        id:k+'-'+(doc.events.length+1),phase:k,text:data[k],owner:data[k+'Owner'],due:data[k+'Due']
      }))
      return event({type:'decision',option,state,owner,rationale,tasks})
    })
  }
}
guard(async()=>{
  document.documentElement.lang=langKey()
  meta=await (local ? request('library.json') : published.json('library.json'))
  const hash=location.hash.slice(1)
  await choose(Object.hasOwn(meta.names,hash)?hash:'labor')
})
