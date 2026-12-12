"use strict";
// Only present on the local, loopback-bound evaluator.
const dialog = $("#editor");
async function post(path, data) {
  const result = await fetch(path, {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
  if(!result.ok)throw Error((await result.json()).error);
  return result;
}
async function getReport(){
  try{
    const response=await post("report",{doc:packet.doc});
    download("assessment.zip",await response.blob());
  }catch(e){error(e.message);}
}
function edit(){
  if(room.getAttribute("aria-busy")==="true")return;
  const doc=packet.doc, v=doc.versions.at(-1), p=v.proposal, o=p.options.find(opt=>opt.id===selected);
  const opts=(ks,s)=>ks.map(k=>`<option ${k===s?"selected":""} value="${esc(k)}">${k===""?t("No new record","不新增佐證"):k==="board"?t("Board","董事會"):word(k)}</option>`).join("");
  const sel=(name,caption,ks,s)=>`<label>${caption}<select name="${name}">${opts(ks,s)}</select></label>`;
  const field=(name,caption,value="",type="text",required=true)=>`<label>${caption}<input name="${name}" type="${type}" value="${esc(value)}" ${required?"required":""}></label>`;
  const section=(id,caption,inputs,submit,open=false)=>`<details ${open?"open":""}><summary>${caption}</summary>
    <form id="${id}">${inputs}<button class="primary full">${submit}</button></form></details>`;
  const resolve=doc.decision;
  const draft=packet.template;
  const today=doc.asOf;
  const dateField=()=>field("recorded",t("Recorded","紀錄日期"),today,"date");
  const ref=()=>field("ref",t("Receipt reference","佐證索引"));
  const target=v.assessment.alternatives.find(plan=>plan.id===selected);
  const options=[...target.findings.map(f=>selected+"/"+f.ruleId),"proposal"];
  const defaultKey=target.findings.find(f=>bad(f)&&f.support.length)?.support[0].key||"customer";
  dialog.innerHTML=`<button id="close">${t("Close","關閉")}</button>
    <h2 id="edit-title">${title(o.label)} · v${v.version}</h2>
    <p>${t("Use synthetic records only. Save JSON before switching stages. An update creates a new version. Mark evidence supported only after reviewing the entire assertion.","僅用模擬紀錄。切換階段前請儲存 JSON。變更將建立新版本。須確認完整主張後才可標為有佐證。")}</p>
    ${resolve&&!resolve.receipt?`<p class="attention">${t("This exercise cannot cancel an open condition or replace that decision. Do not log completion for abandoned work. Review any surviving duties separately.","本演練無法撤銷未結條件或取代該決議。已放棄的工作不可登記為完成，請另行確認仍須履行的義務。")}</p>`:""}
    ${section("revise",t("Recheck evidence and timing","重查佐證與時程"),
      field("cutoff",t("Evidence through","資料截至"),today,"date")+field("target",t("Buyer deadline","交貨期限"),p.target,"date")+
      field("days",t("Line ready after days","產線就緒天數"),o.days??"","number",false)+
      field("water",t("Water test","回收水測試"),o.environment.completion??"","date",false)+
      field("peak",t("Peak workday · min","最長工作日 · 分鐘"),o.labor.day??"","number",false)+
      sel("preference",t("Compare by","比較方式"),["speed","cost","open"],p.preference)+
      field("low",t("Low estimate · TWD","低估計 · 新臺幣"),o.low??"","number",false)+
      field("high",t("High estimate · TWD","高估計 · 新臺幣"),o.high??"","number",false)+
      sel("route",t("Proposed body","擬議核決機關"),["board","manager","shareholders","unknown"],p.route)+
      field("basis",t("Authority document","授權文件"),p.basis??"","text",false)+
      sel("key",t("Evidence stream","佐證項目"),packet.streams,defaultKey)+
      sel("state",t("New review","新審查"),["","yes","no","withdrawn","conflict","unknown"],"")+
      field("ref",t("Reference or reason","佐證索引或原因")),t("Reassess","重新評估"),true)}
    ${section("challenge",t("Challenge the current record","質疑本次紀錄"),
      sel("kind",t("Kind","類別"),["question","fact","interpretation","preference","dissent"])+
      sel("target",t("Question","問題"),options,"proposal")+field("author",t("Reviewer","審查人"))+
      field("text",t("Objection or question","異議或問題")),t("Record challenge","記錄意見"))}
    ${section("resolve",t("Record a conditional choice","記錄附條件決議"),
      `<span class="full">${title(v.assessment.route.label)} · ${title(o.label)} · ${t("Simulation only","僅供演練")}</span>`+
      field("text",t("Exact resolution","決議原文"))+field("condition",t("Precondition","前提"))+
      field("owner",t("Condition owner","負責人"))+field("due",t("Due by start","啟動前完成"),p.date,"date"),t("Preserve choice","儲存決議"))}
    ${resolve?section("fulfill",t("Attach condition receipt","附上條件佐證"),`<div class="full">${esc(resolve.option)} · v${resolve.version} · ${esc(resolve.condition)}</div>`+ref()+dateField(),t("Log receipt","記錄佐證"))+
      section("observe",t("Record simulated delivery","記錄模擬交貨"),
      `<div class="full">${esc(resolve.option)} · v${resolve.version}</div>`+
      field("delivered",t("Actual delivery","實際交貨"),"","date")+field("spent",t("Actual TWD","實際支出"),"","number")+ref()+dateField(),
      t("Compare with meeting","對照決議")):""}
    ${section("intake",t("Exercise template or saved history","演練範本或開啟紀錄"),
      `<p class="full">${t("The template has an empty evidence ledger. It keeps the simulated TSMC site, timing, costs and board route. Only this actor appears in all three reviewed families. Changing the name does not establish applicability. Limit transfers to reviewed Taiwan sublicenses of a sole-owner trade secret.","範本的佐證紀錄為空，仍保留模擬的台積電廠址、時程、成本及董事會核決途徑。僅此法人同時列入三類審查名單。改名無法證明適用性。僅限已審查且為單一所有人營業秘密的境內再授權。")}</p>
       <label class="full">JSON<input type="file" accept=".json" id="file"></label>
       <label class="full">${t("Proposal or record","提案或紀錄")}<textarea name="raw">${esc(JSON.stringify(draft,null,2))}</textarea></label>`,t("Open and verify","開啟並驗證"))}
    <div id="problem" role="alert" hidden></div>`;
  dialog.setAttribute("aria-labelledby","edit-title");
  $("#close").onclick=()=>dialog.close();
  $("#file").onchange=async e=>{if(e.target.files.length)$("#intake textarea").value=await e.target.files[0].text();};
  dialog.oncancel=e=>{if($("#close").disabled)e.preventDefault();};
  dialog.onsubmit=async e=>{
    e.preventDefault();
    const form=e.target, data=Object.fromEntries(new FormData(form)), kind=form.id;
    let body={doc,event:{type:kind,...data}};
    if(kind==="intake")body={raw:data.raw};
    if(kind==="resolve")Object.assign(body.event,{option:selected,body:p.route,state:"conditional"});
    if(kind==="observe")body.event.spent=Number(data.spent);
    if(kind==="revise"){
      const q=structuredClone(p), edited=q.options.find(x=>x.id===selected);
      q.cutoff=data.cutoff;q.target=data.target;q.preference=data.preference;
      q.route=data.route; q.basis=data.basis||null;
      edited.low=data.low===""?null:Number(data.low);edited.high=data.high===""?null:Number(data.high);
      edited.days=data.days===""?null:Number(data.days);
      edited.environment.completion=data.water||null;
      edited.labor.day=data.peak===""?null:Number(data.peak);
      body={doc,event:{type:"revise",proposal:q,reason:data.ref}};
      if(data.state)body.add={option:selected,key:data.key,state:data.state,ref:data.ref};
    }
    dialog.querySelectorAll("button").forEach(b=>b.disabled=true);
    const ticket=++serial;
    try{
      const fresh=await (await post("step",body)).json();
      if(ticket!==serial||!dialog.open)return;
      packet=fresh; stage=-1; dialog.close(); error("");render();room.focus();
    }catch(e){
      $("#problem").textContent=e.message;$("#problem").hidden=false;
      $("#problem").scrollIntoView({block:"center"});
    }finally{dialog.querySelectorAll("button").forEach(b=>b.disabled=false);}
  };
  dialog.showModal();
}
