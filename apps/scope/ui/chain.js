"use strict";
(() => {
const $ = q => document.querySelector(q);
const local = document.documentElement.dataset.mode === "local";
const query = new URLSearchParams(location.search);
let zh = query.get("lang") === "zh-Hant";
const t = (a,b) => zh ? b : a;
const esc = value => String(value ?? "").replaceAll("&","&amp;").replaceAll("<","&lt;")
  .replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const pair = strings => esc(t(...strings));
const btn = (id, label, cls="") => `<button id="${id}" class="${cls}">${label}</button>`;
const small = window.matchMedia("(max-width:740px)");
const view = $("#decision");
const modal = $("dialog");
let data, review, stage = "build", example = "tested", dirty = false, busy = false;
const stages = () => data.research.atlas.stages;
const current = () => review.history.at(-1);
const input = () => review.packet.steps.at(-1).input;
const check = k => data.policy.checks.find(c=>c.id===k);
const goal = k => data.policy.promises.find(p=>p.id===k);
const names = keys => keys.map(k=>pair(check(k).name)).join(t(", ","、"));
const goals = keys => keys.map(k=>pair(goal(k).name)).join(t(", ","、"));
const refs = keys => `<div class="refs">${keys.map(k=>`<a href="#source-${k}" data-source="${k}">${k} →</a>`).join("")}</div>`;
const examples = {
  base:["Original order","原始訂單","build"],
  glue:["Change adhesive","更換黏著劑","build"],
  tested:["Submit tests","補交測試","build"],
  refused:["Consent refused","拒絕變更","build"],
  written:["Consent received","取得同意","build"],
  source:["Switch processor","改用加工廠","refine"],
  air:["Switch to air","改走空運","ship"],
  combined:["Processor + air","加工與運輸同時變更","parts"],
  withdraw:["Withdraw evidence","撤回佐證","ore"]
};
const states = {
  "ready-within-assessed-scope":["Send for human review","可提交人工審查"],
  "review-required":["Resolve the open questions","釐清未決事項"],
  "blocked-under-assessed-rules":["Hold the proposed change","暫緩擬議變更"],
  blocked:["Hold","暫緩"],satisfied:["Supported","有佐證"],unresolved:["Open","待釐清"],
  "not-applicable":["Outside this review","本次範圍外"],missing:["No record","缺少紀錄"],
  yes:["Supported","有佐證"],no:["Requirement unmet","未符合"],unknown:["Unknown","未知"],
  withdrawn:["Withdrawn","已撤回"],conflict:["Conflicting evidence","證據衝突"],
  "wrong-scope":["Covers another configuration","適用於其他組態"],computed:["Calculated","已計算"],
  scope:["Terms to verify","須確認的條款"],review:["WSE review question","WSE 審查問題"],
  buyer:["Buyer specification if adopted","買方規格，須確認採用情況"],calculation:["Calculation","計算"],
  terms:["Published terms","公開條款"],reported:["Reported","公開紀錄"],planned:["Announced plan","已公告計畫"],
  listing:["Retail offer","零售資訊"],method:["Method","方法"],filing:["Issuer filing","公司申報"],
  auto:["Automatic","自動"],custom:["Additional checks","自選擴充"],all:["All checks","全部檢查"]
};
const label = k => states[k] ? pair(states[k]) : esc(k);
const fit = item => label(item.fit==="matched" ? item.state : item.fit);
const format = x => x==null ? t("Unknown","未知") : String(x).replace(/^-?\d+/, d=>d.replace(/\B(?=(\d{3})+(?!\d))/g,","));
const showError = msg => {
  const error=$("#error"); error.hidden=!msg; error.textContent=msg || "";
  if(msg) error.focus();
};
const leave = () => !dirty || confirm(t("Leave this review without saving the latest changes?","是否放棄尚未儲存的審查變更？"));
function download(name, value) {
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:"application/json"}));
  a.download=name+".json"; a.click(); setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function selectExample(key) {
  const {packet,ledger,limits,actions,brief}=data.examples[key];
  review={packet,ledger,limits,actions,brief,history:packet.steps.map(s=>data.snapshots[s.digest]),
          sources:data.research.sources,model:data.policy};
  example=key; stage=examples[key][2]; dirty=false;
}
function shell() {
  document.documentElement.lang=t("en","zh-Hant");
  document.title=t("Decision brief","決策摘要")+" · World Standards Engine";
  $("#skip").textContent=t("Skip to decision","跳到決策結果");
  $("#nav").innerHTML=`<span class="brand"><span class="mark" aria-hidden="true"><i></i><i></i><i></i></span>World Standards Engine</span>
    <div class="row">${local || document.documentElement.dataset.site ?
      `<a id="review-index" class="quiet button" href="reviews/${t("","zh-Hant.html")}">${t("All reviews","所有審查")}</a>` : ""}
    ${btn("lang",t("繁體中文","English"))}
    ${btn("work-toggle",t("Order details","訂單細節"),"primary")}</div>`;
  $("#intro").innerHTML=`<div><div class="eyebrow">${t("Apple · Public research","Apple · 公開研究")} &nbsp; / &nbsp; ${data.research.atlas.observed}</div>
    <h2>${t("What changes when a supplier changes?","供應商一變，哪些承諾受影響？")}</h2></div>
    <div><p>${t("Choose a stage to see who buys what, where the evidence ends and what to ask for next.",
      "選取階段，查看誰向誰採購、佐證到哪裡為止，以及下一步該查什麼。")}</p>
    <div class="meta" id="mode-note">${local ? t("Local workspace · Start a new review or explore the examples.","本機工作區 · 可新增審查或探索案例。") :
    t("Prepared examples · Explore and export. New inputs run locally.","預先計算案例 · 可探索及匯出。新增資料須在本機執行。")}</div></div>`;
  $("#limits").innerHTML=`<p>${t("Each connection has its own scope. The arrows show possible handoffs across periods and markets. No continuous chain of custody for a phone, company participation or blanket compliance is established.",
    "各段連結有不同範圍。箭頭呈現跨時期及市場的可能移交，無法證明個別手機的完整保管鏈、企業參與或全面合規。")}</p>
    <p>${t("Lean evaluates scoped evidence and prerequisites. Python selects questions and computes freight. People confirm terms, sources and outcomes. This review never grants permission to act or publish.",
    "Lean 判讀特定範圍的佐證與前提，Python 選取問題並計算運輸。條款、來源及結果由人員確認。審查不授予執行或發布權限。")}</p>
    ${document.documentElement.dataset.site?`<p><a href="scope/${t("","?lang=zh-Hant")}">${t("Scope 1 evidence review","範疇一佐證審查")} →</a></p>`:""}
    <p class="code">${document.documentElement.dataset.commit?`<a href="https://github.com/andydrewie/world-standards-engine/tree/${esc(document.documentElement.dataset.commit)}">${esc(document.documentElement.dataset.commit.slice(0,8))}</a> · `:""}${data.policy.version} · ${data.research.atlas.version} · ${t("Local setup","本機啟動")} ./scripts/review --decision · /chain.html</p>`;
}
function diagram() {
  if(!data) return;
  const box=$("#diagram");
  box.innerHTML=data.drawings[t("en","zh")+(small.matches?"-small":"")];
  const svg=box.querySelector("svg");
  svg.setAttribute("role","group");
  svg.setAttribute("aria-label",t("Select a stage of the supply chain","選取供應鏈階段"));
  for(const node of svg.querySelectorAll("[data-stage]")){
    node.setAttribute("role","button");
    node.setAttribute("tabindex",0);
    node.setAttribute("aria-controls","inspector");
    node.setAttribute("aria-pressed",node.dataset.stage===stage);
  }
}
function stageImpact(id){
  const selected=data.policy.checks.filter(c=>c.stage===id);
  const active=selected.filter(c=>current().checks[c.id].affects.length);
  const outcomes=[...new Set(active.flatMap(c=>current().checks[c.id].affects))];
  return `<div class="linked"><div class="eyebrow">${review.packet.case.example?t("Fictional order","虛構訂單"):t("Current review","本次審查")} · ${esc(review.packet.case.order)}</div>
    <h3>${t("What depends on this stage?","哪些承諾仰賴此階段？")}</h3>
    ${active.length ? `<p>${goals(outcomes)}</p>${active.map(c=>`<div class="row between">
      <span>${pair(c.name)}</span><b>${fit(current().checks[c.id])}</b></div>`).join("")}` :
      `<p>${t("No check here is active in this review. Confirm scope before extending the order.",
          "此階段尚無本次審查項目。擴大訂單前須確認範圍。")}</p>`}
    ${btn("to-order",t("Inspect the order ↓","檢視訂單 ↓"),"quiet")}
    </div>`;
}


