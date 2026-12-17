function resetFile(){
 Object.assign(user,{packet:null,compared:null,prior:null,draft:null,draftError:"",texts:["Pay USD 35,000 to affiliate ACCOUNT-9."],
   adjusted:null,review:null,dirty:false,form:null,raw:null});
 state.checkGroup="priority";
}
function resetJoint(){
 Object.assign(user,{finance:null,financeText:null,financeDirty:false,financeSaved:null});
}
function selectValue(key,v){
 if(key==="caseGroup")return selectValue("case",catalog.cases.find(c=>c.action===v).id);
 if(key==="case"){
   state.caseGroup=catalog.cases.find(c=>c.id===v).action;
   resetFile();
   state.fileTab="review";
 }
 if(key==="day"||key==="mode"||key==="desk"){
   state.evidence=""; state.timeline=""; state.recordCap=10;
   state.lane="";state.status="";state.party="";state.sector="";state.pair="";state.claim="";state.issuerName="";
 }
 if(key==="party"||key==="lane"||key==="status"||key==="day")state.edgeCap=12;
 if(key==="timeline")state.recordCap=10;
 if(key==="role")resetRoles();
 if(key==="issuerName"||key==="day")state.nameCap=6;
 if(key==="service")user.service=null;
 if(key==="continuation")user.continuation=null;
 if(key==="fileType"&&v==="service")state.poolMode="service";
 if(key==="principal")user.principal=null;
 if(key==="draw")user.draw=null;
 if(key==="price")user.pricing=null;
 if(key==="batch")user.batch=null;
 if(key==="sequence")user.holder=null;
 if(key==="joint")resetJoint();
 if(key==="scene")state.simDate=catalog.scenes.find(f=>f.id===v).focus;
 if(key==="fileTab"&&v==="draft")user.draft=null;
 if(key==="histTab")state.evidence="";
 if(Object.hasOwn(state,key))state[key]=v;
}
function navigate(name){
 if(["brief","review","finance","history","trial","atlas"].includes(name)){
   state.section=name;
 }else if(name==="amounts"){
   selectValue("price","offset");state.section="review";state.fileType="values";
 }else if(name==="queue"){
   state.section="review";state.fileType="batch";state.batchMode="queue";
 }else if(name==="orders"){
   state.batchMode="joint";
   selectValue("batch","shared");state.section="review";state.fileType="batch";
 }else if(["service","continuation","objection"].includes(name)){
   state.section="review";state.fileType="service";state.poolMode=name;
 }else if(name==="principal"){
   state.section="review";state.fileType="principal";
 }else if(name==="fields"){
   selectValue("role","address");state.section="review";state.fileType="fields";
 }else if(["lease","draw","wire"].includes(name)){
   state.section="finance";state.financeType=name;
 }else if(name==="inspection"){
   state.section="history";state.histTab="inspection";
 }else if(name==="companies"){
   selectValue("day",catalog.last);state.section="history";state.histTab="network";state.graphMode="edges";
 }else if(name==="opening"||name==="sources"){
   Object.assign(state,{section:"history",histTab:name==="sources"?"sources":"review",evidence:"",
   day:name==="sources"?"2025-05-28":"2025-04-09",mode:"A",desk:"exporter",party:"",lane:"",status:"",timeline:"",recordCap:10});
 }else if(name==="advance"){
   selectValue("case","stress"); state.section="review";state.fileType="review";
 }else if(art.plates.includes(name)){
   state.section="atlas";state.art=name;
 }else return;
 const fragment=["service","continuation","objection"].includes(name)?name:state.section;
 if(location.hash!=="#"+fragment){
   try{window.history.pushState({}, "", "#"+fragment);}catch(_){/* Some file viewers disallow history. */}
 }
 return render(name==="companies"?"#companies":"top");
}
function busy(active){
 $("#main").setAttribute("aria-busy",String(active));
 document.body.classList.toggle("busy",active);
 if(active){$("#message").textContent="";$("#message").classList.remove("error");}
}
function failure(err,where){
 const msg=tr("No new assessment. ","未產生新的評估。")+(err?.message||tr("Check the input.","請檢查輸入。"));
 const target=where||$("#message");
 target.textContent=msg;target.setAttribute("role","alert");
 target.classList.add("error");
 if(where)target.scrollIntoView({block:"nearest"});
 busy(false);
}
async function render(destination=""){
 const g=++generation;
 chrome();busy(true);
 const previousFocus=document.activeElement?.id;
 const scroll=window.scrollY;
 const pane=$("#main");
 try{
   const tasks={brief:home,history:historyPage,review:transaction,finance:financing,trial:trials,atlas};
   const start=nref;
   const content=await tasks[state.section]();
   if(g!==generation)return;
   if(!content)throw Error("Missing view");
   for(const key of ledger.keys())if(Number(key.slice(1))<=start)ledger.delete(key);
   pane.innerHTML=content;
   const visibleRefs=new Set([...pane.querySelectorAll("[data-json],button[data-act=save]")].map(el=>el.dataset.json||el.dataset.val));
   for(const key of ledger.keys())if(!visibleRefs.has(key))ledger.delete(key);
   pane.dataset.ready=state.section;
   pane.dataset.render=String(g);
   busy(false);
   if(destination==="top"){window.scrollTo(0,0);pane.focus({preventScroll:true});}
   else if(destination&&$(destination))$(destination).scrollIntoView({block:"start"});
   else{
     if(previousFocus&&document.getElementById(previousFocus))document.getElementById(previousFocus).focus({preventScroll:true});
     window.scrollTo(0,scroll);
   }
 }catch(err){
   if(g!==generation)return;
   pane.innerHTML=`<div class="initial"><div id="fail"></div><div class="actions">${btn("retry",tr("Try again","重試"))}${btn("restart",tr("Restore defaults","恢復預設"),"btn secondary")}</div></div>`;
   pane.dataset.ready="error";
   failure(err,$("#fail"));
 }
}
function clearDraftResult(){
 user.dirty=true;
 const hint=$("#edit-state");
 if(hint)hint.textContent=tr("Unsubmitted. Re-evaluate before relying on any earlier result.","變更尚未送出。引用先前結果前請重新評估。");
}
document.addEventListener("input",evt=>{
 const node=evt.target;
 if(node.matches("#edit-form input,#raw,#earlier,#texts,#roleJson,#batchJson,#bookJson,#priceJson,#priceReceipt,#drawJson,#principalJson,#serviceJson,#continuationJson,#sequenceJson,#registerJson,#jointJson,#confirmation input,#confirmation textarea")){
    // An edit in progress invalidates any still outstanding form response.
    if(document.body.classList.contains("busy")){generation++;busy(false);}
 }
 if(node.matches("#edit-form input")){
   user.form=Object.fromEntries(new FormData($("#edit-form")));clearDraftResult();
 }
 if(node.id==="raw"){user.raw=node.value;clearDraftResult();}
 if(node.id==="earlier"){user.prior=node.value;clearDraftResult();}
 if(node.id==="texts"){user.texts=node.value.split("\n");user.draft=null;$("#draft-area").replaceChildren();}
 if(node.id==="continuationJson"){
   user.continuation={raw:node.value,dirty:true};
   $("#continuation-result").hidden=true;
   $("#continuation-state").textContent=tr("Recheck the edited file.","請重查修改後的資料。");
 }
 if(node.id==="serviceJson"){
   user.service={raw:node.value,dirty:true};
   $("#service-result").hidden=true;
   $("#service-state").textContent=tr("Recheck the edited file.","請重查修改後的資料。");
 }
 if(node.id==="principalJson"){
   user.principal={raw:node.value,dirty:true};
   $("#principal-result").hidden=true;
   $("#principal-state").textContent=tr("Recheck the edited file.","請重查修改後的資料。");
 }
 if(node.id==="drawJson"){
   user.draw={raw:node.value,dirty:true};
   $("#draw-result").hidden=true;
   $("#draw-state").textContent=tr("Recheck the edited file.","請重查修改後的資料。");
 }
 if(node.id==="priceJson"||node.id==="priceReceipt"){
   user.pricing={packet:$("#priceJson").value,register:$("#priceReceipt").value,dirty:true};
   $("#price-result").hidden=true;
   $("#price-state").textContent=tr("Recheck the source records.","請重新核對來源資料。");
 }
 if(node.id==="batchJson"||node.id==="bookJson"){
   user.batch={packet:$("#batchJson").value,register:$("#bookJson").value,dirty:true};
   $("#batch-result").hidden=true;
   $("#batch-state").textContent=tr("Recheck the new packet against the holder’s record.","請將新資料與保管方的紀錄重新核對。");
 }
 if(node.id==="sequenceJson"||node.id==="registerJson"){
   user.holder={packet:$("#sequenceJson").value, register:$("#registerJson").value, dirty:true};
   $("#sequence-result").hidden=true;
   $("#sequence-state").textContent=tr("Edited. Check the register to review this submission.","內容已修改。請重新比對登錄簿。");
 }
 if(node.id==="roleJson"){
   user.roleText=node.value;user.roleDirty=true;
   $("#role-state").textContent=tr("Unsubmitted. The earlier result is stale.","變更尚未送出。先前結果已過時。");
   $("#roles-result").hidden=true;
 }
 if(node.id==="jointJson"){
   user.financeText=node.value;user.financeDirty=true;
   $("#linked-state").textContent=tr("Unsubmitted. The earlier result is stale.","變更尚未送出。先前結果已過時。");
   $("#facility-result").hidden=true;
   $("#facility-files").hidden=true;
 }
});
document.addEventListener("toggle",event=>{
 const node=event.target;
 if(node.open&&node.dataset.json){
  const v=ledger.get(node.dataset.json);
  if(v)node.querySelector("pre").textContent=JSON.stringify(v.data,null,2);
 }
},true);
document.addEventListener("change",evt=>{
 const node=evt.target;
 if(!node.dataset.select||!catalog)return;
 if(node.type==="date"&&(!node.value||!node.validity.valid)){
   node.value=state.day;
   $("#message").textContent=tr("Choose a date in the study period.","請在研究期間內選擇日期。");return;
 }
 selectValue(node.dataset.select,node.value);
 render();
});
document.addEventListener("click",async evt=>{
 const b=evt.target.closest("button[data-act]");
 if(!b||!catalog)return;
 const action=b.dataset.act,v=b.dataset.val||"";
 if(action==="milestone"){
   state.leaseStart="2029-10-31";
   state.leaseEnd=v==="after"?"2029-11-01":v==="missing"?"unknown":"2029-10-31";
   return render();
 }
 if(action==="channel"){
   const [key,value]=v.split("!");
   if(key==="sector"){state.sector=value;state.pair=state.claim="";}
   if(key==="pair"){state.pair=value; state.claim="";}
   if(key==="claim")state.claim=value;
   const dest=(key==="pair"||key==="claim")&&window.innerWidth<=760?"#market-card":"";
   await render(dest);
   $(dest||"#map-"+key+"-"+value)?.focus({preventScroll:true});
   return;
 }
 if(action==="directory"){
   state.lane="";state.status="";selectValue("party",v);return render("#directory");
 }
 if(action==="language"){lang=lang==="en"?"zh":"en";return render();}
 if(action==="go")return navigate(v);
 if(action==="set"){const [k,t]=v.split("!");selectValue(k,t);return render();}
 if(action==="evidence"){state.histTab="review";state.evidence=v;return render(v?"#detail":"");}
 if(action==="retry")return render();
 if(action==="restart"){window.location.reload();return;}
 if(action==="resetFile"){resetFile();state.fileTab="review";return render();}
 if(action==="resetRoles"){resetRoles();return render();}
 if(action==="resetJoint"){resetJoint();return render();}
 if(action==="more"){state[v]+=12;return render();}
 if(action==="save"){
   const item=ledger.get(v);
   if(item)textFile(item.kind+".json",typeof item.data==="string"?item.data:JSON.stringify(item.data,null,2)+"\n");
 }
 if(action==="svg"&&Object.hasOwn(art.images,v)){
   const raw=Uint8Array.from(atob(art.images[v].src.split(",")[1]),c=>c.charCodeAt(0));
   textFile(v,raw,"image/svg+xml");
 }
});
document.addEventListener("submit",async evt=>{
 evt.preventDefault();
 const form=evt.target;
 if(!catalog)return;
 const values=Object.fromEntries(new FormData(form));
 if(form.hasAttribute("data-find")){
    selectValue(form.dataset.find,values.find.trim());return render();
 }
 if(!isLocal||document.body.classList.contains("busy"))return;
 const g=++generation;busy(true);
 if(form.id==="json-form"||form.id==="edit-form")clearDraftResult();
 const prev=form.querySelector(".form-error"); if(prev)prev.remove();
 const field=document.createElement("div");field.className="form-error";form.append(field);
 const submit=form.querySelector("button[type=submit],button:not([type])"); if(submit)submit.disabled=true;
 try{
   const name=state.case;
   if(form.id==="continuation-form"){
     const packet=$("#continuationJson").value;
     const result=await api("continuation-review",{packet});
     if(g!==generation)return;
     user.continuation={packet:JSON.parse(packet),raw:packet,result,dirty:false};
     return render("#continuation-result");
   }
   if(form.id==="service-form"){
     const packet=$("#serviceJson").value;
     const result=await api("service-review",{packet});
     if(g!==generation)return;
     user.service={packet:JSON.parse(packet),raw:packet,result,dirty:false};
     return render("#service-result");
   }
   if(form.id==="principal-form"){
     const packet=$("#principalJson").value;
     const result=await api("principal-review",{packet});
     if(g!==generation)return;
     user.principal={packet:JSON.parse(packet),raw:packet,result,dirty:false};
     return render("#principal-result");
   }
   if(form.id==="draw-form"){
     const packet=$("#drawJson").value;
     const result=await api("borrowing-review",{packet});
     if(g!==generation)return;
     user.draw={packet:JSON.parse(packet),raw:packet,result,dirty:false};
     return render("#draw-result");
   }
   if(form.id==="price-form"){
     const packet=$("#priceJson").value, register=$("#priceReceipt").value;
     const result=await api("value-review",{packet,register});
     if(g!==generation)return;
     user.pricing={packet:JSON.parse(packet),register:JSON.parse(register),result,dirty:false};
     return render("#price-result");
   }
   if(form.id==="batch-form"){
     const packet=$("#batchJson").value, register=$("#bookJson").value;
     const result=await api("balance",{packet,register});
     if(g!==generation)return;
     user.batch={packet:JSON.parse(packet),register:JSON.parse(register),result,dirty:false};
     return render("#batch-result");
   }
   if(form.id==="sequence-form"){
     const packet=$("#sequenceJson").value, register=$("#registerJson").value;
     const result=await api("reconcile",{packet,register});
     if(g!==generation)return;
     user.holder={packet,register,result,dirty:false};
     return render("#sequence-result");
   }
   if(form.id==="role-form"){
     const raw=$("#roleJson").value;
     const result=await api("role-review",{packet:raw});
     if(g!==generation)return;
     Object.assign(user,{roleResult:result,roleText:raw,roleSaved:raw,roleDirty:false});
     return render("#roles-result");
   }
   if(form.id==="linked-form"){
     const raw=$("#jointJson").value;
     const result=await api("facility",{packet:raw,details:false});
     if(g!==generation)return;
     Object.assign(user,{finance:result,financeText:raw,financeSaved:raw,financeDirty:false});
     return render("#facility-result");
   }
   let raw,earlier,adjusted=null;
   if(form.id==="json-form"){raw=$("#raw").value;earlier=$("#earlier").value.trim();}
   else{
     const initial=await api("example",{name});
     if(g!==generation)return;
     earlier=JSON.stringify(initial);
     if(form.id==="edit-form"){
       const edits={};
       for(const [path,,kind] of pathsFor(initial)){
         const val=values[path];
         if(kind==="integer"&&!/^\d{1,13}$/.test(val))throw Error(tr("Use whole US cents or integer days.","金額以整數美分輸入，天數以整數輸入。"));
         const chosen=kind==="integer"?Number(val):val;
         if(at(initial,path)!==chosen)edits[path]=chosen;
       }
       const amendment=await api("amend",{packet:earlier,edits});
       if(g!==generation)return;
       raw=JSON.stringify(amendment);
     }else if(form.id==="source-text"){
       const texts=$("#texts").value.split("\n").filter(t=>t.trim());
       const d=await api("intake",{packet:earlier,texts});
       if(g!==generation)return;
       user.draft=d;user.texts=texts;return render("#draft-area");
     }else if(form.id==="confirmation"){
       const d=user.draft;
       if(!d||values.checked!=="on")throw Error(tr("Review the original text first.","請先核對原文。"));
       const resolution={digest:d.digest,checked:catalog.confirmation,reason:values.reason,
         terms:{amountMinor:Number(values.amountMinor),account:values.account,beneficiary:values.beneficiary}};
       adjusted=await api("confirm",{packet:earlier,draft:JSON.stringify(d),resolution:JSON.stringify(resolution)});
       if(g!==generation)return;
       raw=JSON.stringify(adjusted.request);
     }else throw Error("Unexpected form");
   }
   const result=earlier?await api("compare",{before:earlier,packet:raw}):await api("evaluate",{packet:raw});
   if(g!==generation)return;
   Object.assign(user,{review:result,packet:JSON.parse(raw),compared:earlier?JSON.parse(earlier):null,
      dirty:false,adjusted,raw,prior:earlier,form:form.id==="edit-form"?values:null});
   state.fileTab="review";state.checkGroup="priority";
   return render("#file-result");
 }catch(err){
    if(g!==generation)return;
    failure(err,field);
 }finally{
    if(g===generation)busy(false);
    if(submit)submit.disabled=false;
 }
});
function address(){
 const tab=location.hash.slice(1);
 if(tab==="inspection"){
   state.section="history";state.histTab="inspection";
 }else if(tab==="companies"){
   selectValue("day",catalog.last);state.section="history";state.histTab="network";state.graphMode="edges";
 }else if(tab==="names"){
   selectValue("day",catalog.last);state.section="history";state.histTab="network";state.graphMode="lists";
 }else if(tab==="queue"){
   state.section="review";state.fileType="batch";state.batchMode="queue";
 }else if(["amounts","orders","sequence"].includes(tab)){
   state.batchMode="joint";
   state.section="review";state.fileType=({amounts:"values",orders:"batch",sequence:"sequence"})[tab];
 }else if(["service","continuation","objection"].includes(tab)){
   state.section="review";state.fileType="service";state.poolMode=tab;
 }else if(tab==="principal"){
   state.section="review";state.fileType="principal";
 }else if(tab==="fields"){
   state.section="review";state.fileType="fields";
 }else if(["lease","draw","wire"].includes(tab)){
   state.section="finance";state.financeType=tab;
 }else if(art.plates.includes(tab)){
   state.section="atlas";state.art=tab;
 }else{
   state.section=["brief","history","review","finance","trial","atlas"].includes(tab)?tab:"brief";
   if(tab==="finance")state.financeType="linked";
 }
}
window.addEventListener("popstate",()=>{
 if(!catalog)return;
 address();
 render("top");
});
(async()=>{
 try{
   if(!isLocal)await loadBook();
   catalog=await api("list");
   state.base="C";
   address();
   await render(location.hash==="#companies"?"#companies":"");
 }catch(err){
   $("#main").innerHTML='<div id="fail" class="initial"></div>';
   failure(err,$("#fail"));
 }
})();
})();
