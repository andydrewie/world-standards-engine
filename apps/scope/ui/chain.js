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
let data, review, stage = "build", example = "glue", dirty = false, busy = false;
const stages = () => data.research.atlas.stages;
const current = () => review.history.at(-1);
const input = () => review.packet.steps.at(-1).input;
const check = k => data.policy.checks.find(c=>c.id===k);
const goal = k => data.policy.promises.find(p=>p.id===k);
const names = keys => keys.map(k=>pair(check(k).name)).join(t(", ","、"));
const goals = keys => keys.map(k=>pair(goal(k).name)).join(t(", ","、"));
const refs = keys => `<div class="refs">${keys.map(k=>`<a href="#source-${k}" data-source="${k}">${k} ↗</a>`).join("")}</div>`;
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
  const {packet,ledger,limits,actions}=data.examples[key];
  review={packet,ledger,limits,actions,history:packet.steps.map(s=>data.snapshots[s.digest]),
          sources:data.research.sources,model:data.policy};
  example=key; stage=examples[key][2]; dirty=false;
}
function shell() {
  document.documentElement.lang=t("en","zh-Hant");
  document.title=t("Follow a phone","一支手機的旅程")+" · World Standards Engine";
  $("#skip").textContent=t("Skip to decision","跳到決策結果");
  $("#nav").innerHTML=`<span class="brand"><span class="mark" aria-hidden="true"><i></i><i></i><i></i></span>World Standards Engine</span>
    <div class="row">${local ? `<a class="quiet button" href="decision.html?lang=${t("en","zh-Hant")}">${t("Other decisions","其他決策")}</a>` : ""}
    ${btn("lang",t("繁體中文","English"))}
    ${btn("work-toggle",t("Test a change ↓","測試變更 ↓"),"primary")}</div>`;
  $("#intro").innerHTML=`<div><div class="eyebrow">${t("Apple · Public research","Apple · 公開研究")} &nbsp; / &nbsp; ${data.research.atlas.observed}</div>
    <h1>${t("What changes when a supplier changes?","供應商一變，哪些承諾受影響？")}</h1></div>
    <div><p>${t("Choose a stage to see who buys what, where the evidence ends and what to ask for next.",
      "選取階段，查看誰向誰採購、佐證到哪裡為止，以及下一步該查什麼。")}</p>
    <div class="meta" id="mode-note">${local ? t("Local workspace · Start a new review or explore the examples.","本機工作區 · 可新增審查或探索案例。") :
    t("Prepared examples · Explore and export. New inputs run locally.","預先計算案例 · 可探索及匯出。新增資料須在本機執行。")}</div></div>`;
  $("#limits").innerHTML=`<p>${t("Each connection has its own scope. The arrows show possible handoffs across periods and markets. No continuous chain of custody for a phone, company participation or blanket compliance is established.",
    "各段連結有不同範圍。箭頭呈現跨時期及市場的可能移交，無法證明個別手機的完整保管鏈、企業參與或全面合規。")}</p>
    <p>${t("Lean evaluates scoped evidence and prerequisites. Python selects questions and computes freight. People confirm terms, sources and outcomes. This review never grants permission to act or publish.",
    "Lean 判讀特定範圍的佐證與前提，Python 選取問題並計算運輸。條款、來源及結果由人員確認。審查不授予執行或發布權限。")}</p>
    <p class="code">${data.policy.version} · ${data.research.atlas.version} · ${t("Local setup","本機啟動")} ./scripts/review --decision · /chain.html</p>`;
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
     <a href="${esc(s.url)}" target="_blank" rel="noreferrer">${esc(s.title)} ↗</a>
     <p class="meta">${esc(s.issuer)} · ${esc(s.locator)}</p>
     <p>${esc(s.finding)}</p>${nextToReview(s.id)}<p class="muted">${esc(s.limit)}</p><small class="code">SHA-256　${s.sha256}</small>
     </section>`).join("")}</details>`;
}