function inspect(key,scroll=false) {
  stage=key;
  const item=stages().find(s=>s.id===key);
  const panel=$("#inspector");
  for(const node of document.querySelectorAll("#diagram [data-stage]"))
    node.setAttribute("aria-pressed",node.dataset.stage===key);
  panel.dataset.stage=stage;
  panel.innerHTML=`<div><div class="lead"><div class="eyebrow">0${stages().indexOf(item)+1}　${pair(item.name)}</div>
    <h2>${pair(item.title)}</h2><p id="stage-note">${pair(item.summary)}</p>
    <p class="next"><strong>${t("Next request","下一步查核")}</strong><br>${pair(item.request)}</p></div><div id="linked-order">${stageImpact(stage)}</div></div>
    <div><div class="eyebrow">${t("Separate public records · No unit traced","不同公開紀錄 · 未追溯個別裝置")}</div>
    ${item.links.map(l=>`<section class="trace">
      <h3>${esc(l.provider)} <span class="arrow">→</span> ${esc(l.recipient)}</h3>
      <p><strong class="group">${label(l.kind)}</strong>　${pair(l.detail)}</p>
      <p class="muted">${pair(l.missing)}</p>${refs(l.sources)}</section>`).join("")}
    ${stage==="refine" ? financial() : ""}
    ${btn("return-map",t("↑ Choose another stage","↑ 選擇其他階段"),"quiet")}</div>`;
  if(scroll && (small.matches || panel.getBoundingClientRect().top>innerHeight*.68))
    panel.scrollIntoView({block:"start"});
}
function financial(){
  const f=data.research.filing;
  const millions=id=>Number(f.observations.find(r=>r.id===id).value)/1e6;
  return `<div class="fact"><span class="eyebrow">Inline XBRL · MP Materials · ${f.contexts["c-174"].instant}</span>
  <p class="metric">USD ${millions("f-949")}m + ${millions("f-950")}m = ${millions("f-948")}m</p>
  <p>${t("Current and noncurrent contract liabilities. The tagged customer is Apple. The sum cannot establish cash received or delivery.",
    "流動與非流動合約負債。標記客戶為 Apple。合計無法證明已收現金或交貨。")}</p>
  <p class="code">mp:AppleMember · c-174 · f-949 + f-950 · Arelle ${f.processor.version}</p></div>`;
}
function metrics() {
  const p=data.research.product;
  const titles={materialsProcess:["Materials & processes","材料與製程"],productionElectricity:["Production electricity","生產用電"],
    renewableEnergy:["Renewable energy","再生能源"],charging:["Charging","充電"],transport:["Transport","運輸"],endOfLife:["End of life","生命終期"]};
  $("#metrics").innerHTML=`<details><summary>${p.model} · ${p.region} ${p.storageGB} GB　${t("Where does the","生命週期排放估算")} ${p.kgCO2e} kg CO₂e ${t("estimate come from?","如何計算？")}</summary>
    <div class="columns"><div><div class="metric">${p.kgCO2e} kg CO₂e</div>
    <p>${t("Apple’s launch estimate covers the device, in-box accessories, packaging and three years of use. The 512 GB model has a different total.","Apple 上市時的估算涵蓋裝置、隨附配件、包裝及三年使用。512 GB 版本有不同總量。")}
    ${p.otherConfiguration.kgCO2e} kg CO₂e.</p>
    <p class="muted">${t("Reported rounding retained. The transport share is no substitute for shipment data.","保留原報告四捨五入數值。運輸占比無法替代貨件資料。")}</p>${refs([p.source])}</div>
    <div class="bars">${Object.entries(p.shares).map(([k,v])=>`<div>${pair(titles[k])}
      ${v.startsWith("<")?"<span></span>":`<meter aria-label="${pair(titles[k])}" max="100" value="${parseInt(v,10)}"></meter>`}<b>${esc(v)}</b></div>`).join("")}</div>
    </div></details>`;
}
function library() {
  const sources=Object.values(data.research.sources);
  $("#library").innerHTML=`${btn("research",t("Download the supply map · JSON","下載供應鏈圖 · JSON"))}<details><summary>${t("Inspect public sources","查閱公開來源")} (${sources.length})</summary>
    <p class="muted">${t("English research notes with original links. Click a title to visit its publisher. Availability, terms and editions can change.",
    "英文研究摘要附原始連結。點選標題前往發布機構網站。可用性、條款及版本可能變更。")}</p>
    ${sources.map(s=>`<section class="entry" id="source-${s.id}" tabindex="-1">
     <div class="eyebrow">${s.id} · ${esc(s.date || t("Undated","未註日期"))}</div>
     <a href="${esc(s.url)}" target="_blank" rel="noreferrer">${esc(s.title)} →</a>
     <p class="meta">${esc(s.issuer)} · ${esc(s.locator)}</p>
     <p>${esc(s.finding)}</p>${nextToReview(s.id)}<p class="muted">${esc(s.limit)}</p><small class="code">SHA-256　${s.sha256}</small>
     </section>`).join("")}</details>`;
}

