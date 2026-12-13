// Loopback only. The server validates every packet and owns the assessment.
// One draft and a checked packet are saved per browser origin. Original files stay outside this store.
import {$, t, esc, icon, focus, error, run, digest, translate, policy, showPacket,
        fieldTitles, passage, locator, claimCard, short, sampleLinks, linkReference} from "./app.js";

const encoder = new TextEncoder();
const empty = () => ({
  packet:null, draft:{policy:"scope1-fit/1",target:{metric:"Scope1"},xbrl:null,candidates:[],reason:""},
  view:"claim", sourceIndex:-1, upload:{}, receipt:null, withdrawal:"", assessed:false
});
let desk=empty(), database, stamp, lastWrite=Promise.resolve(), dirty=false, unsaved=0;
let recovery, pendingFile;
const work=$("#work");
const draft=()=>desk.draft;
const current=()=>draft().candidates[desk.sourceIndex];
const previous=()=>desk.packet?.versions.at(-1).draft;
const bytesOf = bytes => {
  let binary="";
  for(let i=0;i<bytes.length;i+=32768)binary+=String.fromCharCode(...bytes.subarray(i,i+32768));
  return btoa(binary);
};
const sourceError = ["Use a text-based PDF or a UTF-8 .txt file. You can paste a located excerpt instead.","請使用含文字的 PDF 或 UTF-8 .txt 檔，也可貼上附出處的摘錄。"];
const saveError = ["Local save failed. Keep this tab open. Check browser storage or reload after closing other tabs. Export assessed records first.",
  "本機儲存失敗。請保持分頁開啟並檢查瀏覽器儲存空間，或關閉其他分頁後重新載入。請先匯出已評估紀錄。"];
