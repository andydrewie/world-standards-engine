"use strict";
// The builder serializes whole Lean decisions with the exact brief and Arelle receipt.
// This reader chooses a snapshot. It never ranks, tests thresholds, or resolves evidence.
const $ = id => document.getElementById(id);
const family = {
  equipment:["Equipment & software","設備與軟體"], supplier:["Supply & process","供應與製程"],
  reporting:["Reporting & assurance","報導與確信"], investment:["Investment & transactions","投資與交易"],
  cyber:["Cyber & outsourcing","資安與委外"], operations:["Sector operations","產業營運"]
};
const statusLabels = {
  "ready-within-assessed-scope":["Ready in scope","範圍內可行","good"],
  "blocked-under-assessed-rules":["Blocked","受阻","stop"],
  "review-required":["Review required","待複核","warn"], conditional:["Conditional","有條件可行","cond"],
  yes:["Supported","支持","good"],no:["Adverse","不支持","cond"],conflict:["Conflict","矛盾","warn"],
  unknown:["Unknown","未知","warn"],satisfied:["Met","符合","good"],blocked:["Blocked","受阻","stop"],
  "not-applicable":["Out of scope","不適用",""],"condition-unmet":["Unmet","待補","cond"],
  unresolved:["Unresolved","未釐清","warn"]
};
const challenges = {
  none:["Use dated evidence","採用當日證據"], missing:["Remove control record","移除控制紀錄"],
  conflict:["Competing control records","相互矛盾的控制紀錄"], "wrong-entity":["Control · other issuer","控制 · 其他發行人"],
  "wrong-period":["Control · other date","控制 · 其他日期"],"wrong-scope":["Control · other scope","控制 · 其他範圍"],
  yes:["Stipulate positive evidence","假設控制證據支持"],no:["Stipulate negative evidence","假設控制證據不支持"],
  "public-missing":["Remove public values","移除公開數據"],"public-conflict":["Contradict public values","假設公開數據矛盾"],
  "public-entity":["Figures · other issuer","數據 · 其他發行人"],"public-period":["Figures · other period","數據 · 其他期間"],
  "public-scope":["Figures · other boundary","數據 · 不同邊界"]
};
const signs = {gt:">",ge:"≥",lt:"<",le:"≤",eq:"="};
let locale = Number(new URLSearchParams(location.search).get("lang")==="zh-Hant"), catalog, current, archive, generation=0;
let index = 0, override = "none", urls = [];
const t = (en,zh) => locale ? zh : en;
const l = pair => pair[locale];
const esc = v => String(v).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const txt = p => esc(l(p));
const badge = k => '<span class="badge '+statusLabels[k][2]+'">'+txt(statusLabels[k])+'</span>';
const option = (key,pair) => '<option value="'+esc(key)+'">'+txt(pair)+'</option>';
const repo = "https://github.com/andydrewie/world-standards-engine";
function translate(){
  document.documentElement.lang = t("en","zh-Hant");
  $("lang").textContent=t("繁體中文","English");
  document.querySelector(".skip").textContent=t("Skip to assessment","跳至評估結果");
  $("catalogTitle").textContent=t("Find a decision","尋找決策案例");
  $("coverage").textContent=t("Coverage","涵蓋範圍");
  $("search").placeholder=t("Find an issuer or decision","搜尋公司、代號或決策");
  $("search").setAttribute("aria-label",$("search").placeholder);
  $("family").setAttribute("aria-label",t("Decision family","決策類別"));
  $("foot").textContent=t("Research scenarios only. Issuer disclosures do not establish consent, site readiness or authority to act.",
      "僅供情境研究。發行人公開資訊無法證實同意、廠區就緒或行動授權。");
  $("credit").textContent=t("Selected fields and WSE mappings","選取欄位與 WSE 對應資料");
  const filter=$("family").value;
  $("family").innerHTML=option("",["All decision types","全部決策類別"])+Object.entries(family).map(([key,pair])=>option(key,pair)).join("");
  $("family").value=family[filter]?filter:"";
  browse($("library").classList.contains("open"));
  library();
}
function browse(open){
  $("library").classList.toggle("open", open);
  $("browse").setAttribute("aria-expanded", String(open));
  $("browse").textContent=open?t("Close library","關閉案例庫"):t("Browse all decisions","瀏覽所有決策");
}
function library(){
  const q=$("search").value.trim().toLowerCase();
  const rows=catalog.items.filter(row=>(!$("family").value || row.family===$("family").value) &&
    [row.code,...row.name,...row.title,...row.sector,...family[row.family]].join(" ").toLowerCase().includes(q));
  const groups=new Map();
  for(const row of rows){
    if(!groups.has(row.code))groups.set(row.code,[]);
    groups.get(row.code).push(row);
  }
  $("counts").textContent=t(groups.size+" companies · "+rows.length+" decisions",groups.size+" 家企業 · "+rows.length+" 項決策");
  $("list").innerHTML=Array.from(groups,([code,pairs])=>'<div class="group"><div class="pickRow"><span>'+
    txt(pairs[0].name)+'</span><span class="ticker">'+esc(code)+'</span></div>'+
    pairs.map(row=>'<button class="pick" data-package="'+esc(row.id)+'" aria-current="'+(row.id===current?.id)+'">'+txt(row.title)+'</button>').join("")+"</div>").join("") ||
    '<p class="empty">'+t("No matching decisions. Try a ticker or clear the filters.","查無案例，請輸入代號或清除篩選條件。")+'</p>';
}
function trace(s,f,ev,n,findings) {
  const label = s.mode==="trigger" ? t("Control trigger","控制啟動條件") : t("Required comparison","必要比較");
  const fit=ev.fit==="matched" && ev.scaled!==null;
  const calc = fit ? esc(ev.scaled)+" "+esc(signs[s.op])+" "+esc(s.threshold) : t("Comparison unavailable","無法比較");
  const exposed = s.mode==="trigger" ? badge(ev.state) : badge(findings.get("public-"+n).evaluation);
  return '<article class="screen"><div class="between"><h3>'+txt(s.label)+'</h3>'+exposed+'</div>'+
    '<div class="metric">'+calc+'</div><p class="minor">'+label+' · '+esc(f.unit)+' · '+esc(f.period)+'</p>'+
    '<p>'+txt(s.reason)+'</p><details class="trace"><summary>'+t("Inspect source & calculation","查看來源與計算")+'</summary>'+
    '<p><a target="_blank" rel="noopener" href="'+esc(f.url)+'">'+esc(f.source)+'</a> · '+esc(f.version)+' · '+esc(f.asOf)+'</p>'+
    '<p>'+esc(f.locator)+'</p><p>'+esc(f.field)+' · '+esc(locale?f.boundaryZh:f.scope)+'</p>'+
    '<p>'+t("Published baseline","原始公開值")+' <b>'+esc(f.value)+' '+esc(f.unit)+'</b> × '+esc(s.scale??"1")+' · '+
    t("Rule threshold","門檻")+' '+esc(signs[s.op])+" "+esc(s.threshold)+'</p><p>'+t("Fit","比對")+' · '+esc(ev.fit)+' · '+txt(statusLabels[ev.state])+
    '</p><p class="minor">'+esc(f.rights)+'</p><p><code>SHA-256 '+esc(f.sha256)+'</code></p></details></article>';
}
function releaseURLs(){for(const u of urls)URL.revokeObjectURL(u);urls=[];}
function download(id, data, mime, filename){
  const url=URL.createObjectURL(new Blob([data],{type:mime}));
  urls.push(url);
  $(id).href=url;
  $(id).download=filename;
}
function render(){
  if(!archive)return;
  const day=catalog.dates[index], packet=archive[day][override], r=packet.result;
  const d=r.case.decision,org=r.case.organization;
  if(r.request.knowledge!==day||r.request.challenge!==override||d.id!==current.id)throw Error("Record identity");
  const alts=new Map(r.alternatives.map(a=>[a.id,a]));
  const findings = new Map(alts.get("proposal").findings.map(f=>[f.ruleId,f]));
  const control = findings.get("control");
  const proof = r.execution;
  const note = catalog.reviewNotes?.[d.id];
  const advisory = note ? '<div role="note" class="take review-note"><b>'+t("Source clarification","來源補充說明")+'</b><p>'+
    txt(note)+'</p><a href="'+repo+'/blob/240cd51b70cf3981affcafab408d5216684d5550/cases/tw20/research/'+esc(org.code)+'.md">'+
    t("Review the source note","查看研究紀錄")+'</a></div>' : "";
  const steps = [["Initial review","初次評估"],["New evidence","更新證據"],["Withdrawal","撤回證據"]];
  const titles = catalog.dates.map((date,i)=>{
    const view=archive[date][override].result;
    return '<button class="step" data-date="'+date+'" aria-pressed="'+(i===index)+'"><span class="mono">'+
      t(date.slice(-2)+" Dec 2026","12 月 "+date.slice(-2)+" 日")+'</span><b>'+txt(steps[i])+'</b>'+badge(view.status)+'</button>';
  }).join("");
  const changed=index>0 && override==="none";
  const prior = changed ? archive[catalog.dates[index-1]].none.result.control.state : null;
  const controlNote = changed ? t("Previous record","前次紀錄")+' · '+txt(statusLabels[prior])+' &nbsp; / &nbsp; '+t("Now","目前")+' · '+txt(statusLabels[r.control.state]) :
      txt(challenges[override])+' · '+txt(statusLabels[r.control.state]);
  const title=txt(d.title);
  document.title=l(d.title)+" · "+org.name+" · WSE";
  const ok=r.recommendation.eligibleIds.includes("proposal");
  releaseURLs();
  $("app").innerHTML=
   '<section class="hero"><div class="eyebrow">'+txt(current.name)+' &nbsp; / &nbsp; '+esc(org.code)+' &nbsp; · &nbsp; '+txt(family[d.family])+'</div>'+
   '<h1>'+title+'</h1><div class="line">'+badge(r.status)+'<span>'+t("Simulation · 15 Jan 2027","模擬行動日 · 2027 年 1 月 15 日")+'</span></div></section>'+
   '<section class="box"><div class="between"><h2>'+t("Does the decision still hold?","原本的判斷還成立嗎？")+'</h2><span class="minor">'+t("Choose a date to compare the evidence","選擇日期，比對當時的佐證")+'</span></div>'+
   '<div class="results">'+titles+'</div><div class="side"><label for="challenge">'+t("What if a record changes?","如果佐證有變動呢？")+'</label>'+
   '<select id="challenge">'+catalog.challenges.map(k=>option(k,challenges[k])).join("")+'</select></div>'+
   (override!=="none"?'<p class="take">'+t("This hypothetical change applies to all three dates. Select “Use dated evidence” to return to the original records.","此假設變動套用於三個日期。選擇「採用當日證據」可回到原始紀錄。")+'</p>':'')+'</section>'+
   '<section class="pair"><article class="box"><div class="eyebrow">'+t("Proposed action","擬議行動")+'</div><h3>'+txt(d.proposal)+'</h3>'+
   '<p>'+t("Required evidence","必要證據")+' · '+txt(d.control)+'</p><p>'+badge(control.evaluation)+'</p>'+
   '<p class="minor">'+controlNote+'</p></article>'+
   '<article class="box"><div class="eyebrow">'+t("Alternative","備選方案")+'</div><h3>'+txt(d.fallback)+'</h3>'+
   '<p>'+badge(alts.get("fallback").status)+'</p><p>'+ (ok ?
     t("Both choices meet these checks. Choosing between them requires a preference or cost policy.","兩方案均符合所列條件，仍需依偏好或成本政策取捨。"):
     t("Only the alternative passes these checks. It leaves the commitment open.","只有備選方案通過這些查核，可暫緩承諾。"))+'</p></article></section>'+
   '<section class="box record"><h2>'+t("Public evidence","公開證據")+'</h2>'+
   '<p class="scope">'+esc(org.nameZh)+' · '+esc(org.businessId)+'</p><p>'+txt(d.scope)+'</p>'+
   '<p class="minor">'+t("The figures are public. The comparisons are research assumptions.","數據取自公開資料，比較條件為研究假設。")+'</p>'+
   d.screens.map((s,n)=>trace(s,r.case.observations[n],r.tests[n],n+1,findings)).join("")+'</section>'+
   '<section class="box record"><h2>'+t("Decision basis","判斷依據")+'</h2><p>'+txt(d.authority)+'</p><p>'+txt(d.interpretation)+'</p>'+advisory+
   '<div class="take"><p><b>'+txt(d.owner)+'</b> · '+t("Next step if evidence is missing","若缺少佐證，下一步")+'</p><p>'+txt(d.next)+'</p></div>'+
   '<p><b>'+t("Assumptions","假設")+'</b> · '+txt(d.assumptions)+'</p><p><b>'+t("Outside this review","評估範圍外")+'</b> · '+txt(d.limit)+'</p>'+
   '<details class="basis"><summary>'+t("Rule, evaluator and verification","規則、判定與驗證")+'</summary>'+
   '<p><code>'+esc(control.interpretationId)+' · '+esc(control.reason)+' · '+esc(r.control.fit)+'</code></p>'+
   '<p>'+t("Lean evaluates eligibility on the supplied facts. Source interpretation, evidence authenticity and numeric mapping require separate checks.","Lean 依輸入判斷資格。來源判讀、證據真實性及數值對應須另行查核。")+'</p>'+
   '<p><a href="'+repo+'/blob/240cd51b70cf3981affcafab408d5216684d5550/cases/tw20/issuers/'+esc(org.code)+'.json">'+t("Decision file","決策檔案")+'</a> · '+
   '<a href="'+repo+'/blob/240cd51b70cf3981affcafab408d5216684d5550/engine/Wse/ChangeTargets.lean">'+t("Proof statements","證明命題")+'</a></p>'+
   '<p><code>Lean SHA-256 '+esc(proof.binarySha256)+'</code></p><p><code>Input SHA-256 '+esc(proof.inputSha256)+'</code></p></details></section>'+
   '<section class="box record"><h2>'+t("Decision record","決策紀錄")+'</h2>'+
   '<p class="minor">'+t("These precomputed Lean results are frozen for review. The WSE xBRL-JSON reports the assessment, separate from the issuer’s filings.","此為供核對的 Lean 預先計算結果。WSE xBRL-JSON 記載評估結果，與公司申報資料分開。")+'</p>'+
   '<p><code>'+esc(r.decisionId)+'</code></p><div class="download"><a id="brief">'+t("Download brief","下載摘要")+'</a>'+
   '<a id="record">JSON</a><a id="xbrl">xBRL-JSON · ZIP</a></div></section>';
  $("challenge").value=override;
  const suffix= d.id+"-"+day+"-"+override;
  download("record",JSON.stringify(r,null,2)+"\n","application/json",suffix+".json");
  download("brief",packet[document.documentElement.lang],"text/markdown;charset=utf-8",suffix+"-"+document.documentElement.lang+".md");
  download("xbrl",Uint8Array.from(atob(packet.xbrl), c=>c.charCodeAt(0)),"application/zip",suffix+".zip");
  Object.assign($("app").dataset,{decision:r.decisionId,package:d.id,status:r.status});
  $("app").setAttribute("aria-busy","false");
}
async function select(id){
  const token=++generation;
  const row=catalog.items.find(item=>item.id===id);
  current=row; archive=null; index=0; override="none"; releaseURLs();
  const area=$("app");
  for(const key of ["decision","package","status"])delete area.dataset[key];
  area.setAttribute("aria-busy","true");
  area.textContent=t("Loading verified record…","載入核實紀錄中…");
  library();
  try{
    if(!row)throw Error("Unknown package");
    const response=await fetch(row.path);
    if(!response.ok)throw Error("Unavailable");
    const raw=await response.arrayBuffer();
    const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw)),n=>n.toString(16).padStart(2,"0")).join("");
    if(hash!==row.sha256)throw Error("Integrity");
    const stream=new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"));
    const views=await new Response(stream).json();
    if(token!==generation)return;
    archive=views; render();
  }catch{
    if(token!==generation)return;
    archive=null;
    area.setAttribute("aria-busy","false");
    area.innerHTML='<section role="alert" class="box">'+t("Unable to verify this record. No decision is available.","無法核對此紀錄，目前無法提供決策。")+' <a href="./?lang='+t("en","zh-Hant")+'">'+t("Reload library","重新載入")+'</a></section>';
  }
}
$("browse").onclick=()=>{const open=!$("library").classList.contains("open");browse(open);if(open){$("search").focus();$("library").scrollIntoView();}};
$("list").onclick=e=>{
  const button=e.target.closest(".pick");
  if(!button)return;
  const id=button.dataset.package;
  history.pushState(null,"","#"+id);
  browse(false);select(id);
  window.scrollTo({top:0});
};
$("app").onclick=e=>{
  const step=e.target.closest(".step");
  if(!step)return;
  index=catalog.dates.indexOf(step.dataset.date);render();
  document.querySelector(".step[aria-pressed=true]").focus({preventScroll:true});
};
$("app").onchange=e=>{
  if(e.target.id==="challenge"){override=e.target.value;render();$("challenge").focus({preventScroll:true});}
};
$("search").oninput=()=>{if(catalog)library();};
$("family").onchange=()=>{if(catalog)library();};
$("lang").onclick=()=>{if(catalog){locale=1-locale;translate();render();}};
function route(){if(catalog && location.hash!=="#workspace")select(location.hash.slice(1)||catalog.items[0].id);}
window.addEventListener("hashchange",route);
document.documentElement.lang=t("en","zh-Hant");
Promise.resolve().then(()=>published.json("index.json")).then(data=>{
  catalog=data;translate();
  if(location.hash==="#workspace")select(catalog.items[0].id);else route();
}).catch(()=>{
  $("app").setAttribute("role","alert");
  $("app").textContent=t("Could not verify the decision index. Reload to retry.","無法核對決策索引，請重新載入。");
});