function exercise(){
  $("#exercise").innerHTML=`<div class="row between"><div><span class="eyebrow">${t("Decision review","決策審查")}</span>
    <h2>${t("Test another change","比較其他變更")}</h2></div>
    ${local?`<div class="row">${btn("new-order",t("New review","新增審查"),"primary")}${btn("choose",t("Open JSON","開啟 JSON"))}
      <input hidden type="file" accept=".json,application/json" id="open-order"></div>`:""}</div>
    <p ${example?"":"hidden"}>${t("A fictional supplier has a qualified US order. Compare its original records with separate changes. A new adhesive can leave the fiber calculation intact and still require written consent.",
      "一家虛構供應商取得美國訂單的生產認可。比較原始佐證與不同變更情境。新黏著劑可能不影響纖維計算，但仍須書面同意。")}</p>
    <div class="examples">${Object.entries(examples).map(([k,name])=>`<button data-example="${k}" aria-pressed="${example===k}">${pair(name)}</button>`).join("")}</div>
    <p class="meta" ${["glue","tested","refused","written"].includes(example)?"":"hidden"}>${t("“Submit tests” also adds the notice, material review and updated estimate. The last question is written consent.",
      "「補交測試」也納入通知、材料審查及更新後的估算。最後仍須查證書面同意。")}</p>`;
}
function changeList(r) {
  const fields={feed:["Input lot","投入批次"],processor:["Processor","加工廠"],equipment:["Equipment","設備"],
    pack:["Packaging","包裝"],adhesive:["Adhesive","黏著劑"],lane:["Route","路線"],days:["Days","天數"],
    factors:["Emission factors","排放係數"],service:["Service","服務"]};
  const items=Object.entries(r.changes).map(([key,change])=>{
    const display=val=>esc(Array.isArray(val) ? val[0] : val);
    return `<span>${pair(fields[key])}　${Array.isArray(change.before)&&change.before[0]===change.proposed[0]
      ? t("Details changed","細節已變更") : display(change.before)+" → "+display(change.proposed)}</span>`;
  });
  return items;
}
function changesPanel(r) {
  const items=changeList(r);
  const denied=r.requests.filter(row=>row.state==="no");
  const urgent=denied.length?denied:r.requests;
  const owners=[...new Set(urgent.map(row=>pair(row.owner)))];
  return `${items.length?`<div class="strip">${items.join("")}</div>`:""}
    ${urgent.length?`<p><b>${denied.length?t("Failed prerequisites","未符合前提"):t("Evidence needed","需要佐證")}</b>　${names(urgent.map(x=>x.id))}</p>
    <p class="muted">${t("Responsible","負責人員")}　${owners.join(t(", ","、"))}</p>`:""}`;
}
function nextToReview(key){
  const uses=current().sourceDependencies[key];
  if(!uses)return "";
  const active=[...new Set(Object.values(uses).flat())];
  return `<div class="fact"><b>${t("If this reference changes","此依據變更時")}</b><p>${names(Object.keys(uses))} → ${goals(active)}</p>
    <p class="meta">${t("Confirm the edition and impact before changing the order review.","先確認版次及影響，再修訂本次訂單審查。")}</p></div>`;
}


function requestCard(r) {
  return `<div class="request"><div class="row between"><b>${pair(r.name)}</b><span class="status">${fit(r)}</span></div>
    <p class="meta">${pair(r.owner)} · ${label(r.basis)}</p><p>${pair(r.ask)}</p>
    <p class="muted">${t("Affects","影響")}　${goals(r.affects)}</p>
    ${refs(r.sources)}
    <small class="paper-only">${r.refs.map(id=>review.ledger.find(l=>l.id===id)).filter(Boolean).map(l=>esc(l.recorded+" · "+l.ref)).join("<br>")}</small>
    </div>`;
}
function promiseCard(p) {
  const result=current().promises[p.id];
  if(!result.triggeredBy.length)return "";
  const reasons=result.triggeredBy.map(by=>by==="order" ? t("Order","訂單") :
    by.startsWith("change.") ? t("Changed activity","作業變更") : t("Added review","額外審查"));
  return `<section class="question"><div class="row between"><b>${pair(p.name)}</b><span class="status ${result.evaluation==="satisfied"?"ok":""}">${label(result.evaluation)}</span></div>
    <span class="meta">${[...new Set(reasons)].join(" · ")}</span>
    ${result.gaps.length?`<p>${pair(review.brief.commitments[p.id].alternative)}</p>`:""}
    <details><summary>${t("Check evidence","檢視佐證")} (${p.needs.length})</summary>
    ${p.needs.map(k=>{
      const c=check(k), item=current().checks[k];
      const linked=review.ledger.filter(r=>item.refs.includes(r.id));
      return `<div class="fact"><b>${pair(c.name)} · ${fit(item)}</b>
        <p class="meta">${pair(c.owner)} · ${label(c.basis)}</p>
        <p>${pair(c.ask)}</p>
        ${linked.map(r=>`<p class="meta">${esc(r.recorded)} · ${label(r.state)} · ${esc(r.ref)}</p>`).join("")}
        ${refs(c.sources)}</div>`;
    }).join("")}</details></section>`;
}
function freightPanel(result, inputs) {
  if (!result) return "";
  const sign=value=>value==null?"":Number(value)>0?"+":"";
  const display=(n,u="")=>n===null?format(n):sign(n)+format(n)+" "+esc(u);
  const mode={road:t("road","公路"),sea:t("sea","海運"),rail:t("rail","鐵路"),air:t("air","空運")};
  const summ=(r,total)=>`<p>${r.legs.map(l=>mode[l.mode]).join(" → ")} · ${total==null?format(total):format(total)+" kg CO₂e"} · ${esc(inputs.currency)} ${format(r.cost)} · ${r.days} ${t("days","天")}</p>
    <p class="meta">${r.legs.map(l=>`${format(l.km)} km × ${format(l.intensity)}`).join(" + ")}</p>`;
  return `<div class="results"><div><small>${t("Modeled transit days saved","預估節省運輸天數")}</small><strong>${format(result.daysSaved)}</strong></div>
    <div><small>${t("Change in shipment cost","貨運成本變動")}</small><strong>${display(result.deltaCost, inputs.currency)}</strong></div>
    <div><small>${t("Change in transport emissions","運輸排放變動")}</small><strong>${display(result.deltaKg,"kg CO₂e")}</strong></div></div>
    <details><summary>${t("Inspect routes and assumptions","檢視路線與假設")} · ${format(inputs.massKg)} kg</summary>
    <p>${t("Multiply each distance by its intensity in g CO₂e per tonne-km and the shipment mass in tonnes. Sum the legs and convert grams to kilograms.",
      "各段距離乘以每噸公里的公克排放係數及貨重（噸），加總後換算成公斤。")}</p>
    <div class="fact"><b>${t("Original","原案")}</b>${summ(inputs.current,result.currentKg)}</div>
    <div class="fact"><b>${t("Proposed","提案")}</b>${summ(inputs.proposal,result.proposalKg)}</div>
    <p>${esc(inputs.basis)}</p><p class="muted">${t("One shipment, transport legs only. No carrier performance or product footprint is inferred.",
      "僅估算一批貨物的運輸路段。無法據此推定承運表現或產品碳足跡。")}</p>${refs(["freight-ghg4","freight-ghg9"])}</details>`;
}
// Both panes read one evaluation. A label or a sample selection never evaluates a rule.
function buyerRecord() {
  // Only the three prepared replies have one reviewed consent record per date.
  // Follow the resolver's reference back to the proposal it actually covered.
  if(!["tested","refused","written"].includes(example))return null;
  const consent=review.brief.evidence.find(e=>e.id==="consent");
  if(consent?.refs.length!==1)return null;
  const record=review.ledger.find(row=>consent.refs.includes(row.id));
  const earlier=consent.fit==="wrong-scope" && record?.state==="yes";
  const matched=consent.fit==="matched" && ["yes","no"].includes(consent.state) && consent.state===record?.state;
  if(!earlier && !matched)return null;
  const index=review.history.findIndex(h=>h.checks.consent.refs.includes(record.id));
  if(index<0)return null;
  const scope=review.packet.steps[index].input.proposal;
  const covered=scope.adhesive;
  const proposed=input().proposal.adhesive;
  const reply=earlier ?
    t(`Only ${covered} was approved. No reply for ${proposed} was recorded by this date.`,`截至當日，買方只核准了 ${covered}，尚無 ${proposed} 的回覆紀錄。`) :
    consent.state==="no" ? t(`The buyer refused ${covered}.`,`買方拒絕改用 ${covered}。`) :
    t(`The buyer approved ${covered} in writing.`,`買方已書面同意改用 ${covered}。`);
  const coverage=earlier ? t(`Does not cover ${proposed}`,`不適用於 ${proposed}`) : t("Scope matches","與提案範圍相符");
  return {consent,record,scope,reply,coverage};
}