async function api(name, payload){
  let response, content;
  try{
    response=await fetch("./api/"+name,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    content=await response.json();
  } catch {
    if(response?.status===413)throw ["This packet exceeds the workspace size limit. Use a smaller file or excerpt.","資料包超出大小限制，請使用較小檔案或摘錄。"];
    throw ["Check that the local server is running, then retry. This edit is still here.","請確認本機伺服器正在執行並重試，本次編輯仍保留。"];
  }
  if(!response.ok || content.error)throw Array.isArray(content.error) ? content.error : [content.error,content.error];
  return content;
}
const openPacket = data => api("open",{data});
export async function exportBytes(packet,n,format){
  const {data}=await api("export",{packet,n,format});
  return Uint8Array.from(atob(data),c=>c.charCodeAt(0));
}

// Compare the previous saved head inside the same transaction as the write.
// A second tab must not silently replace a more recent review.
function storage(write){
  return new Promise((resolve,reject)=>{
    const tx=database.transaction("desk",write===undefined?"readonly":"readwrite");
    const store=tx.objectStore("desk");
    const prior=store.get("current");
    tx.onabort=()=>reject(saveError);
    tx.oncomplete=()=>resolve(prior.result);
    prior.onsuccess=()=>{
      if(write===undefined)return;
      if(stamp!==prior.result?.stamp){tx.abort();return;}
      if(write===null)store.delete("current");
      else store.put(write,"current");
    };
  });
}
function signal(){
  const node=$("#saved");
  if(node)node.textContent=dirty?t("Unsaved edits","尚未儲存"):unsaved?t("Saving…","儲存中…"):
    stamp?t("Saved in this browser","已存於此瀏覽器"):t("This browser only","僅存於此瀏覽器");
}
function save(clear=false){
  unsaved++;
  signal();
  const raw=clear?null:JSON.stringify({version:1,desk});
  lastWrite=lastWrite.then(async()=>{
    try{
      const next=clear?null:{raw,stamp:await digest(encoder.encode(raw))};
      await storage(next);
      stamp=next?.stamp;
      dirty=false;
    }catch{
      dirty=true;
      error(saveError);
    }
    unsaved--;
    signal();
  });
  return lastWrite;
}
window.addEventListener("beforeunload",e=>{
  if(unsaved || dirty){e.preventDefault();e.returnValue=true;}
});
async function resume(){
  database=await new Promise((resolve,reject)=>{
    const req=indexedDB.open("wse-scope-review-v1",1);
    req.onupgradeneeded=()=>req.result.createObjectStore("desk");
    req.onsuccess=()=>resolve(req.result);
    req.onerror=reject;
  });
  const item=await storage();
  if(!item)return;
  stamp=item.stamp;
  const problem=["The stored draft failed its integrity or version check. Erase only this browser copy and reopen a retained packet.","草稿未通過完整性或版本檢查。請清除此瀏覽器的副本後重新匯入保留的資料包。"];
  if(!stamp || await digest(encoder.encode(item.raw))!==stamp)throw problem;
  const saved=JSON.parse(item.raw);
  if(saved.version!==1 || saved.desk.draft.policy!=="scope1-fit/1")throw problem;
  const copy=saved.desk;
  if(copy.packet)copy.packet=await openPacket(bytesOf(encoder.encode(JSON.stringify(copy.packet))));
  desk=copy;
}

const headings={
  claim:["Claim","聲明"], evidence:["Evidence","佐證"], compare:["Compare","比對"], records:["Results","結果"]
};
function tools(){
  $("#tools").innerHTML=`<nav class="steps" aria-label="${t("Review steps","審查步驟")}">
    ${Object.entries(headings).map(([key,title],i)=>key==="records"&&!desk.packet?"":`<button id="${key}" ${key===desk.view?'aria-current="step"':""}>
      <span>0${i+1}</span>${t(...title)}</button>`).join("")}</nav>
    <details id="storage"><summary><span id="saved"></span> ${icon("down")}</summary>
      <div><p>${t("One draft and its reviewed versions are saved unencrypted in this browser’s IndexedDB at this address. Use permitted material on a private device only. Export before clearing site data or changing ports.",
      "此網址的瀏覽器 IndexedDB 會以未加密方式儲存一份草稿及其審查版本。請僅在私人裝置使用獲准的資料。清除網站資料或更換連接埠之前請先匯出。")}</p>
      <p>${t("Extracted text is saved. Original evidence files and exported copies are yours to manage.","保留擷取文字。原始佐證與已匯出的檔案須自行管理。")}</p>
      <button id="erase">${t("Erase local review","清除此筆本機審查")}</button></div></details>`;
  signal();
}
function fileInput(id,title,accept){
  return `<label class="file">${icon("doc")} ${title}
     <input type="file" id="${id}" accept="${accept}" aria-label="${title}"></label>`;
}
function field(name,title,value="",opts={}){
  const {type="text",required=true,hint="",choices,extra="",full=false}=opts;
  const attrs=`name="${name}" ${required?"required":""} ${extra}`;
  const control=choices
    ? `<select ${attrs}>${choices.map(([key,text])=>`<option value="${esc(key)}" ${key===value?"selected":""}>${esc(text)}</option>`).join("")}</select>`
    : `<input ${attrs} type="${type}" value="${esc(value)}">`;
  return `<label class="${full?"full":""}"><span>${title}</span>${control}${hint?`<small>${hint}</small>`:""}</label>`;
}
const identity=["scheme","identifier","amount","start","end","population","unit","metric"];
const required=[...identity,"name","cutoff","party","purpose","preparer","level"];
function claim(){
  const d=draft(), target=d.target;
  const f=(key,en,zh,opts={})=>field(key,t(en,zh),target[key],{
    ...opts,extra: (opts.extra||"") + ((key==="metric" || (identity.includes(key)&&d.xbrl))?" disabled":"")
  });
  const bound=d.xbrl;
  const pick=["",t("Select…","請選擇…")];
  return `<div class="edit-layout">
  <form class="paper" id="target" autocomplete="off" novalidate>
    <div class="split-head"><h2>${t("What was reported?","報導了什麼？")}</h2>
    ${fileInput("assertion",t("Import XBRL","匯入 XBRL"),".json")}</div>
    ${bound?`<div class="binding"><strong>${t("Bound to validated xBRL-JSON","連結至已驗證的 xBRL-JSON")}</strong>
      <p>${t("Imported fields are locked. Re-import a revision or detach to enter a different claim.","匯入的欄位已鎖定。請重新匯入修訂檔，或解除連結後編輯。")}</p>
      ${desk.receipt?.originalFact?`<details><summary>${t("Original dimensions and accuracy","原始維度與精度")}</summary><pre>${esc(JSON.stringify(desk.receipt.originalFact,null,2))}</pre></details>`:""}
      <button type="button" id="detach">${t("Detach assertion","解除連結")}</button></div>`:""}
    <div class="grid">
      ${f("name","Legal entity name","法人名稱",{full:true,hint:t("Display label only. The namespace and identifier establish the entity to compare.","名稱僅供顯示。比對法人須依識別碼命名空間與登記識別碼。")})}
      ${f("scheme","Identifier namespace","識別碼命名空間",{hint:"https://example.org/entities"})}
      ${f("identifier","Registered identifier","登記識別碼",{hint:t("Use the exact code from that register.","請依該登記資料填寫完整識別碼。")})}
      ${f("metric","Metric","指標",{full:true})}
      ${f("amount","Exact quantity","精確數量",{extra:'inputmode="decimal"',hint:t("Keep trailing zeros. No separators.","保留小數末尾的零，不加千分位。")})}
      ${f("unit","Unit","單位",{choices:[pick,["tCO2e","tCO₂e"],["kgCO2e","kgCO₂e"]]})}
      ${f("start","First day","開始日期",{type:"date"})}${f("end","Last day","結束日期",{type:"date"})}
      ${f("population","Reporting population","報導母體",{full:true,extra:'maxlength="1000"',hint:t("Identify the exact entities and sites or their list and edition.","請列出正確法人與場址，或註明清單與版次。")})}
    </div>
    <h3>${t("Review request","審查要求")}</h3>
    <div class="grid">
      ${f("level","Assurance level","確信程度",{choices:[pick,["reasonable",translate("reasonable")],["limited",translate("limited")]]})}
      ${f("cutoff","Knowledge cutoff","資料截止日",{type:"date"})}
      ${f("party","Intended relying party","預定信賴方")}
      ${f("purpose","Intended use","預定用途")}
      ${f("preparer","Preparer","編製人")}
      ${field("policy",t("Review policy","審查政策"),d.policy,{choices:[[d.policy,d.policy]]})}
    </div>
    <button class="primary continue" id="start-evidence">${t("Review evidence","審查佐證")} ${icon("go")}</button>
  </form>
  <aside class="help"><div class="paper">
    <h3>${t("Continue a saved review","繼續先前的審查")}</h3>
    <p>${t("Open an exported JSON packet to verify its history and continue from the last version.","匯入已匯出的 JSON 資料包，核實歷程並接續最後版本。")}</p>
    ${fileInput("import",t("Open packet","開啟資料包"),".json")}</div>
    <div class="paper">${policy().replace("<details ","<details open ")}
    ${sampleLinks()}
    <p>${t("Use a permitted Scope 1 claim and the signed opinion or a located excerpt. Check your storage settings first.","請備妥獲准使用的範疇一聲明、簽署意見書或附出處的摘錄。使用前請確認儲存設定。")}</p></div>
  </aside></div>`;
}
function add(){
  const u=desk.upload;
  return `<div class="edit-layout"><form id="add" class="paper" autocomplete="off" novalidate>
    <h2>${t("Add a candidate document","新增候選文件")}</h2>
    <p>${t("Use a permitted excerpt or a local file. Each opinion is assessed separately.","請提供有權使用的摘錄或本機檔案。每份意見書分開評估。")}</p>
    <div class="grid">
      ${field("title",t("Document title","文件標題"),u.title)}
      ${field("version",t("Version or report ID","版次或報告編號"),u.version)}
      ${field("reference",t("URL or archive reference and location in the original","網址或檔案索引及原文位置"),u.reference,{full:true})}
      ${field("acquired",t("Acquired on","取得日"),u.acquired,{type:"date"})}
      ${field("known",t("Documented as available by","已有紀錄可取得之日"),u.known,{type:"date",required:false,hint:t("Leave blank if unknown. Retrieval does not prove earlier availability.","不確定請留白。取得文件無法證明先前即可取得。")})}
      <label class="full"><span>${t("Paste an excerpt","貼上摘錄")}</span>
       <textarea rows="7" maxlength="200000" name="text" spellcheck="false">${esc(u.text)}</textarea></label>
      <label class="full"><span>${t("Or choose PDF or UTF-8 text","或選取 PDF 或 UTF-8 純文字")}</span>
        <input type="file" id="document" accept=".pdf,.txt"><small>${t("Choose the file again after leaving this form.","離開此表單後須重新選取檔案。")}</small></label>
    </div>
    <button class="primary continue" id="extract">${t("Find fields and passages","尋找欄位及出處")} ${icon("go")}</button>
    </form>
    <aside class="help paper"><h3>${t("Check the source first","先核對來源")}</h3>
      <p>${t("Use text PDFs up to 12 MiB, 64 pages and 200,000 characters or UTF-8 text up to 200 KB. For scans, supply a permitted transcription with original page and section.","含文字的 PDF 上限為 12 MiB、64 頁及 20 萬字元。UTF-8 文字上限 200 KB。掃描檔請提供有權使用且註明頁碼章節的謄錄內容。")}</p>
      <p>${t("The extractor proposes fields. Only a reviewer can confirm them. Keep the original and its terms separately.","擷取工具提出建議欄位，須由審查人確認。請另存原件與條款。")}</p>
      <p>${t("To replace a document, withdraw the earlier candidate and add the new one. Review the replacement from scratch.","若要替換文件，請撤回先前文件並新增檔案，重新審查。")}</p></aside></div>`;
}

const mapped=["entity","population","terms"];
function requested(key){
  const target=draft().target;
  if(key==="entity")return target.scheme && target.identifier ? target.scheme+"#"+target.identifier:"";
  if(key==="population")return target.population || "";
  if(key==="terms")return target.party && target.purpose ? target.party+"|"+target.purpose:"";
  return "";
}
function blankRow(key,proposal){
  const row={status:"unresolved",note:"",value:"",page:1,line:1,end:1,...proposal};
  if(mapped.includes(key))row.mapping="";
  return row;
}
function mapping(key,row) {
  const target=requested(key);
  const choices=[["",t("Unresolved","待釐清")]];
  if(target)choices.push(["same",key==="terms"?t("Restriction covers this use","限制涵蓋本次用途"):t("Confirmed correspondence","確認對應")]);
  if(target && key!=="terms")choices.push(["different",t("Verified difference","已確認不符")]);
  if(key!=="terms")choices.push(["other",t("Specify another scope","另填已核實範圍")]);
  let picked=row.mapping?(row.mapping===target?"same":row.mapping==="!"+target?"different":"other"):"";
  if(picked==="other" && (row.mapping.startsWith("!") || key==="terms")){
    choices.push(["held",t("Retain previous scope","保留原對應範圍")]);
    picked="held";
  }
  return `<div class="correspondence">
      <span>${t("Requested","要求")} · ${esc(target)||t("Enter the claim first","請先填寫聲明")}</span>
      ${field("mapping",t("Reviewed correspondence","審查對應關係"),picked,{required:false,choices})}
      <div class="other" ${picked==="other"?"":"hidden"}>
        ${field("bound",key==="entity"?t("Verified namespace#identifier","已核實命名空間#識別碼"):t("Exact population covered","確認涵蓋母體"),picked==="other"?row.mapping:"",{required:false})}</div>
      ${picked==="held"?`<small>${esc(row.mapping)}</small>`:""}
    </div>`;
}
const formats={
  issued:"YYYY-MM-DD", period:"YYYY-MM-DD/YYYY-MM-DD", direct:"yes / no",
  amount:"0.000",metric:"Scope1", unit:"tCO2e / kgCO2e", terms:"restricted",
  procedure:"ISO 14064-3:2019",criteria:"ISO 14064-1:2018",level:"reasonable / limited"
};
function quote(source,row){
  return `<span class="linehead">${locator(row)}</span>
    <blockquote dir="auto">${esc(passage(source,row))||t("No text at this locator.","此位置無文字。")}</blockquote>`;
}
function editField(source,key,row,i){
  const doc=source.extraction;
  const proposed=doc.proposals[key];
  const action=(status,en,zh)=>`<button data-review="${status}" aria-pressed="${row?.status===status}">${t(en,zh)}</button>`;
  const basis=field("note",t("Reason for mapping or correction","對應或更正依據"),row.note,{required:false});
  return `<article class="entry" data-field="${key}" data-index="${i}" aria-label="${t(...fieldTitles[key])}">
    <div class="row"><h3>${t(...fieldTitles[key])}${i>0?" · "+(i+1):""}</h3>
      <strong class="review-state" aria-live="polite">${translate(row.status)}</strong></div>
    ${proposed && !i?`<p class="proposed">${t("Proposed","建議值")} · <b>${esc(proposed.value)}</b></p>`:
      `<p>${i?t("Additional reading","其他解讀"):t("No field proposed. Locate it manually or leave unresolved.","無建議值。請手動定位或保留未決。")}</p>`}
    <div class="excerpt">${row.value?quote(doc,row):""}</div>
    ${mapped.includes(key)?mapping(key,row)+basis:""}
    <div class="review-buttons">${proposed && !i?action("accepted","Accept proposal","採納建議"):""}
      ${action("rejected","Reject","駁回")}${action("unresolved","Leave open","保留未決")}</div>
    <details class="edit" ${!proposed||i||row.status==="corrected"?"open":""}>
      <summary>${t("Set value and passage","指定數值與出處")}</summary>
      ${field("value",t("Reviewed value","審查後的值"),row.value,{required:false,hint:formats[key]||""})}
      <div class="row coordinates">${["page","line","end"].map((k,j)=>
        field(k,t(...[["Page","頁"],["First line","起始行"],["Last line","結束行"]][j]),row[k],
          {type:"number",required:false,extra:'min="1"'})).join("")}</div>
      ${mapped.includes(key)?"":basis}
      <div class="row">${action("corrected",proposed&&!i?"Save correction":"Record with reason",proposed&&!i?"儲存更正":"記錄並附上依據")}
        ${!i?`<button class="text-btn" data-reading="${key}">${t("Add competing reading","新增相異解讀")}</button>`:""}</div>
    </details></article>`;
}
function evidence(){
  const c=current(), list=draft().candidates;
  const nav=`<div class="sources">${list.map((doc,i)=>`<button data-source="${i}" aria-pressed="${i===desk.sourceIndex}">
    ${i+1} · ${esc(doc.title)}${doc.withdrawn?" · "+translate("withdrawn"):""}</button>`).join("")}
    ${list.length&&list.length<12?`<button id="new-source">${icon("plus")} ${t("Add document","新增文件")}</button>`:""}</div>`;
  if(!c)return nav+add();
  const fields=Object.keys(fieldTitles).map(key=>{
    const readings=c.fields[key]?.length?c.fields[key]:[blankRow(key,c.extraction.proposals[key])];
    return readings.map((row,i)=>editField(c,key,row,i)).join("");
  }).join("");
  const retired=previous()?.candidates.find(s=>s.id===c.id)?.withdrawn;
  const withdraw=c.withdrawn?`<p class="alarm">${translate("withdrawn")} · ${esc(c.withdrawn)}</p>
    ${retired?"":`<button id="undo-withdraw">${t("Undo draft withdrawal","取消草稿撤回")}</button>`}`:
    `<div class="withdraw"><label>${t("Withdraw on","撤回日期")} <input type="date" id="withdraw" value="${esc(desk.withdrawal)}"></label>
      <button id="confirm-withdraw">${t("Withdraw document","撤回文件")}</button>
      <small>${t("This removes its support when reassessed. Keep earlier versions. Add replacements separately.","重新評估後不再採用此佐證。保留舊版，另行新增替代文件。")}</small></div>`;
  return nav+`<div class="review-head"><div><h2>${t("Review the proposed fields","審查建議欄位")}</h2>
    <p>${t("Only accepted fields or documented corrections enter the comparison. Check the source before recording each reading.",
      "僅採納或附依據的更正欄位會納入比較。請逐項確認來源。")}</p></div>
    <button class="primary" data-compare>${t("Compare","比對")} ${icon("go")}</button></div>
    <div class="editor-layout"><aside class="paper source-page"><span class="eyebrow">${icon("doc")} ${t("Source text","來源文字")} · ${esc(c.version)}</span>
      <h3>${esc(c.title)}</h3>
      <p>${linkReference(c.reference)}</p>
      <details id="source-dates"><summary>${t("Acquisition and availability","取得與可取得日期")}</summary>
      <fieldset ${c.withdrawn?"disabled":""}>
        ${field("acquired",t("Acquired on","取得日"),c.acquired,{type:"date"})}
        ${field("known",t("Documented as available by","已有紀錄可取得之日"),c.known,{type:"date",required:false,hint:t("Unknown dates must stay blank. State the basis for changes in your revision note.","未知日期留白。請在修訂原因中說明變更依據。")})}
      </fieldset></details>
      <div class="row"><label>${t("Page","頁碼")} <select id="page-number">${c.extraction.pages.map((p,i)=>`<option>${i+1}</option>`).join("")}</select></label>
        <span class="mono">SHA-256 ${short(c.extraction.sha256)}</span></div>
      <pre id="source-lines" tabindex="0" aria-label="${t("Extracted lines","擷取行次")}">${lines(1)}</pre>
      ${withdraw}
      ${previous()?.candidates.some(s=>s.id===c.id)?"":`<button class="text-btn" id="discard-source">${t("Discard unassessed source","捨棄未評估文件")}</button>`}
    </aside>
    <div><fieldset ${c.withdrawn?"disabled":""}><legend class="sr">${t("Evidence fields","佐證欄位")}</legend>
     ${fields}
     <label class="convert"><input type="checkbox" id="convert" ${c.conversion?"checked":""}>
      ${t("I reviewed the conversion of 1 tonne to 1,000 kg CO₂e if units differ.","若單位不同，我已審核 1 公噸等於 1,000 公斤 CO₂e 的換算。")}</label></fieldset>
     <button class="primary continue" data-compare>${t("Compare evidence","比對佐證")} ${icon("go")}</button></div></div>`;
}
function lines(page){
  return esc(current().extraction.pages[page-1].split("\n").map((line,i)=>`${i+1}  ${line}`).join("\n"));
}
function prepare(){
  const docs=draft().candidates;
  return `<div class="paper preflight"><h2>${t("Ready to compare?","準備開始比對？")}</h2>
    <p>${t("Each document stands alone. Unresolved fields stay visible. Every run preserves a new version.","逐份比對，未決欄位維持可見。每次執行皆保留新版本。")}</p>
    ${claimCard(draft().target)}
    ${docs.map((c,i)=>{
      const active=Object.keys(fieldTitles).filter(k=>c.fields[k]?.some(r=>["accepted","corrected"].includes(r.status)));
      return `<div class="check-source"><button data-source="${i}">${i+1} · ${esc(c.title)}</button>
      <p>${c.withdrawn?translate("withdrawn"):t("Accepted or corrected fields","已採納或更正欄位")+" · "+active.length}</p></div>`;
    }).join("") || `<p>${t("Add a document in Evidence.","請先至「佐證」新增文件。")}</p>`}
    ${policy()}
    <label>${desk.packet?t("Why revise this review?","本次修訂原因"):t("Review note (optional)","審查備註（選填）")}
      <input id="reason" maxlength="2000" value="${esc(draft().reason)}"></label>
    <button class="primary continue" id="assess" ${docs.length?"":"disabled"}>${t("Run comparison","執行比對")} ${icon("go")}</button></div>`;
}
export function redraw(){
  const chooser = $("#all-reviews") || document.createElement("a");
  chooser.id = "all-reviews";
  chooser.href = "reviews/" + t("", "zh-Hant.html");
  chooser.textContent = t("All reviews", "所有審查");
  $("#research nav").prepend(chooser);
  if(recovery){
    work.innerHTML=`<p>${t("If the server is unavailable, retry first. Erasing removes the only browser copy.","若伺服器無法使用，請先重試。清除將移除唯一的瀏覽器副本。")}</p>
      <button id="retry">${t("Retry","重試")}</button> ${database?`<button id="clear-corrupt">${t("Erase local review","清除此筆本機審查")}</button>`:""}`;
    if(database)$("#clear-corrupt").onclick=replaceDesk;
    error(recovery);
    return;
  }
  tools();
  if(desk.view==="records"){
    showPacket(desk.packet,!desk.assessed);
    return;
  }
  work.innerHTML=desk.view==="claim"?claim():desk.view==="evidence"?evidence():prepare();
  if($("#document") && pendingFile){
    const transfer=new DataTransfer();
    transfer.items.add(pendingFile);
    $("#document").files=transfer.files;
  }
}
function navigate(view){
  error();
  desk.view=view;
  redraw();
  save();
  const anchor=work.querySelector("h2");
  anchor.tabIndex=-1;
  focus(anchor);
  $("#tools").scrollIntoView({block:"start"});
}
function edit(){
  desk.assessed=false;
  save();
}
function fromPacket(packet,retainUpload=false){
  const latest=packet.versions.at(-1);
  if(!retainUpload)pendingFile=undefined;
  const upload=retainUpload?desk.upload:{};
  desk={...empty(),upload,packet,sourceIndex:0,view:"records",draft:structuredClone(latest.draft),receipt:latest.result.inputXbrl,assessed:true};
  draft().reason="";
  navigate("records");
}
function firstMissing(form){
  return [...form.elements].find(item=>item.required && !item.disabled && !item.value.trim());
}
function requireValues(form){
  const missing=firstMissing(form);
  if(missing){
    error(t("Complete the required field · ","請填寫必要欄位 · ")+missing.labels[0].querySelector("span").textContent);
    missing.focus();
    return false;
  }
  return true;
}
async function importFile(input){
  const file=input.files[0];
  input.value="";
  if(!file)return;
  if(file.size>24000000)throw ["Choose a smaller packet.","請選擇較小的資料包。"];
  if(input.id==="assertion" && file.size>145000)throw ["Supply a single WSE xBRL-JSON assertion up to 145 KB.","請使用 145 KB 以內的單一 WSE xBRL-JSON 聲明。"];
  const data=bytesOf(new Uint8Array(await file.arrayBuffer()));
  if(input.id==="import"){
    const packet=await openPacket(data);
    if((stamp || unsaved || dirty) && !confirm(t("Replace the entire local draft and history? Export anything you need first.","要取代本機草稿與歷史紀錄嗎？請先匯出需保留的資料。")))return;
    fromPacket(packet);
  } else {
    const {fields,receipt}=await api("assertion",{data});
    if(identity.some(k=>k!=="metric"&&draft().target[k]) && !confirm(t("Replace imported fields? Existing evidence remains bound to its original scope.","取代匯入欄位嗎？既有佐證仍連結原先範圍。")))return;
    Object.assign(draft().target,fields);
    draft().xbrl=data;
    desk.receipt=receipt;
    edit();
    redraw();
  }
}
async function extract(){
  const {text,...meta}=desk.upload;
  const file=$("#document").files[0];
  if((file && text?.trim()) || (!file && !text?.trim()))throw ["Choose either one file or a pasted excerpt.","請選擇一份檔案或貼上一段摘錄。"];
  if(file && (!/\.(txt|pdf)$/i.test(file.name) || file.size>12*1024*1024))throw sourceError;
  const kind=file && /\.pdf$/i.test(file.name)?"pdf":"text";
  const data=bytesOf(file?new Uint8Array(await file.arrayBuffer()):encoder.encode(text));
  const extraction=await api("extract",{kind,data});
  const candidates=draft().candidates;
  let n=1;
  while(candidates.some(c=>c.id==="c"+n))n++;
  const fields={};
  for(const [k,v] of Object.entries(extraction.proposals))fields[k]=[blankRow(k,v)];
  candidates.push({id:"c"+n,...meta,known:meta.known||"",fields,extraction,conversion:false,withdrawn:""});
  desk.sourceIndex=candidates.length-1;
  desk.upload={};
  pendingFile=undefined;
  desk.assessed=false;
  navigate("evidence");
}

function rowOf(article){
  const key=article.dataset.field;
  const index=Number(article.dataset.index);
  const doc=current();
  if(!doc.fields[key]?.length)doc.fields[key]=[blankRow(key,doc.extraction.proposals[key])];
  return doc.fields[key][index];
}
function revise(article,target){
  const key=article.dataset.field, row=rowOf(article);
  row.status="unresolved";
  article.querySelector(".review-state").textContent=translate(row.status);
  article.querySelectorAll("[data-review]").forEach(el=>el.setAttribute("aria-pressed",el.dataset.review==="unresolved"));
  if(target.name==="mapping"){
    const choice=target.value;
    article.querySelector(".other").hidden=choice!=="other";
    if(choice!=="held")row.mapping=choice==="other"?article.querySelector("[name=bound]").value:
      choice==="same"?requested(key):choice==="different"?"!"+requested(key):"";
  }
  else if(target.name==="bound")row.mapping=target.value;
  else if(["page","line","end"].includes(target.name)){
    row[target.name]=Number(target.value);
  }else row[target.name]=target.value;
  if(["value","page","line","end"].includes(target.name))
    article.querySelector(".excerpt").innerHTML=row.value?quote(current().extraction,row):"";
  edit();
}
function review(article,status){
  const key=article.dataset.field, row=rowOf(article),doc=current().extraction;
  const proposed=doc.proposals[key];
  if(status==="accepted" && Object.keys(proposed).some(k=>row[k]!==proposed[k])){
    error(t("The value or passage changed. Save a correction with your reason.","數值或出處已變更。請說明原因並儲存更正。"));
    return;
  }
  if(status==="corrected" || status==="accepted"){
    const max=doc.pages[row.page-1]?.split("\n").length;
    if(!row.value.trim() || ![row.page,row.line,row.end].every(Number.isInteger) ||
       !max || row.line<1 || row.line>row.end || row.end>max || !passage(doc,row).trim()){
      error(t("Choose a value and a nonblank passage with valid page and line numbers.","請填寫數值並以有效頁碼與行號指定非空白段落。"));
      return;
    }
    if((status==="corrected" || row.mapping) && !row.note.trim()){
      error(t("Enter your reason for this correction or mapping.","請說明更正或對應依據。"));
      focus(article.querySelector("[name=note]"));
      return;
    }
    if(article.querySelector("[name=mapping]")?.value==="other" && (!row.mapping.trim() || row.mapping.startsWith("!"))){
      error(t("Enter the verified identity or population.","請填寫確認過的身分或母體。"));
      return;
    }
  }
  if(status==="unresolved" || status==="rejected"){
    for(const key of ["page","line","end"])if(!Number.isInteger(row[key]))row[key]=1;
  }
  row.status=status;
  article.querySelector(".review-state").textContent=translate(status);
  article.querySelectorAll("[data-review]").forEach(el=>el.setAttribute("aria-pressed",el.dataset.review===status));
  article.querySelector(".excerpt").innerHTML=row.value?quote(doc,row):"";
  edit();
}
function chooseSource(index){
  desk.sourceIndex=index;
  desk.withdrawal="";
  navigate("evidence");
}
function replaceDesk(){
  if(!confirm(t("Erase this browser’s draft and history? Exported files will remain.","清除此瀏覽器的草稿與歷史紀錄嗎？已匯出檔案將保留。")))return;
  run(async()=>{
    await save(true);
    if(!dirty){
      desk=empty();
      pendingFile=recovery=undefined;
      redraw();
    }
  });
}
function withdraw(){
  if(!desk.withdrawal || desk.withdrawal>draft().target.cutoff){
    error(t("Choose a withdrawal date no later than the cutoff.","請填寫不晚於截止日的撤回日期。"));
    return;
  }
  if(!confirm(t("Withdraw this evidence from the next comparison? Earlier assessments stay intact.",
    "下次比對時撤回這份佐證嗎？先前評估會保留。")))return;
  current().withdrawn=desk.withdrawal;
  desk.withdrawal="";
  edit();
  redraw();
}
work.addEventListener("input",e=>{
  const el=e.target;
  if(el.type==="file" || el.id==="page-number")return;
  error();
  if(el.id==="reason")draft().reason=el.value;
  else if(el.id==="withdraw"){desk.withdrawal=el.value;save();return;}
  else if(el.id==="convert")current().conversion=el.checked;
  else if(el.closest("#source-dates"))current()[el.name]=el.value;
  else if(el.closest("[data-field]"))return revise(el.closest("[data-field]"),el);
  else if(el.form?.id==="target" && required.includes(el.name))draft().target[el.name]=el.value;
  else if(el.form?.id==="add"){desk.upload[el.name]=el.value; save();return;}
  else return;
  edit();
});
work.addEventListener("change",e=>{
  if(e.target.id==="document")pendingFile=e.target.files[0];
  if(["assertion","import"].includes(e.target.id))
    run(()=>importFile(e.target),t("Validating file…","正在驗證檔案…"));
  if(e.target.id==="page-number")$("#source-lines").textContent=lines(Number(e.target.value));
});
work.addEventListener("submit",e=>{
  e.preventDefault();
  if(!requireValues(e.target))return;
  if(e.target.id==="target")navigate("evidence");
  else if(e.target.id==="add")run(extract,t("Locating passages…","正在定位出處…"));
});
work.addEventListener("click",e=>{
  const btn=e.target.closest("button");
  if(!btn || btn.disabled)return;
  const data=btn.dataset;
  if(data.review){error();review(btn.closest("[data-field]"),data.review);}
  else if(data.reading){
    const key=data.reading;
    const article=btn.closest("[data-field]");
    rowOf(article);
    const rows=current().fields[key];
    if(rows.length>=8){error(t("Up to eight readings per field.","每個欄位最多八種解讀。"));return;}
    rows.push(blankRow(key));
    edit();
    redraw();
    focus($(`[data-field="${key}"][data-index="${rows.length-1}"] [name=value]`));
  }
  else if("compare" in data)navigate("compare");
  else if("source" in data)chooseSource(Number(data.source));
  else if(btn.id==="new-source")chooseSource(-1);
  else if(btn.id==="discard-source" && confirm(t("Discard this unassessed source and all its fields?","捨棄這份未評估的文件及其所有欄位嗎？"))){
    draft().candidates.splice(desk.sourceIndex,1);
    desk.assessed=false;
    chooseSource(draft().candidates.length?0:-1);
  }
  else if(btn.id==="confirm-withdraw")withdraw();
  else if(btn.id==="undo-withdraw"){
    current().withdrawn="";
    edit();
    redraw();
  }
  else if(btn.id==="detach"){
    draft().xbrl=null;
    desk.receipt=null;
    edit();
    redraw();
  }
  else if(btn.id==="assess"){
    if(desk.packet && !draft().reason.trim()){
      error(t("Explain your revision before reassessing.","重新評估前，請說明修訂原因。"));return;
    }
    if(required.some(key=>!draft().target[key]?.trim())){
      error(t("Return to Claim to complete the required fields.","請回到「聲明」填寫所有必要欄位。"));return;
    }
    if((pendingFile || Object.values(desk.upload).some(Boolean)) &&
       !confirm(t("The unfinished document will stay in your draft, outside this comparison. Continue?","尚未完成的文件會留在草稿中，本次不納入比對。是否繼續？")))return;
    run(async()=>fromPacket(await api("assess",{draft:draft(),packet:desk.packet}),true),t("Evaluating reviewed fields…","正在比對已審欄位…"));
  }
});
$("#tools").addEventListener("click",e=>{
  const id=e.target.closest("button")?.id;
  if(id==="erase")replaceDesk();
  else if(Object.hasOwn(headings,id))navigate(id);
});
export async function startLocal(){
  try{await resume();}
  catch(e){
    recovery=!database?["Browser storage unavailable. Enable IndexedDB or reopen in a private workspace with storage enabled.",
      "無法存取瀏覽器儲存空間。請啟用 IndexedDB，或在允許儲存的私人工作環境重新開啟。"]:Array.isArray(e)?e:saveError;
  }
  redraw();
}
