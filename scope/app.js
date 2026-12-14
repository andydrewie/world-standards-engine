// The reader presents existing packets. Only the loopback editor can request an evaluation.
export const $ = s => document.querySelector(s);
export const esc = value => String(value ?? "").replaceAll("&","&amp;")
  .replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const mode = document.body.dataset;
const local = mode.mode === "local";
const embedded = $("#portable");
const site = local || embedded ? "https://andydrewie.github.io/world-standards-engine/" : "../";
let offline;
const repo = "https://github.com/andydrewie/world-standards-engine/blob/";
const params = new URLSearchParams(location.search);
let chinese = params.get("lang") === "zh-Hant";
export const t = (en, zh) => chinese ? zh : en;
const pair = words => esc(words[Number(chinese)]);
export const lang = () => t("en","zh-Hant");
let editor, packet, files, selected, candidateId, facetId, bilingualError, busy = false, draftChanged = false;

const symbols = {
  yes:"M4 11l5 5L19 6", no:"M6 6l12 12M6 18L18 6", unknown:"M8 8a4 4 0 1 1 6 3q-2 1-2 3M12 18v.2",
  conflict:"M4 8h15l-4-4M20 16H5l4 4", down:"M5 9l7 7 7-7", go:"M3 12h17m-7-7 7 7-7 7",
  save:"M4 15v5h16v-5M12 3v12m-5-5 5 5 5-5", plus:"M12 4v16M4 12h16",
  doc:"M5 3h10l4 4v14H5zM14 3v5h5M9 12h6M9 16h4", withdrawn:"M4 12h16",
  active:"M7 18H5a4 4 0 0 1-1-8 8 8 0 0 1 16 2 3 3 0 0 1-1 6h-2M9 16l3 3 3-3M12 12v7",
  local:"M5 4h14v12H5zM2 20h20", reader:"M3 4q6-1 9 2 3-3 9-2v15q-6-1-9 2-3-3-9-2zM12 6v15"
};
export function icon(name){
  const key = ({match:"yes",mismatch:"no"})[name] || name;
  return `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${symbols[key] || symbols.unknown}"/></svg>`;
}
export const fieldTitles = {
  issued:["Issue date","出具日期"], provider:["Verification provider","查證機構"],entity:["Reporting entity","報導個體"],
  population:["Reporting population","報導母體"], metric:["Metric","指標"], amount:["Amount","數量"],unit:["Unit","單位"],
  period:["Reporting period","報導期間"],direct:["Direct verification","直接查證"],procedure:["Verification procedure","查證程序"],
  criteria:["Inventory criteria","盤查準則"],level:["Assurance level","確信程度"],terms:["Terms of use","使用條款"]
};
const keys = {"document-available":"issued","direct-verification":"direct",issuer:"entity",boundary:"population","inventory-criteria":"criteria"};
const labels = {...fieldTitles,issued:["Document available","文件可取得"],reliance:["Reliance","信賴權限"],candidate:["Document","文件"]};
export const label = key => labels[keys[key] || key] ? pair(labels[keys[key] || key]) : esc(key);
const states = {
  match:["Technical match","技術條件吻合"], mismatch:["Technical mismatch","技術條件不符"],
  yes:["Match","吻合"], no:["Mismatch","不符"], conflict:["Conflicting evidence","證據衝突"],
  unknown:["Unresolved","待釐清"], unresolved:["Unresolved","待釐清"], withdrawn:["Withdrawn","已撤回"],
  restricted:["Restricted","受限"], accepted:["Accepted","已採納"], corrected:["Corrected","已更正"], rejected:["Rejected","已駁回"],
  limited:["Limited","有限確信"], reasonable:["Reasonable","合理確信"], Scope1:["Scope 1","範疇一"]
};
export const translate = key => Object.hasOwn(states,key) ? pair(states[key]) : esc(key);
export const short = hash => esc(hash?.slice(0,12));
export function external(href,text){
  return `<a target="_blank" rel="noopener noreferrer" href="${esc(href)}">${esc(text)} ↗</a>`;
}
export const number = s => esc(s).replace(/^(\d+)/, m => m.replace(/\B(?=(\d{3})+(?!\d))/g, ","));
export function passage(source, row){
  return source.pages[row.page-1]?.split("\n").slice(row.line-1, row.end).join("\n") || "";
}
export function locator(row){
  return `${t("Page","頁")} ${esc(row.page)} · ${t("Line","行")} ${esc(row.line)}${row.end !== row.line ? "–"+esc(row.end) : ""}`;
}
export function focus(node) {
  if(!node || node===document.body)return;
  if(node.closest("[inert]")){
    requestAnimationFrame(()=>{if(node.isConnected)focus(node);});
    return;
  }
  node.focus({preventScroll:true});
  if(node.getBoundingClientRect().top<5 || node.getBoundingClientRect().bottom>innerHeight)node.scrollIntoView({block:"center"});
}
export function error(message){
  const box = $("#notice");
  bilingualError = Array.isArray(message) ? message : null;
  box.hidden = !message;
  box.textContent = Array.isArray(message) ? t(...message) : message || "";
  if(message) focus(box);
}
export const digest = async raw => [...new Uint8Array(await crypto.subtle.digest("SHA-256",raw))]
  .map(n=>n.toString(16).padStart(2,"0")).join("");