// Suggested instructions for the three prepared replies. These are not new
// evidence, completed notifications or additional tasks in the exported brief.
function shiftNote({record,reply}) {
  const b=review.brief;
  const {before,proposed}=b.proposalDelta.adhesive;
  const {order,site}=b.subject;
  const account=t(...check("consent").owner);
  const owner=t(...b.owner), supplier=t(...check("notice").owner);
  // The earlier packet has no later records of its own. Recognize a predecessor
  // without importing the reply from either of its alternative continuations.
  const earlier=Object.values(data.examples).some(({brief})=>
    brief.previous===b.assessment && brief.cutoff>b.cutoff);
  const warning=earlier?t(`Earlier review · ${b.cutoff} only. Do not assign work from this snapshot. Check for a later reply.`,
    `僅供回顧 ${b.cutoff} 當日情況。請先查核後續回覆，勿依這份舊紀錄派工。`):"";
  const actions={
    "seek-evidence":[
      t(`Would check the approved order file first and ask the buyer for dated written consent for ${proposed} only if no reply was on file.`,
        `當時應先查核公司核准的訂單檔案。若仍查無回覆，才向買方索取註明日期的 ${proposed} 書面同意書。`),
      t(`Would ask the supplier to hold ${proposed}.`,`當時應通知供應商暫緩改用 ${proposed}。`)
    ],
    "hold-proposal":[
      t("Keep the refusal. Any revision needs fresh, dated written consent. Check the approved order file first and request only missing records.",
        "保留拒絕紀錄。修訂提案須另有買方註明日期的書面同意。先查核公司核准的訂單檔案，只索取缺少的資料。"),
      t(`Tell the supplier to stop the switch to ${proposed}.`,`通知供應商停止改用 ${proposed} 的計畫。`)
    ],
    "human-review":[
      t(`Check the approved order file for the original ${proposed} consent. Ask the ${account.toLowerCase()} to obtain it only if missing. Send matching evidence to the authorized reviewer.`,
        `先查核公司核准的訂單檔案，確認 ${proposed} 書面同意原件是否相符。僅在缺件時請${account}補齊。核對後交由權責人員審查。`),
      t(`Tell the supplier to await internal approval for ${proposed}.`,`通知供應商改用 ${proposed} 仍須等候內部核准。`)
    ]
  }[b.handoff];
  const limit=t(`${before} is a fallback only within its approved scope. This review cannot authorize production, installation or shipment.`,
    `${before} 僅能在原核准範圍內列為備案。本次審查不授權投產、安裝或出貨。`);
  const line=(role,action)=>`<p><b>${esc(role)} <span>→</span></b> ${esc(action)}</p>`;
  const html=`${warning?`<div class="shift-warning">${esc(warning)}</div>`:""}
    ${line(owner,actions[0])}
    ${line(supplier,actions[1])}
    <p class="shift-limit">${esc(limit)}</p>`;
  const {equipment,pack,feed,processor}=input().proposal;
  const lines=[
    `${t("Fictional order","模擬訂單")} · ${order} · ${site} · ${t("Adhesive","黏著劑")} ${before} → ${proposed}`,
    warning || `${t("Evidence through","佐證截止日")} ${b.cutoff} · ${t("For review only","僅供審查")}`,
    `${t(...b.headline)} · ${reply}`,
    `${owner} → ${actions[0]}`,
    `${supplier} → ${actions[1]}`,
    limit,
    `${t("Planned change","預計變更日")} ${b.date} · ${equipment} · ${pack} · ${feed} · ${processor}`,
    `${t("Reviewer entry","審查紀錄")} ${record.recorded} · ${t("No original reply attached here. No authority to act or publish.","此處未附回覆原件，不授予執行或發布權限。")}`,
    `${t("Assessment ID (first 12 characters)","評估識別碼（前 12 碼）")} · ${b.assessment.slice(0,12)}`
  ];
  if(shareExamples && document.documentElement.dataset.site){
    const url=new URL(location.pathname,location.origin);
    url.searchParams.set("example",example);
    if(zh)url.searchParams.set("lang","zh-Hant");
    url.hash="executive";
    lines.push(url.href);
  }
  return {html,text:lines.join("\n")};
}

function blankChecklist(){
  return [
    t("Order handoff · For review only","訂單交接單 · 僅供審查"),
    t("Order ___  Buyer ___  Site ___","訂單 ___  買方 ___  廠區 ___"),
    t("Line ___  Lot ___","產線 ___  批號 ___"),
    t("Current ___  Proposed ___","現行版次 ___  擬用版次 ___"),
    t("Planned change date ___","預計變更日 ___"),
    t("Evidence through ___","佐證截止日 ___"),
    t("Check the approved order file first. Request only missing records.","先查核公司核准的訂單檔案，只索取缺少的資料。"),
    t("Latest reply ___  Date ___","最新回覆 ___  日期 ___"),
    t("Scope ___  Original file ___","適用範圍 ___  原件位置 ___"),
    t("Missing evidence ___","缺少的佐證 ___"),
    t("Owner ___  Next step ___","負責人 ___  下一步 ___"),
    t("When to recheck ___","重審時機 ___"),
    t("Fallback and limits ___","備案及限制 ___"),
    t("Authorized reviewer ___","權責審查人員 ___"),
    t("No authority to act or publish.","本表不授予執行或發布權限。")
  ].join("\n");
}

function copyBlock(id,label,text){
  const sample=id==="handoff";
  return `<div class="copy-block">
    <div class="row">
      <button id="copy-${id}" aria-controls="${id}-text">${label}</button>
      ${sample?`<button class="text-link" id="open-checklist" aria-controls="order-checklist">${t("Blank checklist","空白交接單")} ↓</button>`:""}
    </div>
    <div class="copy-status" role="status"></div>
    <pre id="${id}-text" tabindex="0" aria-label="${t("Plain text","純文字")} · ${label}" ${sample?"hidden":""}>${esc(text)}</pre>
  </div>`;
}

async function copyForReview(button){
  const block=button.closest(".copy-block");
  const text=block.querySelector("pre"), status=block.querySelector(".copy-status");
  try{
    await navigator.clipboard.writeText(text.textContent);
    status.textContent=t("Copied. Nothing was sent.","已複製，未傳送。");
  }catch{
    // A permission prompt can outlive a change of reply or language.
    if(!button.isConnected)return;
    status.textContent=t("Use Copy on the selected text below.","請使用裝置的「複製」功能複製下方選取的文字。");
    text.hidden=false;
    text.focus({preventScroll:true});
    const range=document.createRange();
    range.selectNodeContents(text);
    const selection=window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    status.scrollIntoView({block:"start"});
  }
}

