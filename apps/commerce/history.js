const dayArgs=()=>({date:state.day,actor:state.desk,mode:state.mode,since:null});
const mapArgs=()=>({date:state.day,lane:null,party:null,status:null,since:null});
const evidenceLink=id=>btn("evidence",id,"itemlink",id);
const accessLabel={
 A:["Conventional review","一般專業審查"],B:["Public only","僅公開資料"],
 C:["Authorized files","獲准閱覽交易紀錄"],D:["Hypothetical network","假設授權網路"]
};
const accessOptions=()=>Object.entries(accessLabel).map(([k,v])=>[k,k+" · "+tr(...v)]);
const laneTitle=k=>({
 upstream:tr("Manufacturing","製造與供應"),downstream:tr("Sales & compute","銷售及算力"),
 environment:tr("Environment","環境"),finance:tr("Finance","財務"),controls:tr("Controls","監管與控制"),
 findings:tr("Additional public records","補充公開資料"),critique:tr("Counterevidence","反證")
})[k];
function dateBar(){
 const keyDates=["2024-12-12","2025-01-30","2025-04-09","2025-04-15","2025-05-28","2025-08-27","2026-01-13","2026-05-12","2026-12-17"];
 const clock=tr("Source date · end of day","來源日期｜截至當日結束");
 const dateField=isLocal?
    `<label>${clock}<input type="date" id="day" data-select="day" min="${catalog.first}" max="${catalog.last}" value="${e(state.day)}"></label>`:
    select("day",clock,catalog.calendar.map(k=>[k,k]));
 return `<div class="picker"><div class="inputs">${dateField}
   ${select("desk",tr("Decision-maker","審查角色"),byName(catalog.actors))}
   ${select("mode",tr("Information access","資訊範圍"),accessOptions())}</div>
   <div class="tools">${shortcuts("day",keyDates.map(k=>[k,k]))}</div>
   <p class="small">${tr("Dates follow the source calendar. A late US filing may reach Taipei the next day. Check exact times before relying on a deadline.","回放依來源當地日期，晚間在美國申報時，臺北可能已是翌日。處理期限前請核對時區與確切時刻。")}</p></div>`;
}
function reference(r){
 return `<div class="record"><div class="meta">${e(r.id||r.source)} · ${e(r.known||r.available)}</div>
 <strong>${sourceLink(r.url,r.issuer||tr("Transcript","逐字稿"))}</strong>
 <p class="small">${e(r.locator)}</p><div class="small stamp">SHA-256 · ${e(r.sha256)}</div></div>`;
}
function eventRecord(r,open=false){
 return `<div class="record" data-record="${e(r.id)}"><div class="meta">${e(r.known)} · ${e(r.id)}</div><p>${e(local(r.fact))}</p>
 ${expandable(tr("Decision question and sources","審查問題與來源"),paragraph(local(r.question))+r.references.map(reference).join(""),mark(r.references.length),open)}</div>`;
}
function edgeRecord(r,open=false){
 const group=r.overlap!==r.id?tr("Shared source group with ","共同來源組 ")+r.overlap:tr("Source group ","來源組 ")+r.overlap;
 return `<article class="record" data-record="${e(r.id)}">
 <div class="row"><span class="meta">${e(r.id)} · ${e(r.known)} · ${laneTitle(r.lane)}</span>${tag(r.status)}</div>
 <h3>${e(r.from)} <span aria-hidden="true">→</span> ${e(r.to)}</h3>
 <p>${e(local(r))}</p><p class="small"><b>${tr("Limit","限制")}</b> · ${e(lang==="zh"?r.limitZh:r.limit)}</p>
 ${expandable(tr("Source, scope and lineage","來源、範圍與關聯"),
    dl([[tr("Period","期間"),r.period],[tr("Record","紀錄"),r.source],[tr("Lineage","沿用資料"),r.root],
      [tr("Overlap","重疊"),group]])+reference({...r,id:r.source}),"",open)}</article>`;
}
function historicItem(x,id,open=true){
 const row=x.public.find(r=>r.id===id);
 const direct=x.evaluation.noticeView.find(r=>r.id===id);
 const related=x.context.find(r=>r.id===id);
 const transcripts=x.transcripts.filter(r=>r.record===id);
 const notice=direct?note(direct.known+" · "+tr("Reconstructed direct notice. ","回溯當事人收到的通知。")+local(direct.fact)): "";
 return notice+(row?eventRecord(row,open):related?edgeRecord(related,open):"")+
   transcripts.map(r=>`<div class="notice">${e(local(r))}${reference(r)}</div>`).join("");
}
function laterRecords(x){
 return (x.counterevidence||[]).map(c=>`<section class="paper leading flow" data-insight="${e(c.id)}">
   <div class="meta">${e(c.publicBy)} · ${tr("What a later disclosure adds","後來公開的紀錄")}</div><h3>${e(local(c.title))}</h3>
   <p>${e(local(c.reading))}</p><p><strong>${e(local(c.followUp))}</strong></p>
   <div class="chips">${c.sources.map(evidenceLink).join("")}</div>
   ${jsonBox(tr("Dates and calculations","日期與試算"), c.quantities)}</section>`).join("");
}
function existingRecords(x){
 const rows=x.context.filter(r=>(x.incumbentRecords||[]).includes(r.id));
 if(!rows.length)return "";
 const heading=tr("What could an existing team check?","現有審查團隊能查什麼？");
 const details=rows.map(r=>`<div class="record flow"><div class="meta">${e(r.known)} · ${evidenceLink(r.id)}</div>
 <p>${e(local(r))}</p><p class="small">${e(tr(r.limit,r.limitZh))}</p></div>`).join("");
 return `<div class="paper flow">${expandable(heading,paragraph(tr("Look for a record the institution can already lawfully use. A published capability establishes neither use nor access.",
 "優先確認機構依法可查的既有紀錄。公開功能介紹無法證明實際使用或查閱權。"))+details)}</div>`;
}
function profile(x){
 const v=x.evaluation;
 const known=v.noticeView.filter(r=>!r.publicRecord);
 const focuses=["exposure","chain","options"].map(k=>v.priorities[k]);
 const gapLabels=tr("Still needed from the parties","仍需向當事人取得");
 const blocks=focuses.map(item=>`<section class="record flow">
 <h3>${e(local(item.name))}</h3>${item.sameDay.length?item.sameDay.map(r=>
    `<div><div class="meta">${e(r.known)} · ${evidenceLink(r.record)}</div>
      <p>${e(local(r.task))}</p></div>`).join(""):paragraph(tr("No selected prompt by this date.","截至此日尚無選定提示。"))}
 ${item.history.some(id=>!item.sameDay.some(c=>c.record===id))?expandable(tr("Earlier references","先前參考資料"),' <div class="chips">'+item.history.filter(id=>!item.sameDay.some(c=>c.record===id)).reverse().map(evidenceLink).join("")+'</div>'):""}</section>`).join("");
 const source=state.evidence?historicItem(x,state.evidence):"";
 const highlights=known.length?known.map(r=>`<p><b>${r.known}</b> · ${e(local(r.fact))}</p>`).join(""): "";
 const analyst=v.windows.find(r=>r.start==="FD-011"&&r.end==="h20-notice");
 const last=v.windows.find(r=>r.start==="CT-037"&&r.end==="h20-notice");
 let title=tr("Public record and open questions","公開紀錄與待解問題");
 if(known.length)title=tr("Direct notice, ahead of publication","直接知悉指令，尚未公開");
 const available=known.length?highlights:paragraph(tr("No earlier nonpublic instruction is imputed to this desk at this cutoff.","截至所選日期，不假設此單位擁有尚未公開的指令。"));
 const aside=`<aside class="stack">
 <div class="paper flow"><div class="eyebrow">${e(local(x.role.name))}</div><h3>${e(local(x.role.question))}</h3>
 <p>${e(local(x.role.owner))}</p><p><strong>${e(local(x.role.action))}</strong></p><div class="small">${gapLabels}</div><p>${e(local(x.role.missing))}</p>
 ${btn("set",tr("Inspect the eight roles →","檢視八種角色 →"),"textlink","histTab!roles")}</div>
 <div class="notice">${e(local(x.limits))}</div>
 ${last?`<div class="paper flow"><div class="eyebrow">${tr("H20 · Interval","H20｜相隔時間")}</div><h2>${last.calendarDays} ${tr("days","天")}</h2><p>${tr("From the selected policy request to the first instruction visible to this desk. No saving or software advantage follows from the interval.","從選定政策請求到此角色可得知許可要求之日。這段期間無法證明節省金額或軟體優勢。")}</p>
 <p class="small">${last.on} → ${last.until}</p>${analyst?`<p>${tr("An analyst discussed the possibility earlier, on ","分析師更早曾討論這項可能性，日期為 ")}${analyst.on}${tr(". That spans ","，相隔 ")}${analyst.calendarDays}${tr(" days. A scenario carries no legal force."," 天。這項情境沒有法律效力。")}</p>`:""}</div>`:""}
 </aside>`;
 const stop=`<div class="dark flow"><div class="eyebrow">${state.day} · ${state.mode} · ${e(local(v.label))}</div>
 <h2>${title}</h2>${available}
 <div class="small">${tr("Only a named sender or recipient can see a reconstructed instruction early. C and D receive no invented partner records. The exercise cannot establish who actually read a notice.","僅發文與受文方能提前查閱回溯指令。C、D 不虛構夥伴提供的紀錄。本次演練無法證明誰實際讀過通知。")}</div></div>`;
 return stop+ (source?`<div class="paper leading" id="detail"><div class="row"><h3>${tr("Selected record","選取紀錄")}</h3>${btn("evidence",tr("Close","關閉"),"textlink","")}</div>${source}</div>`:"")+
 laterRecords(x)+existingRecords(x)+`<div class="aside reverse leading"><div>${blocks}${paragraph(local(x.selection))}</div>${aside}</div>`;
}
function roleGaps(x){
 return subhead(tr("Eight links an invoice cannot establish","一張發票無法回答的八個問題"),
   tr("No actual lot has been supplied. Each role needs evidence for this order. A public commercial relationship alone cannot fill it.","未提供真實批次。每個角色均須提出與本訂單相符的證據，不能只憑公開商業關係認定。"))+
   x.unknowns.map(u=>expandable(local(u.name),paragraph(local(u.needed))+
      note(local(u.alternative)),tag(u.state),u.id==="buyer")).join("")+
    '<div class="actions">'+go(tr("Change the end user in a fictional file","更換虛構交易中的使用者"),"review")+
    go(tr("See who uses the GPU","查看 GPU 使用關係"),"compute")+'</div>';
}
function eventFeed(x){
 const q=state.timeline.trim().toLocaleLowerCase();
 const rows=x.public.filter(r=>!q||[r.id,r.topic,r.fact.en,r.fact.zh,r.question.en,r.question.zh,...r.references.map(s=>s.issuer)].join(" ").toLocaleLowerCase().includes(q));
 const anchors=["h20-notice","h20-estimate","fy26-q1-charge","fy26-h1-net","h200-partial","h200-close"].filter(id=>x.public.some(r=>r.id===id));
 const count=state.recordCap;
 return `<div class="leading">${searchBox("timeline",tr("Search filings and government records","查找申報與政府紀錄"),q)}
 <div class="tools leading">${shortcuts("timeline",[["",tr("All","全部")],...anchors.map(id=>[id,id])])}</div>
 <div class="row leading"><h2>${tr("Public record","公開時間軸")}</h2>${mark(rows.length+" / "+x.public.length)}</div>
 <p class="small">${tr("Ordered by public availability. An earlier event date within a filing does not move publication earlier. Source links open external sites.","按公開日期排列。申報中較早的事件日期不會提前公開日。來源連結會開啟外部網站。")}</p>
 ${rows.slice(0,count).map((r,i)=>eventRecord(r,i===0)).join("")||note(tr("No matching disclosure by this date.","此日以前無符合的公開資料。"))}
 ${count<rows.length?btn("more",tr("Show more records","查看更多紀錄"),"btn secondary","recordCap"):""}</div>`;
}
function searchBox(key,title,val){
 return `<form class="controls" data-find="${key}"><label>${title}<input type="search" name="find" value="${e(val)}" maxlength="120"></label>
 <button type="submit" class="btn secondary">${tr("Search","搜尋")}</button></form>`;
}
function network(g){
 const records=g.links;
 const names=Object.keys(g.nodes).sort((a,b)=>a.localeCompare(b));
 const candidate=records.filter(r=>(!state.party||[r.from,r.to].includes(state.party))&&(!state.lane||r.lane===state.lane)&&(!state.status||r.status===state.status));
 const keys=["NVIDIA","TSMC","SK hynix","Hon Hai","Supermicro","CoreWeave"].filter(k=>names.includes(k));
 const n=state.edgeCap;
 return `<div class="flow">${commercialGraph(g)}<div id="directory">${subhead(tr("Search the relationships","查詢商務關係"),tr("The filter matches the two endpoints. For a company mentioned inside a longer list, use Names in the sources.","這裡只比對關係兩端。若公司列在長名單中，請另查「文件具名清單」。"))}</div><div class="inputs">
  ${select("party",tr("Organization or node","組織或節點"),[["",tr("All","全部")],...names.map(k=>[k,k])])}
  ${select("lane",tr("Subject","主題"),[["",tr("All subjects","所有主題")],...catalog.lanes.map(k=>[k,laneTitle(k)])])}
  ${select("status",tr("Evidence type","證據狀態"),[["",tr("All types","全部")],...catalog.statuses.map(k=>[k,status(k)])])}</div>
  ${shortcuts("party",[["",tr("All","全部")],...keys.map(k=>[k,k])])}
  <div class="metrics">
  ${metric(tr("Matching records","符合的紀錄"),candidate.length)}
  ${metric(tr("Source groups","來源組"),new Set(candidate.map(r=>r.overlap)).size)}
  ${metric(tr("Transaction evidence","可作交易佐證"),candidate.filter(r=>r.maySatisfyTransaction).length)}</div>
  ${note(tr("Read each link as a claim in a public document. The arrow indicates the recorded relationship. It may describe an announcement, a contract or an allegation. Overlapping sources share a group. A group can still depend on another group.","每條連結代表一項公開陳述。箭頭可能涉及公告、契約或指控。重疊來源歸為同組，不同組仍可能相互依賴。"))}
  <div>${candidate.slice(0,n).map(r=>edgeRecord(r)).join("")||paragraph(tr("No matching link by this date.","截至此日無對應紀錄。"))}</div>
  ${n<candidate.length?btn("more",tr("Show more links","載入更多關係"),"btn secondary","edgeCap"):""}
  <div>${download("ecosystem-"+g.asOf,g,tr("Save all dated links","儲存截至所選日期的全部關係"))}</div></div>`;
}
function geography(x){
 const calc=x.calculations;
 const metricLabels={
   "q1-charge-vs-indication":tr("Gap to the preliminary upper estimate","與初估上限差額"),
   "q1-margin-step":tr("Standalone H20 margin adjustment","H20 單項毛利率調整"),
   "h1-net-charge":tr("H20 net charge for the half","H20 半年淨費用"),
   "q1-china-presentation":tr("Q1 presentation difference","第一季表達差額"),
   "h1-china-presentation":tr("H1 presentation difference","上半年表達差額"),
   "q2-h200-limit":tr("Strict upper limit on Q2 H200 shipments","第二季 H200 出貨嚴格上限"),
   "q3-hopper-share":tr("Hopper share at displayed precision","按披露精度計的 Hopper 占比")};
 const cn={
  "q1-charge-vs-indication":"初估上限與入帳數字之差，無法據以判定節省金額。",
  "q1-margin-step":"只對該項目進行調整，其他非公認會計準則調整另計。",
  "h1-net-charge":"同一申報人已調節這筆 H20 半年稅前淨費用。算式可複核，但不是第二個獨立來源。",
  "q1-china-presentation":"同一季全球營收，地理分類方式改變。",
  "h1-china-presentation":"同一上半年全球營收。分類改變不能證明貨物移動。",
  "q2-h200-limit":"依披露精度計，出貨低於此值。無法推定確切金額。",
  "q3-hopper-share":"分子包含產品系列，數值經四捨五入。"};
 const unit=(key)=>lang==="en"?key:({"percentage points":"個百分點","USDm":"百萬美元","USDm strict upper bound":"百萬美元（嚴格上限）","approximate percent":"%（約）"})[key]||key;
 const figures=Object.entries(calc).map(([key,c])=>expandable(metricLabels[key]||key,
     paragraph(tr(c.limit,cn[key]))+
     paragraph(c.knownFrom+" · "+c.formula)+`<div class="chips">${[...new Set(c.inputs.map(i=>i.event))].map(evidenceLink).join("")}</div>`,
     mark((key==="q2-h200-limit"?"< ":"")+c.value+" "+unit(c.unit)),key==="h1-net-charge")).join("");
 return `<div class="flow">${x.geography.length?subhead(tr("What the same revenue can mean","同一筆營收，兩種歸屬"),
   tr("Compare China including Hong Kong by billing address and by the direct customer's headquarters. These geographic figures use millions of US dollars and the same worldwide total.","以帳單地址和直接客戶總部兩種口徑，對照中國含香港的營收。單位為百萬美元，全球營收分母相同。")):subhead(tr("Financial evidence","財務資料"))}
   ${x.geography.map(r=>`<div class="paper flow"><div class="row"><h3>${e(r.period)}</h3><span class="meta">${r.known} · ${e(r.formula)}</span></div>
   <div class="metrics">${metric(tr("Billed","帳單"),r.billed.toLocaleString("en-US"))}${metric(tr("Headquarters","總部"),r.headquarters.toLocaleString("en-US"))}
   ${metric(tr("Difference","差額"),r.delta.toLocaleString("en-US"))}${metric(tr("Global total","全球總額"),r.globalTotal.toLocaleString("en-US"))}</div>
   <div class="chips">${r.records.map(evidenceLink).join("")}</div></div>`).join("")||note(tr("No comparable geographic figures by this date.","截至此日尚無可比較的地理資料。"))}
   <h3>${tr("Calculations available on this date","當日可計算的數字")}</h3>
   ${figures?'<div>'+figures+'</div>':paragraph(tr("No supported calculation yet.","尚無可計算項目。"))}
   ${note(tr("Accounting figures alone cannot establish a shipment, an end user, diversion or the amount of loss a business could avoid.","無法單憑財報數字認定出貨、使用者、轉移或企業可避免的損失。"))}</div>`;
}
async function historyPage(){
 const current=state.histTab;
 const chooser=tabs("histTab",[["review",tr("Priorities","優先事項")],["sources",tr("Timeline","時間軸")],
 ["network",tr("Ecosystem","供應網路")],["roles",tr("Eight gaps","八項缺口")],["numbers",tr("Financial bridge","財務調節")],
 ["time",tr("Timing","時區與期限")],["inspection",tr("Public inspection","公開檢閱")]]);
 if(current==="inspection")return chooser+await inspectionPage();
 const x=await api("history",dayArgs());
 const body= current==="network"?await graphScreen():
   current==="sources"?eventFeed(x):current==="roles"?roleGaps(x):current==="numbers"?geography(x):current==="time"?clockCards(x):profile(x);
 return head(tr("Historical replay · Public sources","歷史回放｜公開資料"),tr("What did this desk know?","這個角色當時能知道什麼？"),
 tr("Choose a date and a role. See which questions the evidence could support at that time. Actual internal decisions are unknown.","選擇日期及角色，查看當時的證據足以提出哪些問題。無法得知實際內部決策。"))+
 dateBar()+chooser+
 body+`<div class="leading">${jsonBox(tr("Full dated assessment","完整時點評估"),x)}<div class="tools">${download("history-"+x.asOf,x)}
 ${go(tr("Test a fictional order","檢驗虛構訂單"),"trial")}</div></div>`;
}