export async function run(task, text=t("Working…","處理中…")){
  if(busy)return;
  busy = true;
  error();
  const previous = document.activeElement;
  for(const node of [$("#tools"), $("#work"), $("#intro"), $("#lang")])node.inert=true;
  $("#activity").textContent = text;
  let failure;
  try {await task();}
  catch(e){failure = Array.isArray(e) ? e : [ "Could not open this record. Keep your files, reload the page and try again.", "無法開啟此紀錄。請保留檔案並重新載入網頁後再試。" ];}
  finally{
    busy = false;
    $("#activity").textContent="";
    for(const node of [$("#tools"), $("#work"), $("#intro"), $("#lang")])node.inert=false;
    if(previous?.isConnected) focus(previous);
    if(failure)error(failure);
  }
}
function routeLegacy(){
  if(!local && !embedded && /^#(?:\d{4}-[\w-]+|workspace)$/.test(location.hash)){
    location.replace("../portfolio/"+location.search+location.hash);
    return true;
  }
  return false;
}
function chrome(){
  document.documentElement.lang=lang();
  const title=local?t("Scope 1 evidence review","範疇一排放佐證審查"):
    t("Does the Scope 1 opinion cover every site?","範疇一查證意見涵蓋所有廠址嗎？");
  document.title = title+" · World Standards Engine";
  $("#skip").textContent = t("Skip to review","前往審查");
  $("#lang").textContent = t("繁體中文","English");
  $("#lang").lang = t("zh-Hant","en");
  $("#mode").innerHTML = icon(mode.mode)+(local?t("Local workspace","本機工作區"):
    embedded?t("Prepared example · offline","預先評估範例 · 離線"):t("Prepared example","預先評估範例"));
  const query=chinese?"?lang=zh-Hant":"";
  const links=[
    ["prepare/","Can we start production?","可以開始投產嗎？"],
    ["board/","What must the committee decide?","委員會須審議哪些事項？"],
    ["replay/","What was public at the time?","當時有哪些公開資料？"],
    ["replay/#power","Can power use grow as emissions fall?","用電增加，排放能下降嗎？"],
    ["replay/#dividends","Do distributions reconcile?","股利分派金額一致嗎？"],
    [local || embedded?"#2330-tool-review":"portfolio/","Which requirements apply? · Taiwan 20","哪些要求適用？ · 臺灣 20 家企業"]
  ];
  $("#research").innerHTML=`<summary>${t("Other cases","其他案例")} ${icon("down")}</summary>
    <nav>${links.map(([path,en,zh])=>external(site+path.replace(/(#.*)?$/,query+"$1"),t(en,zh))).join("")}</nav>`;
  $("#intro").innerHTML=`<div><h1>${title}</h1><p>${local ?
    t("Compare an assertion with reviewed passages and prepare a brief.","核對聲明與文件段落，製作審查摘要。"):
    t("The tonnes match. Add one site and the answer changes. Compare two documents here, or review your own evidence locally.","排放量相同，多一處廠址就會改變結論。在此比對兩份文件，或在本機審查自己的佐證。")}</p></div>
    ${local?"":`<details class="launch"><summary>${t("Use my documents locally","在本機審查文件")} ${icon("go")}</summary>
    <div><strong>${t("Start on your computer","在自己的電腦上啟動")}</strong>
    <p>${t("In the reviewed checkout run","進入已審查的專案目錄並執行")} <code>./scripts/review</code></p>
    <p>${t("Bring a permitted document and the exact claim. New input stays local.","備妥有權使用的文件與待查聲明。輸入資料留在本機。")}</p>
    ${external(repo+(mode.build || "main")+"/docs/SCOPE.md",t("Setup & privacy","安裝與隱私"))}<br>
    ${sampleLinks()}</div></details>`}`;
  $("#footer").innerHTML=`<div>${t("Research comparison only. No authorization to publish or rely.","僅供研究比對。未授權發布或信賴。")}</div>
    <div>${external(repo+(mode.build || "main")+"/docs/SCOPE.md", t("Method and limits","方法與限制"))}
    ${!local?" · "+t("Assessment as of 2026-12-12 · Packet","評估基準日 2026-12-12 · 資料包")+" <code>"+short(mode.digest)+"</code>":""}
    ${mode.build ? " · "+t("Build","版本")+" <code>"+short(mode.build)+"</code>" : ""}</div>`;
}
export function sampleLinks(){
  const href=name=>offline?offline.samples[name]:"./"+name;
  return `<p>${t("Fictional training files","虛構練習檔案")}<br>
    <a href="${href("example.json")}" download="example.json">WSE xBRL-JSON</a> · <a href="${href("line4.txt")}" download="line4.txt">${t("Text excerpt","文字摘錄")} ↓</a></p>`;
}
export function policy(){
  return `<details id="policy" class="policy"><summary>${t("Comparison policy","比對政策")} · scope1-fit/1</summary>
    <p>${t("Compare direct verification of Scope 1 with ISO 14064-1:2018 inventory criteria and the ISO 14064-3:2019 procedure. The assurance level must match exactly.","直接查證範疇一聲明，指定盤查準則為 ISO 14064-1:2018，查證程序為 ISO 14064-3:2019。確信程度必須完全相同。")}</p>
    <p>${t("Review each document separately. Check availability, entity, metric, amount, unit, period and reporting population. Compare exact decimals. Convert units only with explicit review.","逐份查核文件的可取得性、報導個體、指標、數量、單位、期間與報導母體。比對精確小數，只有經審查才可換算單位。")}</p>
    <p>${t("Lean evaluates the modeled rules on reviewed inputs. WSE cannot establish authenticity, quantity truth, complete ISO conformance, legal acceptance, engagement completeness or rights of reliance.","Lean 依審查後的輸入執行模型規則。WSE 無法證實文件真偽、數量真實性、完整 ISO 符合性、法規認可、合約完整性或信賴權限。")}</p></details>`;
}