function consentTrace({consent,record,scope,reply,coverage}) {
  const {brief:b,packet,history}=review;
  const c=packet.case;
  const source=data.research.sources[consent.sources[0]];
  const owner=pair(check("consent").owner);
  // Refusal and written consent are alternative continuations of the same
  // history. Never show a later or sibling record as part of this assessment.
  const events=history.map((h,i)=>{
    const [key,{brief:prior}]=Object.entries(data.examples).find(([,e])=>e.brief.assessment===h.digest);
    const material=packet.steps[i].input.proposal.adhesive;
    const action={open:t("Seek evidence","補件"),no:t("Hold","暫緩"),yes:t("Human review","送交人工審查")}[prior.answer];
    const event={
      base:t(`Buyer approved ${material}.`,`買方核准 ${material}。`),
      glue:t(`Supplier proposed ${material}.`,`供應商提議改用 ${material}。`),
      tested:t(`${material} passed tests. No reply on file.`,`${material} 通過測試，尚無買方回覆紀錄。`)
    }[key] || reply;
    return `<li ${h.digest===b.assessment?'aria-current="step"':""}>
      <time>${h.cutoff}</time><span>${esc(event)}</span>
      <b>${action} · ${prior.support.supported}/${prior.support.total}</b>
      <code>${h.digest.slice(0,12)}</code></li>`;
  }).join("");
  return `<section id="consent-trace" aria-labelledby="consent-title">
    <div class="row between">
      <h3 id="consent-title">${t("Fictional order","模擬訂單")} · ${esc(c.order)} · ${esc(c.site)}</h3>
      <span class="meta">${t("Planned change","預計變更日")} <time>${esc(b.date)}</time></span>
    </div>
    <ol aria-label="${t("Evidence cutoff, change, result, checks supported and assessment ID","佐證截止日、變更、結果、有佐證項目與評估識別碼")}">${events}</ol>
    <div class="consent-notes">
      <div><h4>${t("Why consent applies","為何須取得同意")}</h4>
        <p>${t("Fictional contract 6 follows Apple’s rule. The buyer must consent in writing before a qualified adhesive changes.",
          "模擬合約第 6 號比照 Apple 規格。更換已認可的黏著劑前，須取得買方書面同意。")}</p>
        <a href="#source-${source.id}" data-source="${source.id}">${esc(source.title)} §6.1, ${t("p. 18","第 18 頁")}</a>
      </div>
      <div><h4>${t("Last reviewed record","最近審閱的紀錄")}</h4>
        <p><b>${esc(scope.adhesive)} · ${esc(coverage)}</b><br>
          ${esc(scope.equipment)} · ${esc(scope.pack)} · ${esc(scope.feed)} · ${esc(scope.processor)}</p>
        <p class="meta">${esc(record.ref)}</p>
      </div>
      <div><h4>${t("Corrections","更正負責人")} · ${owner}</h4>
        <p>${t("Check the buyer’s reply against this revision. Keep the original, add a dated correction and rerun.",
          "核對買方回覆與變更版次。保留原紀錄，另加註明日期的更正，再重新審查。")}</p>
        <p>${pair(b.consequence)}</p>
      </div>
    </div>
    <p class="meta">${t("Reviewer entries only. No original reply, receipt time, reviewer identity or lot certificate (CoA) is supplied. No authority to act or publish.",
      "僅有審查紀錄，未附回覆原件、收件時間、審查人身分或可核對批號的檢驗證明（CoA）。不授予執行或發布權限。")}</p>
    <p class="meta">${t("Outside this review","未納入本次審查")} · ${goals(b.outside)}</p>
    <div class="row between">
      <span class="meta">${t("Each row shows the evidence cutoff and a shortened assessment ID. Check it against the saved input.","每列顯示佐證截止日和評估識別碼的前 12 碼，可與儲存的輸入檔核對。")}</span>
      ${b.previous===data.examples.tested.brief.assessment?btn("prior-consent",t("Reopen","重看")+" "+data.examples.tested.brief.cutoff,"text-link"):""}
    </div>
    ${document.documentElement.dataset.site && $("#opening")?`<div class="row shift-links">
      <a href="match/?case=lot${t("","&amp;lang=zh-Hant")}">${t("Try a separate lot certificate example","另看批次檢驗證明範例")} →</a>
      <a href="trial/${t("","?lang=zh-Hant")}">${t("Rehearse a buyer refusal with your team","和團隊演練買方拒絕換料後的交接")} →</a>
    </div>`:""}
  </section>`;
}

// The landing page retains its archived executive view. Enrich the same audit
// disclosure after either reader renders, including language and history changes.
function renderOrder(render) {
  const expanded=$("#consent-trace") && $("#audit").open;
  render();
  // A direct link to #executive bypasses the site's main navigation.
  const header=$("#executive .brief-header"), setup=$("#start-local");
  if(document.documentElement.dataset.site){
    header.insertAdjacentHTML("beforeend",`<a id="other-decisions" href="reviews/${t("","zh-Hant.html")}">${t("Other decisions","其他決策案例")} →</a>`);
  }
  const buyer=buyerRecord();
  if(!buyer)return;
  const call=$("#executive .call"), inspect=$("#inspect-primary");
  call.removeAttribute("aria-atomic");
  call.querySelector(".eyebrow").textContent=t("Sample shift note · Review only","交接範例 · 僅供審查");
  call.querySelector(".reason").textContent=buyer.reply;
  const note=call.querySelector(".assignment");
  note.id="shift-note";
  const handoff=shiftNote(buyer);
  note.innerHTML=handoff.html;
  note.insertAdjacentHTML("beforebegin",copyBlock("handoff",t("Copy handoff","複製交接範例"),handoff.text));
  $("#model-io").insertAdjacentHTML("beforebegin",`<details id="order-checklist">
    <summary>${t("Blank checklist for your order · No installation","自己的訂單可用空白交接單 · 免安裝")}</summary>
    <p>${t("Copy this into your approved system and fill it in privately. No upload is needed. The checklist does not evaluate your order.",
      "請將空白交接單複製到公司核准的系統內填寫。無須上傳，交接單也不會自動評估訂單。")}</p>
    ${copyBlock("checklist",t("Copy blank checklist","複製空白交接單"),blankChecklist())}
  </details>`);
  if(setup){
    setup.textContent=t("Computer setup for new reviews","在電腦上設定新訂單審查環境")+" →";
    $("#order-checklist").after(setup);
  }
  const reason=$("#executive .pivot");
  reason.textContent=t(...review.brief.reason);
  reason.nextElementSibling.textContent=t(...review.brief.nextStep);
  reason.parentElement.insertAdjacentHTML("beforeend",`<p class="meta shift-source">${t(
    "This example contains reviewer entries only. No original buyer reply is attached here.",
    "本範例僅有審查紀錄，未附買方回覆原件。")}</p>`);
  inspect.textContent=t("Inspect the evidence and dates","查閱佐證與日期")+" ↓";
  inspect.setAttribute("aria-controls","audit");
  call.append(inspect);
  const summary=$("#audit summary");
  summary.textContent=t("Consent history","買方同意歷程")+" · "+review.brief.support.total+t(" checks"," 項檢查");
  summary.insertAdjacentHTML("afterend",consentTrace(buyer));
  if(expanded)$("#audit").open=true;
}