function exercise(){
  $("#exercise").innerHTML=`<div class="row between"><div><span class="eyebrow">${t("Decision review","決策審查")}</span>
    <h2>${t("Which promises still hold?","哪些承諾仍有佐證？")}</h2></div>
    ${local?`<div class="row">${btn("new-order",t("New review","新增審查"),"primary")}${btn("choose",t("Open JSON","開啟 JSON"))}
      <input hidden type="file" accept=".json,application/json" id="open-order"></div>`:""}</div>
    <p>${t("A fictional supplier has a qualified US order. Compare its original records with separate changes. A new adhesive can leave the fiber calculation intact and still require written consent.",
      "一家虛構供應商取得美國訂單的生產認可。比較原始佐證與不同變更情境。新黏著劑可能不影響纖維計算，但仍須書面同意。")}</p>
    <div class="examples">${Object.entries(examples).map(([k,name])=>`<button data-example="${k}" aria-pressed="${example===k}">${pair(name)}</button>`).join("")}</div>
    <p class="meta" ${["glue","tested","refused","written"].includes(example)?"":"hidden"}>${t("“Submit tests” also adds the notice, material review and updated estimate. The last question is written consent.",
      "「補交測試」也納入通知、材料審查及更新後的估算。最後仍須查證書面同意。")}</p>`;
}
function changesPanel(r) {
  const fields={feed:["Input lot","投入批次"],processor:["Processor","加工廠"],equipment:["Equipment","設備"],
    pack:["Packaging","包裝"],adhesive:["Adhesive","黏著劑"],lane:["Route","路線"],days:["Days","天數"],
    factors:["Emission factors","排放係數"],service:["Service","服務"]};
  const items=Object.entries(r.changes).map(([key,change])=>{
    const display=val=>esc(Array.isArray(val) ? val[0] : val);
    return `<span>${pair(fields[key])}　${Array.isArray(change.before)&&change.before[0]===change.proposed[0]
      ? t("Details changed","細節已變更") : display(change.before)+" → "+display(change.proposed)}</span>`;
  });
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
    ${result.gaps.length?`<p>${pair(p.alternative)}</p>`:""}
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
  return `<div class="results"><div><small>${t("Days saved","節省天數")}</small><strong>${format(result.daysSaved)}</strong></div>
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
function decision(){
  exercise(); library(); $("#linked-order").innerHTML=stageImpact(stage);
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
    ${btn("save-order",t("Save review","儲存審查"))}${btn("print",t("Print brief","列印摘要"),"quiet")}</div>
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
    <div><div class="row between"><h3>${t("Who needs to act?","誰須採取行動？")}</h3>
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
    decision(); view.focus();
    view.scrollIntoView({block:"start"});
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
document.addEventListener("click",async e=>{
  if(busy || !data || modal.open)return;
  const el=e.target.closest("#diagram [data-stage],button,a");
  if(!el)return;
  if(el.dataset.source){
    e.preventDefault();$("#library details").open=true;
    $("#source-"+el.dataset.source).focus();return;
  }
  if(el.dataset.stage){inspect(el.dataset.stage,true);return;}
  if(el.dataset.example){
    if(!leave())return;
    showError();selectExample(el.dataset.example);inspect(stage);decision();
    view.focus({preventScroll:true});return;
  }
  try{
    switch(el.id){
      case "lang": zh=!zh;redraw();$("#lang").focus({preventScroll:true});break;
      case "to-order": case "work-toggle": view.focus({preventScroll:true});$("#exercise").scrollIntoView();break;
      case "return-map": $("#stage-"+stage).focus();$("#diagram").scrollIntoView();break;
      case "research": download("phone-map",data.research);break;
      case "export-actions": download("supply-actions",review.actions);break;
      case "export-result": download("supply-impact",review);break;
      case "save-order": download("supply-order",review.packet);dirty=false;decision();$("#save-order").focus({preventScroll:true});break;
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
    selectExample(Object.hasOwn(examples,query.get("example"))?query.get("example"):"glue");
    if(stages().some(s=>s.id===query.get("stage")))stage=query.get("stage");
    redraw();
  } catch(err){
    showError(t("Unable to load the map. Rebuild the verified supply reader or reopen the original file.",
      "無法載入供應鏈圖。請重建已驗證的讀取器或重新開啟原始檔案。"));
    console.error(err);
  } finally {$("#progress").textContent="";}
})();
})();