function rows(values){
  return `<dl class="facts">${values.map(([name,value])=>`<div><dt>${name}</dt><dd>${value || "—"}</dd></div>`).join("")}</dl>`;
}
export function claimCard(target){
  return `<div class="claim-card">
    <div><span class="eyebrow">${t("Reported Scope 1","申報範疇一排放量")}</span>
      <div class="amount">${number(target.amount)} <span>${esc(target.unit).replace("CO2","CO₂")}</span></div>
      <strong>${esc(target.name)}</strong></div>
    <div><span class="eyebrow">${t("Requested population","要求的報導母體")}</span><p>${esc(target.population)}</p>
      <span>${esc(target.start)} — ${esc(target.end)}</span></div>
    <div><span class="eyebrow">${t("Requested level","要求的確信程度")}</span><p>${translate(target.level)}</p>
      <span>${t("Cutoff","資料截止日")} · ${esc(target.cutoff)}</span></div></div>`;
}
function fullClaim(draft){
  const q = draft.target;
  return `<details class="meta"><summary>${t("Identity, preparer and intended use","身分、編製人與用途")}</summary>
    ${rows([[t("Legal identity","法人識別"),esc(q.scheme+"#"+q.identifier)],[t("Preparer","編製人"),esc(q.preparer)],
    [t("Intended party","預定信賴方"),esc(q.party)],[t("Purpose","用途"),esc(q.purpose)],
    [t("Input","輸入"),draft.xbrl?t("Validated WSE xBRL-JSON","已驗證的 WSE xBRL-JSON"):t("Declared assertion","指定的聲明")]])}</details>`;
}
function revisions(){
  const stories = [["Add one site","增列一處廠址"],["Correct to Annex A","改為附錄 A"],["Withdraw opinion","撤回意見"]];
  return `<section class="versions" aria-label="${t("Review history","審查歷程")}">${packet.versions.map(({n,draft},i)=>
    `<button data-revision="${n}" aria-pressed="${n===selected}">
      <span>${String(n).padStart(2,"0")}</span>${local ? esc(draft.target.cutoff):pair(stories[i])}</button>`).join("")}</section>`;
}
export function linkReference(text){
  const [url,...parts]=text.split(" · ");
  if(!/^https?:\/\/\S+$/.test(url))return esc(text);
  return [external(url,url),...parts.map(esc)].join(" · ");
}
function receipt(source){
  const x = source.extraction;
  const reference=linkReference(source.reference);
  return `<details class="receipt"><summary>${t("Source and provenance","來源與出處")}</summary>
    ${rows([[t("Reference","來源索引"),reference],[t("Version","版本"),esc(source.version)],
      [t("Acquired","取得日期"),esc(source.acquired)],[t("Known by","確認可取得日期"),esc(source.known)],
      [t("Withdrawal","撤回日期"),esc(source.withdrawn)],
      [t("Method","方法"),esc(x.method)],["SHA-256",esc(x.sha256)],
      [t("Text SHA-256","文字 SHA-256"),esc(x.textSha256)]])}
    <p>${t("Saved passages and hashes document this review. Checking the original again requires independently obtaining the permitted source.","本次審查保留段落與雜湊值。要重新查核原始文件，須另行取得有權使用的來源。")}</p></details>`;
}
function sourceLines(source, field){
  const entries = (source.fields[field] || []).filter(row=>row.value);
  const proposed = source.extraction.proposals[field];
  return `<div class="lines">
    ${entries.length ? entries.map(row=>`<div class="reading"><div class="linehead">
      <span>${locator(row)}</span>${translate(row.status)}</div>
      <blockquote dir="auto">${esc(passage(source.extraction,row)) || t("Passage unavailable","無可用段落")}</blockquote>
      <p>${t("Recorded value","記錄值")} · <b>${esc(row.value)||"—"}</b></p>
      ${row.mapping && ["accepted","corrected"].includes(row.status)? `<p>${t("Reviewed mapping","已審對應")} · ${row.mapping.startsWith("!")?
        t("Confirmed different from ","確認不符 ")+esc(row.mapping.slice(1)):
        row.mapping===row.value?t("As stated","同文件所載"):esc(row.mapping)}</p>`:""}
      ${row.note?`<p>${esc(row.note)}</p>`:""}</div>`).join("") : `<p class="subtle">${t("No reviewed passage for this question.","此問題沒有已審查的段落。")}</p>`}
    ${proposed?`<details><summary>${t("Original extraction","原始擷取結果")}</summary><p>${esc(proposed.value)} · ${locator(proposed)}</p>
      <p class="mono">${esc(passage(source.extraction,proposed))}</p></details>`:""}</div>`;
}
function fieldValue(id,value){
  if(id==="direct-verification"){
    if(value==="yes")return t("Yes","是");
    if(value==="no")return t("No","否");
  }
  return (id==="level" || id==="metric"?translate(value):esc(value))||"—";
}
function inspection(candidate,source){
  const f = candidate.facets.find(f=>f.id===facetId);
  return `<article class="sheet" id="inspection" tabindex="-1" aria-labelledby="inspection-title">
    <div class="sheet-label"><span class="eyebrow">${icon("doc")} ${t("Evidence trace","證據追溯")}</span>
      <span>${esc(source.version)}</span></div>
    <p class="doc-title">${esc(source.title)}</p>
    <h3 id="inspection-title">${label(f.id)}</h3>
    <div class="pair"><div><span>${t("Requested","要求")}</span><p>${fieldValue(f.id,f.expected)}</p></div>
     <div><span>${t("Evidence","佐證")}</span><p>${fieldValue(f.id,f.observed)}</p></div></div>
    ${source.extraction.pages[0].startsWith("WSE public summary")?`<small>${t("Lines refer to a WSE summary. See provenance for the original PDF and page.","行號依 WSE 摘要標示，原 PDF 與頁碼見「來源與出處」。")}</small>`:""}
    ${sourceLines(source,keys[f.id] || f.id)}
    <p class="why ${esc(f.state)}">${icon(f.state)}<b>${pair(f.why)}</b></p>
    <p class="next"><strong>${t("Next step","下一步")}</strong> ${pair(f.next)}</p>
    ${receipt(source)}
    <details><summary>${t("Verifier and reliance terms","查證機構與信賴條款")}</summary>
      <h4>${label("provider")}</h4>${sourceLines(source,"provider")}<h4>${label("terms")}</h4>${sourceLines(source,"terms")}</details>
    <button class="text-btn back" id="back">${t("Back to comparisons","返回比對項目")}</button></article>`;
}
function changed(version){
  const changes=version.result.changes;
  if(version.n===1)return "";
  const ids = version.draft.candidates.map(c=>c.id);
  return `<details class="delta" ${changes.length<4?"open":""}><summary>${t("What changed","變更說明")} · ${version.n-1} → ${version.n}
    ${changes.length>=4?" · "+changes.length+" "+t("affected findings","項受影響判定"):""}</summary>
    <p>${esc(version.draft.reason)}</p>
    ${changes.length?`<ul>${changes.map(x=>`<li><b>${t("Document","文件")} ${ids.indexOf(x.id)+1} · ${label(x.facet)}</b>
      ${translate(x.before) || "—"} → ${translate(x.after) || "—"}<div>${pair(x.why)}</div></li>`).join("")}</ul>`:
      `<p>${t("No finding changed.","判定未改變。")}</p>`}</details>`;
}
function comparison(version) {
  const {draft,result}=version;
  const candidate = result.candidates.find(c=>c.id===candidateId);
  const source=draft.candidates.find(s=>s.id===candidate.id);
  const focusField=candidate.facets.find(f=>f.state==="no") || candidate.facets.find(f=>f.state==="conflict") ||
    candidate.facets.find(f=>f.state==="unknown") || candidate.facets.find(f=>f.id==="boundary");
  facetId ||= focusField.id;
  const technical=candidate.technical;
  return `<section aria-labelledby="compare-title">
    <div class="split-head"><h2 id="compare-title">${t("Compare the evidence","比對佐證")}</h2>
    <span>${t("One opinion at a time","逐份查核意見")}</span></div>
    <div class="documents">${result.candidates.map((doc,i)=>
      `<button data-candidate="${esc(doc.id)}" aria-pressed="${doc.id===candidateId}">
      <span class="eyebrow">${t("Document","文件")} ${String(i+1).padStart(2,"0")} · <strong class="${esc(doc.technical)}">${translate(doc.technical)}</strong></span>
      <span>${local?"":(i?t("Report assurance","報告書確信"):t("Direct opinion","直接查證意見"))+" · "}${esc(draft.candidates.find(c=>c.id===doc.id).title)}</span></button>`).join("")}</div>
    <div class="matrix">
      <div class="report">
        <h3 class="outcome ${esc(technical)}">${icon(technical)}${translate(technical)}</h3>
        <p>${technical==="match"?t("The reviewed fields support this exact claim under the selected policy.","依指定政策，已審查欄位支持這筆特定聲明。"):
          technical==="withdrawn"?t("This document no longer supports the request. Obtain current evidence.","此文件已不再支持本項請求。請取得最新佐證。"):pair(focusField.why)}</p>
        <div class="terms"><strong>${t("Reliance","信賴權限")} · ${translate(candidate.reliance)}</strong>
          ${candidate.reliance==="restricted"?t("Review the stated restriction before any use.","使用前請審查所載限制。"):
          t("Ask the engagement owner to confirm rights for this use.","請案件負責人確認此用途的權限。")}</div>
        <div class="checks">${candidate.facets.map(f=>`<button data-facet="${esc(f.id)}" class="${esc(f.state)}"
          aria-controls="inspection" aria-pressed="${facetId===f.id}">
          ${icon(f.state)}<span>${label(f.id)}</span><b>${translate(f.state)}</b>${icon("go")}</button>`).join("")}</div>
      </div>${inspection(candidate,source)}
    </div></section>`;
}
function download(label,id,format){
  return `<button id="${id}" data-format="${format}">${icon("save")} ${label}</button>`;
}
function story(){
  const guides=[
    ["Annex A omits the extra site. Obtain evidence for it or narrow the claim to the listed sites.","附錄 A 未列入新增的廠址。請補齊該廠址的佐證，或將聲明限於附錄所列範圍。"],
    ["The claim now matches Annex A. Check whether the intended user may rely on the opinion.","聲明範圍已與附錄 A 一致。仍須確認預定使用者能否依據這份意見採取行動。"],
    ["The direct opinion was withdrawn in this simulation. The report assurance does not cover direct verification of this claim.","本次模擬撤回了直接查證意見。報告書確信未涵蓋這筆聲明的直接查證。"]
  ];
  const cutoff=packet.versions[selected-1].result.cutoff;
  const sameDay=packet.versions.length>1 && packet.versions.every(v=>v.result.cutoff===cutoff);
  const timing=sameDay?t("All versions use the same cutoff. To date a correction, obtain the original notice and its receipt time.",
    "各版本採用相同的資料截止日。要確認何時得知更正，須查閱原始通知與收件時間。"):"";
  return `<p class="guide" role="status">${pair(guides[selected-1])}</p>
    <p class="basis"><strong>${t("Evidence through ","資料截止日 ")}${esc(cutoff)}</strong> ${timing}
      ${sameDay && !local ? `<a href="${site}receipt/${t("","?lang=zh-Hant")}">${t("Compare a separate example with a meeting time","另看模擬案例，核對開會與收件時間")} →</a>` : ""}</p>`;
}
function renderResult(active){
  const version=packet.versions[selected-1];
  const {draft,result,hash}=version;
  if(!result.candidates.some(c=>c.id===candidateId)) candidateId=result.candidates[0].id;
  $("#work").innerHTML=`${!local ? `<div class="stage-caption"><strong>${t("Compare revisions","比較版本")}</strong>
    <span>${t("TSMC · Public evidence with simulated scope changes and withdrawal","台積電 · 公開佐證，範圍調整與撤回為模擬情境")}</span></div>`:""}
    ${draftChanged?`<p class="alarm">${t("Saved results only. Your draft changes have not been evaluated.","此處顯示已存結果。目前草稿變更尚未評估。")}</p>`:""}
    ${revisions()}${claimCard(draft.target)}${local?"":story()}
    ${selected!==packet.versions.length && local ? `<p class="alarm">${t("Earlier record. Edits always start from the latest version.","目前為歷史紀錄。編輯一律從最新版本開始。")}</p>`:""}
    ${changed(version)}
    <div class="extras">${fullClaim(draft)}${policy()}</div>
    ${comparison(version)}
    <section class="outputs"><h2>${t("Download this review","下載本次審查")} · ${selected}</h2>
    <div class="row">${download(t("Review brief","審查摘要"),"brief",lang())}
    ${download(t("Packet · JSON","審查資料包 · JSON"),"packet","json")}
    ${download(t("WSE XBRL · ZIP","WSE XBRL · ZIP"),"xbrl","zip")}</div>
    <p>${t("Downloads include reviewed data. Check rights before sharing. The WSE projection is not an issuer filing.","下載檔含審查資料，分享前須確認權限。WSE 轉換結果並非發行人申報檔。")}</p>
    <details><summary>${t("Review identity and build","審查識別與建置版本")}</summary>
    ${rows([[t("Policy","政策"),esc(draft.policy)],[t("Model","模型"),esc(packet.model)],
      [t("Interpretation","解讀"),linkReference(result.interpretation)],[t("Bundle SHA-256","規則包 SHA-256"),esc(result.bundleSha256)],
      [t("Rule semantics","規則語意"),esc(result.build.ruleSemantics)],[t("Knowledge cutoff","資料截止日"),esc(result.cutoff)],
      [t("Revision hash","版本雜湊值"),esc(hash)],[t("Lean evaluator","Lean 評估程式"),esc(result.build.binarySha256)],
      [t("Evaluator input","評估輸入"),esc(result.build.inputSha256)]])}</details></section>`;
  if(active)focus($(active));
}
export function showPacket(doc,changed) {
  draftChanged=changed;
  if(doc!==packet){
    packet=doc;
    selected=doc.versions.length;
    candidateId=facetId=null;
  }
  renderResult();
}
async function checked(name,hash){
  let bytes;
  if(offline)bytes=Uint8Array.from(atob(offline.files[name]),c=>c.charCodeAt(0));
  else {
    const response=await fetch("./"+name,{cache:"no-store"});
    if(!response.ok)throw Error(name);
    bytes=await response.arrayBuffer();
  }
  if(!hash || await digest(bytes)!==hash)throw [ "The published files do not match. Reload to get one complete version.", "發布檔案版本不符。請重新載入完整版本。" ];
  return bytes;
}
async function exportFile(format){
  const name=selected+({en:"-en.txt","zh-Hant":"-zh-Hant.txt",json:".json",zip:".zip"})[format];
  const data=local?await editor.exportBytes(packet,selected,format):await checked(name,files[name]);
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([data],{type:"application/octet-stream"}));
  a.download="scope-review-"+name;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),60000);
}
$("#work").addEventListener("click",e=>{
  const el=e.target.closest("button");
  if(!el || busy)return;
  const data=el.dataset;
  if(data.revision){
    selected=Number(data.revision);
    facetId=null;
    renderResult(`[data-revision="${selected}"]`);
  } else if(data.candidate){
    candidateId=data.candidate;
    facetId=null;
    renderResult(`[data-candidate="${CSS.escape(candidateId)}"]`);
  } else if(data.facet){
    facetId=data.facet;
    const v=packet.versions[selected-1];
    $("#inspection").outerHTML=inspection(v.result.candidates.find(c=>c.id===candidateId),v.draft.candidates.find(c=>c.id===candidateId));
    document.querySelectorAll("[data-facet]").forEach(btn=>btn.setAttribute("aria-pressed",btn===el));
    if(innerWidth<810) focus($("#inspection"));
  } else if(el.id==="back")focus($('[data-facet][aria-pressed="true"]'));
  else if(data.format)run(()=>exportFile(data.format),t("Preparing download…","正在準備下載…"));
  else if(el.id==="retry")location.reload();
});
$("#lang").onclick=()=>{
  chinese=!chinese;
  params.set("lang",lang());
  if(!embedded)history.replaceState(null,"","?"+params+location.hash);
  error(bilingualError);
  chrome();
  if($("#retry"))$("#retry").textContent=t("Retry","重試");
  if(local)editor?.redraw();
  else if(packet)renderResult();
};
document.addEventListener("keydown",e=>{
  if(e.key==="Escape")for(const d of document.querySelectorAll("#research[open],.launch[open]")){
    d.open=false;
    focus(d.querySelector("summary"));
  }
});
document.addEventListener("click",e=>{
  for(const d of document.querySelectorAll("#research[open],.launch[open]")) if(!d.contains(e.target)) d.open=false;
});
async function start(){
  if(embedded){
    offline=JSON.parse(embedded.textContent);
    for(const name of ["example.json","line4.txt"]){
      const data=await checked(name,offline.samples[name]);
      offline.samples[name]=URL.createObjectURL(new Blob([data],{type:"application/octet-stream"}));
    }
  }
  chrome();
  if(local){
    editor = await import("./editor.js");
    await editor.startLocal();
  } else {
    const entry=JSON.parse(new TextDecoder().decode(await checked("review.json",mode.digest)));
    if(entry.sourceCommit!==mode.build)throw ["Mixed site versions. Reload for one complete build.","網站版本不一致。請重新載入完整版本。"];
    files=entry.files;
    packet=entry.packet;
    selected=1;
    renderResult();
  }
}
window.addEventListener("hashchange",routeLegacy);
if(!routeLegacy())run(async()=>{
  try{await start();}
  catch(e){
    $("#work").innerHTML=`<button id="retry">${t("Retry","重試")}</button>`;
    throw e;
  }
},t("Loading review…","正在開啟審查…"));