function packetView() {
  const {packet, brief:b} = review;
  const buyer = buyerRecord();
  const field = (key, value) => `<div><dt>${key}</dt><dd>${esc(value)}</dd></div>`;
  const layer = (id, label, value) => `<details>
    <summary>${label}</summary>
    <pre tabindex="0" aria-label="${label}" id="${id}">${esc(JSON.stringify(value,null,2))}</pre>
    </details>`;
  const fields = [
    field(t("Order","訂單"), packet.case.order),
    field(t("Site","場址"), packet.case.site),
    field(t("Cutoff","截止日"), input().cutoff),
  ];
  if (buyer) {
    const change = b.proposalDelta.adhesive;
    const {record,scope}=buyer;
    fields.push(field(t("Adhesive","黏著劑"), change.before+" → "+change.proposed));
    fields.push(field(t("Buyer record","買方紀錄"), scope.adhesive+" · "+(record.state==="yes"?t("Approved","已同意"):t("Refused","已拒絕"))));
  } else {
    fields.push(field(t("Entity","主體"),packet.case.entity),field(t("Buyer","買方"),packet.case.buyer));
  }
  return `<section id="model-io" aria-label="${t("Order input and structured result","訂單輸入與結構化結果")}">
    <div class="io-grid">
      <div class="io-input">
        <div class="io-label">${t("Input","輸入")} <code>${esc(packet.version)}</code></div>
        <h3>${t("Order and evidence","訂單與佐證")}</h3>
        <dl>${fields.join("")}</dl>
        ${layer("io-input", t("View input JSON","查看輸入 JSON"), packet)}
        ${btn("io-save-input",t("Download input","下載輸入檔"))}
      </div>
      <div class="io-output">
        <div class="io-label">${t("Output","輸出")} <code>${esc(b.version)}</code></div>
        <h3>${t("Brief for agents","代理用決策摘要")}</h3>
        <dl aria-live="polite" aria-atomic="true">
          ${field("answer", b.answer)}
          ${field("handoff", b.handoff)}
          ${field("primary", b.primary ?? "null")}
          ${field("owner", t(...b.owner))}
          ${field("permissions.execute", String(b.permissions.execute))}
        </dl>
        ${layer("io-json", t("View output JSON","查看輸出 JSON"), b)}
        ${btn("io-save-brief",t("Download brief","下載摘要"),"primary")}
      </div>
    </div>
    <p class="meta">${t("Replay the input to reproduce this brief. Use handoff to route work. A human still authorizes any action.",
      "以輸入檔重現這份摘要。依 handoff 分派工作，實際行動仍須人工核准。")}
      ${local ? t(" Keep both files private. Downloads are unencrypted."," 兩份檔案均未加密，請妥善保管。") : ""}</p>
  </section>`;
}

function executive(){
  const b=review.brief, node=$("#executive"), c=b.subject, tally=b.support;
  const lead=b.evidence.find(q=>q.id===b.primary);
  const isGlue=b.proposalDelta.adhesive;
  const onlyGlue=isGlue&&Object.keys(b.proposalDelta).length===1;
  const identify=example ? t("Fictional order","虛構訂單") : t("Local order","本機訂單");
  const pick=(id,en,tw)=>`<button type="button" data-trial="${id}" aria-pressed="${example===id}">${t(en,tw)}</button>`;
  const summaryLabel=k=>({yes:t("Yes","可送審"), no:t("No","不通過"), open:t("Open","待確認")})[k];
  const cite = id => {
    const s = data.research.sources[id];
    return s ? [s.title,s.date,s.locator].filter(Boolean).map(esc).join(" · ") : esc(id);
  };
  const supported=b.evidence.filter(e=>e.state==="yes");
  const pending=b.evidence.filter(e=>e.state!=="yes");
  const pill=e=>`<span class="${e.state==="yes"?"covered":e.state==="no"?"failed":"open"}"></span>`;
  const trace=e=>`<tr><th scope="row">${pair(e.name)}</th><td>${e.basis==="calculation"?t("Calculation","計算"):pair(check(e.id).owner)}</td>
    <td>${fit(e)}</td><td>${e.sources.map(id=>`<a data-source="${id}" href="#source-${id}">${esc(id)}</a>`).join(" · ")}</td></tr>`;
  const changed=b.changes, hidden=b.historicalOnly;
  const mode=local?t("Local workspace","本機工作區"):t("Prepared examples","預先計算範例");
  const commit=document.documentElement.dataset.commit;
  const setup=commit?`<a id="start-local" href="https://github.com/andydrewie/world-standards-engine/blob/${esc(commit)}/docs/EXECUTIVE.md#${t("review-your-own-order","使用方式")}">${t("Review your own order locally","在本機審查自己的訂單")} →</a>`:"";
  const metadata=`${identify} · ${esc(c.order)} · ${esc(c.site)}`;
  node.dataset.answer=b.answer;
  node.dataset.assessment=b.assessment;
  node.innerHTML=`<div class="brief-header"><div class="eyebrow">${esc(mode)} &nbsp;/&nbsp; ${metadata}</div>
    <div class="meta">${t("Evidence through","佐證截止日")} <time>${b.cutoff}</time></div>${setup}</div>
    <h1 id="question">${pair(b.question)}</h1>
    <p class="brief-detail">${esc(c.item)} &nbsp;·&nbsp; ${esc(c.market)} ${onlyGlue?`&nbsp;·&nbsp; ${t("Adhesive","黏著劑")} ${esc(isGlue.before)} → ${esc(isGlue.proposed)}`:""}</p>
    ${Object.keys(b.proposalDelta).some(k=>k!=="adhesive")?`<div class="strip">${changeList(current()).join("")}</div>`:""}
    ${example&&["tested","refused","written"].includes(example)?`<div class="switchbar">
      <span>${t("Buyer response","買方回覆")}</span><div role="group" aria-label="${t("Compare consent evidence","比較同意佐證")}">
      ${pick("tested","Old approval","僅舊核准")}${pick("refused","Refused","拒絕變更")}${pick("written","Written consent","書面同意")}</div>
      <span class="meta">${t("Same proposal. Change the evidence.","相同提案，切換佐證。")}</span></div>`:""}
    <div class="brief-grid">
      <section class="call" aria-live="polite" aria-atomic="true">
      <span class="eyebrow">${t("Executive brief","決策摘要")} &nbsp; / &nbsp; ${t("For review only","僅供審查")}</span>
      <h2 id="answer">${pair(b.headline)}</h2>
      <p class="reason">${pair(b.reason)}</p>
      ${hidden?`<p>${t("At that cutoff","依當時紀錄")} · ${summaryLabel(b.answer)}</p>`:""}
      ${b.requiredAnswer!==b.answer?`<p class="scope-note">${t("Required checks alone","僅必要項目")} · ${summaryLabel(b.requiredAnswer)} (${b.requiredSupport.supported}/${b.requiredSupport.total}).
      ${t("The expanded review includes extra conditions.","擴大審查另含自選項目。")}</p>`:""}
      <div class="assignment"><b>${pair(b.owner)} <span>→</span></b> ${pair(b.nextStep)}
      ${b.taskCount>1?`<p class="work-count">${t("Open tasks","待辦工作")} · ${b.taskCount}　${t("See the work list for all owners.","完整分工請見工作清單。")}</p>`:""}</div>
      </section>
      <section class="basis"><div class="row between"><span class="eyebrow">${t("Evidence coverage","佐證涵蓋情形")}</span>
      <span class="meta">${label(input().mode)}</span></div>
      <p class="count"><strong>${tally.supported}<span> / ${tally.total}</span></strong> ${t("checks supported","項有佐證")}</p>
      <div class="segments" aria-hidden="true">${[...supported,...pending].map(pill).join("")}</div>
      <div class="meta counts">${tally.reviewed} ${t("reviewed","項審閱")} · ${tally.calculated} ${t("calculated","項計算")} · ${pending.length} ${t("unmet or open","項未滿足或待確認")}</div>
      <p class="pivot">${lead?`${pair(lead.name)} <strong>· ${fit(lead)}</strong>`:t("All selected checks have support.","本次所選項目均有佐證。")}</p>
      <p class="meta">${t("One unmet requirement can stop the proposal.","一項必要條件未滿足，即可能阻止提案。")}</p>
      <button id="inspect-primary" class="text-link">${t("Inspect the evidence","查閱佐證")} ↓</button></section>
    </div>
    ${packetView()}
    <div class="conclusions"><div><span>${t("Business impact","業務影響")}</span><p>${pair(b.consequence)}</p></div>
      <div><span>${t("Alternative","替代方案")}</span><p>${pair(b.fallback)}</p></div>
      <div><span>${t("When to reconsider","重審時機")}</span><p>${pair(b.watch)}</p></div></div>
    <p class="meta boundary">${t("Proposed action","預定行動")} ${b.date} · ${t("Human authorization required","仍須人工核准")} ·
      ${t("Outside this review","未納入")} · ${b.outside.length?goals(b.outside):t("No additional modeled questions","無其他已建模問題")}</p>
    <nav class="row brief-tools" aria-label="${t("Read this decision","檢視這項決策")}">
      ${btn("to-tasks",t("Work list","工作清單")+" · "+b.tasks.length,"primary")}
      ${btn("to-audit",t("Audit trail","審計軌跡"))}
      ${btn("to-agent",t("For agents","代理程式"))}
      ${btn("print-summary",t("Print brief","列印摘要"),"quiet")}
      <a class="button quiet" href="#intro">${t("Follow a phone","手機供應鏈")} ↓</a>
    </nav>
    <div class="paper-only"><h3>World Standards Engine</h3><p>${esc(c.entity)} → ${esc(c.buyer)}</p>
      <p>${t("Evidence references","佐證出處")} · ${lead?lead.sources.map(cite).join("<br>"):t("See full review","詳見完整審查")}</p>
      <p class="code">${b.policy} · ${b.assessment}</p></div>
    <details id="audit"><summary>${t("Evidence behind this answer","判讀依據")} · ${tally.total}</summary>
      <p>${t("Each active check counts once, even if several commitments depend on it. Select a source to inspect its scope. Open the full record for private references.",
      "同一檢查即使涉及多項承諾，也只計算一次。點選來源檢視適用範圍。私人出處請查閱完整紀錄。")}</p>
      <table><thead><tr><th>${t("Check","項目")}</th><th>${t("Owner","負責人")}</th><th>${t("Finding","判讀")}</th><th>${t("Sources","來源")}</th></tr></thead>
      <tbody>${[...pending,...supported].map(trace).join("")}</tbody></table>
      <div class="meta">Lean · ${esc(current().execution.ruleSemantics)} · ${t("Scoped evidence and conditions only. People interpret sources and approve the action.","僅檢查指定範圍內的佐證與條件。人員負責來源解釋與核准。")}</div>
      <p class="code">${b.policy} · ${b.assessment}</p>
    </details>
    <details id="agent"><summary>${t("Use this decision in another tool","在其他工具使用本次審查")}</summary>
      <p>${t("Export one JSON brief with owners, sources, alternatives and task changes. It omits evidence passages. The order details and prices can still be confidential.",
      "JSON 摘要包含負責角色、來源、替代方案與工作變更。省略佐證段落後，訂單與價格仍可能是機密。")}</p>
      <div class="diffs">${[[t("New","新增"),"opened"],[t("Still open","仍待辦"),"retained"],[t("Evidence changed","佐證變動"),"revised"],[t("Resolved","已解決"),"closed"],[t("Left review","退出審查"),"removed"]].map(([name,key])=>`<p><b>${name} · ${changed[key].length}</b> ${names(changed[key])}</p>`).join("")}</div>
      <p class="meta">${t("Use the full result for replay. A task leaving scope does not prove it was completed.","重算請使用完整結果。退出範圍並不代表完成。")}</p>
      <div class="row">${btn("export-brief",t("Export agent brief · JSON","匯出代理摘要 · JSON"),"primary")}${btn("export-audit",t("Full result · JSON","完整結果 · JSON"))}</div>
      <code>python -m wse.brief supply supply-impact.json</code><p class="meta">${b.version} · ${t("Read only · Unencrypted","唯讀 · 未加密")}</p>
    </details>`;
}
function goTo(id) {
  const node=$("#"+id);
  if(node.tagName==="DETAILS"){node.open=true;node.querySelector("summary").focus({preventScroll:true});}
  else node.focus({preventScroll:true});
  node.scrollIntoView({block:"start"});
}

function decision(){
  executive();exercise(); library(); $("#linked-order").innerHTML=stageImpact(stage);
  const r=current(),c=review.packet.case,d=r.delta;
  view.dataset.status=r.status;
  const kept=data.policy.promises.filter(p=>r.promises[p.id].evaluation==="satisfied");
  const inactive=data.policy.promises.filter(p=>!r.promises[p.id].triggeredBy.length);
  view.innerHTML=`<section class="banner"><div class="eyebrow">${c.example?t("Fictional order","虛構訂單"):t("Private review","私人審查")} · ${esc(c.order)} · ${t("Evidence through","佐證截至")} ${esc(r.cutoff)}</div>
    <h2>${label(r.status)}</h2>
    <p>${esc(c.entity)} → ${esc(c.buyer)} · ${esc(c.item)} · ${esc(c.market)}</p>
    ${r.excluded.length?`<p class="status">${t("Earlier cutoff. Later records excluded","較早截止日。未採計的較晚紀錄")} · ${r.excluded.length}</p>`:""}
    ${r.status!==r.requiredStatus?`<p><b>${t("Order and change checks alone","僅訂單及變更項目")} · ${label(r.requiredStatus)}</b></p>`:""}
    ${changesPanel(r)}
    ${d.reopened.length?`<p><b>${t("Reopened","重新審查")}</b>　${goals(d.reopened)}</p>`:""}
    ${kept.length?`<p><b>${t("Supported in this scope","此範圍內有佐證")}</b>　${goals(kept.map(p=>p.id))}</p>`:""}
    <p class="muted">${t("WSE checks reviewed inputs. An accountable person must verify the terms, evidence and authority before acting.",
    "WSE 僅核對已審查的輸入。行動前仍須由權責人員確認條款、佐證及權限。")}</p>
    <div class="row">
    ${local?btn("revise",t("Revise proposal","修改提案"),"primary")+btn("evidence",t("Record evidence","登錄佐證")):""}
    ${btn("export-result",t("Export result","匯出結果"),local?"":"primary")}
    ${btn("save-order",t("Save review","儲存審查"))}${btn("print",t("Print details","列印明細"),"quiet")}</div>
    <p class="key">${dirty?t("Unsaved changes · ","尚未儲存 · "):""}${local?t("In this tab only · Exports are unencrypted","僅存於此分頁 · 匯出檔未加密"):t("Prepared results · Open the saved review in the local workspace to revise it.","預先計算結果 · 在本機工作區開啟已儲存的審查即可修改。")}</p>
    </section>
    ${r.freight && JSON.stringify(input().freight.current)!==JSON.stringify(input().freight.proposal) ?
      freightPanel(r.freight,input().freight) : ""}
    <div class="columns"><div>
      <h3>${t("What the order requires","訂單要求")}</h3>
      <p class="meta">${t("Include every declared commitment and relevant change. Additional questions can widen the review.","納入訂單承諾及相關變更，自選項目可擴大審查。")}</p>
      ${local?`<div class="row examples"><button id="auto-checks" aria-pressed="${input().mode==="auto"}">${t("Automatic","自動")}</button>
        <button id="all-checks" aria-pressed="${input().mode==="all"}">${t("All checks","全部檢查")}</button>
        <button id="custom-checks" aria-pressed="${input().mode==="custom"}">${t("Customize","自選")}</button></div>`:""}
      ${data.policy.promises.map(promiseCard).join("")}
      ${inactive.length?`<p class="meta next">${t("Outside this review","本次範圍外")}　${goals(inactive.map(p=>p.id))}</p>`:""}
    </div>
    <div id="work-list" tabindex="-1"><div class="row between"><h3>${t("Who needs to act?","誰須採取行動？")}</h3>
      ${btn("export-actions",t("Export task list","匯出工作清單"),"quiet")}</div>
      <p class="meta key">${t("Only active requests. Save the full review separately for replay.","僅列本次待辦，重算請另存完整審查。")}</p>
      ${r.requests.length ? r.requests.map(requestCard).join(""):`<p>${t("Send the brief to the order owner. Check remaining obligations and approvals before making any commitment.","將摘要交給訂單負責人。承諾前確認其餘義務及核准。")}</p>`}
      <details><summary>${t("Review history","審查歷程")} (${review.history.length})</summary>
      ${review.history.map((h,i)=>`<div class="fact"><strong>${i+1} · ${h.cutoff} · ${label(h.status)}</strong>
        <p>${t("Open requests","待處理要求")}　${h.requests.length}</p>
        ${h.delta.changedChecks.length?`<p>${t("Changed evidence bindings, including outside scope","佐證關聯變更，含範圍外項目")}　${names(h.delta.changedChecks)}</p>`:""}
        ${h.delta.preserved.length?`<p>${t("Still supported","仍有佐證")}　${names(h.delta.preserved)}</p>`:""}
        <p class="code">${h.digest}</p></div>`).join("")}</details>
      <p class="meta">${t("Action","行動")} · ${c.date} · ${esc(c.site)}<br>${esc(c.terms)}</p>
      <p class="paper-only">${t("For review only. No permission to execute or publish.","僅供審查。不授予執行或發布權限。")}</p><p class="code">${review.packet.version} · ${r.digest.slice(0,16)}</p>
    </div></div>`;
}
function redraw(){
  shell();diagram();inspect(stage);metrics();decision();
}
const fail = () => t("Check the saved file and version. Your open review is unchanged.","請核對儲存檔及版本。目前的審查未變更。");
async function submit(request,fromFile=false){
  if(busy || !local) return;
  busy=true;
  showError();
  $("#progress").textContent=t("Checking evidence…","核對佐證中…");
  try{
    const response=await fetch("api/chain",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(request)});
    const result=await response.json();
    if(!response.ok) throw Error(result.error?t(...result.error):fail());
    if(!result?.history?.length || !result.packet) throw Error(fail());
    review=result; example=null; dirty=!fromFile;
    if(modal.open) modal.close();
    decision(); goTo("executive");
  } finally {
    busy=false; $("#progress").textContent="";
  }
}
function openForm(action){
  if(action==="new"&&!leave())return;
  modal.showModal();
  window.chainForm({host:modal,policy:data.policy,zh,report:review,action,onCancel:()=>modal.close(),onSubmit:submit});
  modal.scrollTop=0;
}
async function loadFile(file){
  if(!file||!leave())return;
  if(file.size>12*1024*1024) throw Error(fail());
  const encoded=await new Promise((ok,err)=>{
    const reader=new FileReader();
    reader.onload=()=>ok(reader.result.split(",")[1]);reader.onerror=()=>err(Error(fail()));
    reader.readAsDataURL(file);
  });
  await submit({file:encoded},true);
}
document.addEventListener("change",e=>{
  if(e.target.id==="open-order"){
    const file=e.target.files[0];e.target.value="";
    loadFile(file).catch(err=>showError(err.message||fail()));
  }
});
// Only published examples can be restored from a URL. Keep private reviews out
// of browser history, including when someone changes the interface language.
const shareExamples = !local && ["https:", "http:"].includes(location.protocol);
function updateAddress(replace) {
  if(!shareExamples || !Object.hasOwn(examples,example))return;
  const url=new URL(location.href);
  const params=new URLSearchParams({example});
  if(zh)params.set("lang","zh-Hant");
  if(url.searchParams.get("stage")===stage)params.set("stage",stage);
  url.search=params;
  if(!replace)url.hash="executive";
  if(url.href===location.href)return;
  if(replace)history.replaceState(null,"",url);
  else history.pushState(null,"",url);
}
function restoreExample(params) {
  const key=Object.hasOwn(examples,params.get("example"))?params.get("example"):"tested";
  const chinese=params.get("lang")==="zh-Hant";
  if(review && key===example && chinese===zh)return;
  zh=chinese;
  selectExample(key);
  if(stages().some(s=>s.id===params.get("stage")))stage=params.get("stage");
  renderOrder(redraw);
}
if(shareExamples)window.addEventListener("popstate",()=>restoreExample(new URLSearchParams(location.search)));
document.addEventListener("click",async e=>{
  if(busy || !data || modal.open)return;
  const el=e.target.closest("#diagram [data-stage],button,a");
  if(!el)return;
  if(el.dataset.source){
    e.preventDefault();$("#library details").open=true;
    $("#source-"+el.dataset.source).focus();return;
  }
  if(el.dataset.stage){inspect(el.dataset.stage,true);return;}
  if(el.dataset.trial || el.dataset.example || el.id==="prior-consent"){
    const id=el.dataset.trial || el.dataset.example || "tested";
    if(!Object.hasOwn(examples,id) || !leave())return;
    const unchanged=id===example;
    showError();selectExample(id);inspect(stage);renderOrder(decision);
    updateAddress(unchanged);
    if(el.dataset.trial)document.querySelector('[data-trial="'+id+'"]').focus({preventScroll:true});
    else goTo("executive");
    return;
  }
  try{
    switch(el.id){
      case "copy-handoff": case "copy-checklist": await copyForReview(el);break;
      case "open-checklist": goTo("order-checklist");break;
      case "lang": zh=!zh;renderOrder(redraw);updateAddress(true);$("#lang").focus({preventScroll:true});break;
      case "work-toggle": case "to-order": view.focus({preventScroll:true});$("#exercise").scrollIntoView();break;
      case "to-tasks": goTo("work-list");break;
      case "to-agent": goTo("agent");break;
      case "to-audit": case "inspect-primary": goTo("audit");break;
      case "print-summary":
        document.body.classList.add("summary-only");
        try{window.print();}finally{document.body.classList.remove("summary-only");}
        break;
      case "io-save-input": download("supply-order",review.packet);break;
      case "io-save-brief":
      case "export-brief": download("decision-brief",review.brief);break;
      case "export-audit": download("supply-impact",review);break;
      case "return-map": $("#stage-"+stage).focus();$("#diagram").scrollIntoView();break;
      case "research": download("phone-map",data.research);break;
      case "export-actions": download("supply-actions",review.actions);break;
      case "export-result": download("supply-impact",review);break;
      case "save-order": download("supply-order",review.packet);dirty=false;renderOrder(decision);$("#save-order").focus({preventScroll:true});break;
      case "print": window.print();break;
      case "new-order": openForm("new");break;
      case "revise": case "custom-checks": openForm("revise");break;
      case "evidence": openForm("evidence");break;
      case "choose": $("#open-order").click();break;
      case "auto-checks": case "all-checks":
        await submit({packet:review.packet,step:{...input(),mode:el.id==="all-checks"?"all":"auto",extra:[],add:[]}});break;
    }
  } catch(err){showError(err.message||fail());}
});
document.addEventListener("keydown",e=>{
  if(e.target.matches("#diagram [data-stage]")&&["Enter"," "].includes(e.key)){
    e.preventDefault();inspect(e.target.dataset.stage,true);
  }
});
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue="";}});
small.addEventListener("change",diagram);
(async()=>{
  try{
    data=local ? await (await fetch("chain-research.json")).json() : JSON.parse($("#data").textContent);
    restoreExample(query);
  } catch(err){
    showError(t("Unable to load the map. Rebuild the verified supply reader or reopen the original file.",
      "無法載入供應鏈圖。請重建已驗證的讀取器或重新開啟原始檔案。"));
    console.error(err);
  } finally {$("#progress").textContent="";}
})();
})();
