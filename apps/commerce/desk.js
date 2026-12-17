(()=>{
"use strict";
const $ = sel => document.querySelector(sel);
const root = document.documentElement, isLocal = root.dataset.edition==="local";
const token = document.querySelector('meta[name="review-token"]').content;
const art = JSON.parse($("#illustrations").textContent);
const hasSite=root.dataset.site==="yes";
let book, catalog, lang=root.lang==="zh-Hant"?"zh":"en", generation=0;
const tr=(a,b)=>lang==="zh"?b:a;
const local=obj=>obj?.[lang]||"";
const e=val=>String(val??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const state={
   section:"brief", histTab:"review", day:"2025-04-09", desk:"exporter", mode:"A",
   sector:"", pair:"", claim:"", lane:"", status:"", party:"", evidence:"", timeline:"", recordCap:10, edgeCap:12,
   fileType:"review", price:"offset", graphMode:"edges", issuerName:"", nameCap:6, batch:"shared", sequence:"gap", role:"alert", case:"changed-user", fileTab:"review", caseGroup:"export", checkGroup:"priority",
   batchMode:"joint",pendingCase:"shared",payoff:"routine",
   wireCase:"minute-after", wireTime:"12:01", inspectTime:"2026-11-16T21:15:11Z",
   financeType:"linked", draw:"partial", service:"idle-right", poolMode:"service", continuation:"withdrawn", objection:"removed", principal:"missing", leaseAsOf:"2026-11-05", leaseStart:"2029-10-31", leaseEnd:"2029-10-31", leaseRisk:"",
   joint:"overlap", scene:"receipt", simDate:"2025-06-07", simDesk:"exporter", simTab:"conditions",
   notice:"sent", dayN:"2026-12-15", deskN:"distributor", trace:"aligned", art:"h20",
   base:"A",against:"D",duration:"0", q:""
};
const user={packet:null,compared:null,prior:null,draft:null,draftError:"",texts:["Pay USD 35,000 to affiliate ACCOUNT-9."],
   adjusted:null,review:null,dirty:false,form:null,raw:null,finance:null,financeText:null,financeDirty:false};
const ledger=new Map();
let nref=0;
function ref(kind,data){
  const id="d"+(++nref);
  ledger.set(id,{kind,data});
  return id;
}
function textFile(name,data,type="application/json"){
  const link=document.createElement("a");
  const url=URL.createObjectURL(new Blob([data],{type}));
  link.href=url; link.download=name;
  document.body.append(link); link.click(); link.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
}
const btn=(cmd,caption,cls="btn",value="",attr="")=>`<button type="button" data-act="${cmd}" data-val="${e(value)}" class="${cls}" ${attr}>${e(caption)}</button>`;
const go=(label,where,cls="textlink")=>btn("go",label+" →",cls,where);
const kicker=s=>`<div class="kicker">${e(s)}</div>`;
const head=(cap,title,desc)=>`<div class="head">${kicker(cap)}<h1>${e(title)}</h1>${desc?`<p class="read">${e(desc)}</p>`:""}</div>`;
const subhead=(title,body="",rule=false)=>`<div class="section-head ${rule?"rule":""}"><h2>${e(title)}</h2>${body?`<p>${e(body)}</p>`:""}</div>`;
const metric=(label,n,s="")=>`<div class="metric"><div class="small">${e(label)}</div><strong>${e(n)}</strong>${s?`<div class="small">${e(s)}</div>`:""}</div>`;
const dl=pairs=>`<dl class="field">${pairs.map(([k,v])=>`<dt>${e(k)}</dt><dd>${e(v??"—")}</dd>`).join("")}</dl>`;
const mark=s=>`<span class="tag">${e(s)}</span>`;
const listText=ar=>ar?.length?ar.join(tr(", ","、")):"—";
const code=t=>`<code>${e(t)}</code>`;
const paragraph=s=>`<p>${e(s)}</p>`;
const note=(msg,warn=false)=>`<div class="notice ${warn?"warn":""}">${e(msg)}</div>`;
const expandable=(title,content,pill="",open=false)=>`<details ${open?"open":""}><summary><span>${e(title)}</span>${pill}</summary><div class="inside flow">${content}</div></details>`;
const jsonBox=(label,data)=>`<details data-json="${ref("json",data)}"><summary>${e(label)}</summary><div class="inside"><pre tabindex="0" aria-label="JSON"></pre></div></details>`;
const download=(name,data,caption=tr("Save JSON","儲存 JSON"))=>btn("save",caption,"textlink",ref(name,data));
const sect=(s)=>({
  brief:tr("Brief","決策摘要"), history:tr("NVIDIA","歷史回放"), review:tr("Transaction","交易覆核"),
  finance:tr("Financing","融資審查"), trial:tr("Evidence","證據實驗"), atlas:tr("Atlas","圖解集")
})[s];
const fields=(list,val)=>list.map(([k,title])=>`<option value="${e(k)}" ${String(k)===String(val)?"selected":""}>${e(title)}</option>`).join("");
// Keep the platform picker for keyboard and touch. Reflect its current value in
// a wrapping text box as native selects truncate the most consequential words.
const select=(key,title,list,extra="",value=state[key])=>{
 const actual=list.find(([k])=>String(k)===String(value))||list[0];
 return `<label class="${extra}">${e(title)}<span class="choice"><span class="chosen" aria-hidden="true">${e(actual?.[1])}</span>
 <select aria-label="${e(title)}" id="${key}" data-select="${key}">${fields(list,value)}</select></span></label>`;
};
const tabs=(key,options)=>`<div class="subnav">${options.map(([v,t])=>btn("set",t,"",key+"!"+v,`aria-pressed="${state[key]===v}"`)).join("")}</div>`;
const shortcuts=(key,options)=>`<div class="chips">${options.map(([v,t])=>btn("set",t,"itemlink",key+"!"+v,`aria-pressed="${state[key]===v}"`)).join("")}</div>`;
const gloss=(key,items)=>local(items.find(i=>i.id===state[key]));
const options=items=>items.map(i=>[i.id,local(i)]);
const byName=items=>Object.entries(items).map(([id,val])=>[id,local(val)]);
const dateList=(a,b)=>{const ar=[]; for(let t=Date.parse(a);t<=Date.parse(b);t+=86400000){const d=new Date(t).toISOString().slice(0,10);ar.push([d,d]);}return ar;};
const money=amount=>{
 if(amount==null)return tr("Unknown","未確定");
 const value=BigInt(amount), positive=value>=0n?value:-value;
 const cents=Number(positive%100n);
 return (value<0n?"−":"")+"US$"+(positive/100n).toLocaleString("en-US")+(cents?"."+String(cents).padStart(2,"0"):"");
};
const color=key=>["block","conflict","hold-proposal"].includes(key)?"hold":["open","seek-evidence","reassess"].includes(key)?"ask":["supported","human-review"].includes(key)?"ok":"na";
const status=key=>({
 "hold-proposal":tr("Hold this proposal","暫停提案"),"seek-evidence":tr("Obtain evidence","補取證據"),
 "human-review":tr("Refer for a decision","交由授權人員決定"),reassess:tr("Reassess","重新評估"),
 open:tr("Open","待查"),block:tr("Stop","停止"),conflict:tr("Conflict","矛盾"),
 supported:tr("Supported","有佐證"),outside:tr("Outside this check","範圍外"),unknown:tr("Unknown","未知"),
 missing:tr("Missing","欠缺"),pending:tr("Pending","待確認"),private:tr("Restricted","受限"),
 current:tr("Current","現行"),expired:tr("Expired","已到期"),withdrawn:tr("Withdrawn","已撤回"),
 documented:tr("Documented","有公開紀錄"),allegation:tr("Allegation","指控"),hypothetical:tr("Assumption","假設"),
 plausible:tr("Plausible","待驗證"),review:tr("Review","覆核"),withheld:tr("Withheld","未揭露"),
})[key]||key||"—";
const tag=key=>`<span class="tag ${color(key)}">${e(status(key))}</span>`;
const outcome=(key,cap,message)=>`<div class="paint ${color(key)}"><div class="small">${e(cap)}</div><h2>${e(status(key))}</h2><p>${e(message)}</p></div>`;
const advisory=()=>tr("An authorized person decides separately. No payment, shipment or approval is issued.","須由獲授權人員另行決定。系統不付款、不出貨，也不核准。");
const sourceLink=(s,name)=>{
  if(!s||!/^https:\/\/[^\/\s"'\\]+(\/|$)/i.test(s))return e(name);
  return `<a target="_blank" rel="noopener noreferrer" href="${e(s)}">${e(name)} ↗</a>`;
};

async function loadBook(){
 const t=$("#archive").textContent.trim();
 if(!t||!window.DecompressionStream)throw Error(tr("Open the offline edition in a current browser with gzip support.","請使用支援 gzip 的新版瀏覽器開啟離線版。"));
 const body=Uint8Array.from(atob(t),c=>c.charCodeAt(0));
 const stream=new Blob([body]).stream().pipeThrough(new DecompressionStream("gzip"));
 book=await new Response(stream).json();
 if(book.version!=="review-edition/1")throw Error("Unknown edition");
 $("#archive").textContent="";
}
function restore(key){
 const v=book.rows[key];
 if(Array.isArray(v))return v.map(restore);
 if(v && typeof v==="object")return Object.fromEntries(Object.entries(v).map(([k,t])=>[k,restore(t)]));
 return v;
}
async function api(op,args={}){
 if(!isLocal){
   const s=JSON.stringify([op,Object.fromEntries(Object.keys(args).sort().map(k=>[k,args[k]]))]);
   if(!Object.hasOwn(book.index,s))throw Error(tr("This combination is not in the offline edition.","離線版未收錄此組合。"));
   return restore(book.index[s]);
 }
 const resp=await fetch("/review",{method:"POST",headers:{"Content-Type":"application/json","X-WSE-Review":token},
   body:JSON.stringify({op,args}),cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer",redirect:"error"});
 const answer=await resp.json();
 if(!resp.ok)throw Error(answer.error||tr("Input refused","拒絕此輸入"));
 return answer;
}

const logo=`<svg width="55" height="30" aria-hidden="true" viewBox="0 0 65 33"><path fill="#fff3d8" d="M0 2h12l9 20L30 2h9L26 31H15z"/><path fill="#e4b56b" d="M32 12h11l3.5 8L55 2h10L51 31H40z"/></svg>`;
function chrome(){
 root.lang=lang==="zh"?"zh-Hant":"en";
 document.title=sect(state.section)+" · World Standards Engine";
 $("#mast").innerHTML=`<div class="wrap"><button class="brand" data-act="go" data-val="brief">${logo}<span>World Standards Engine</span></button>
 <span class="edition">${isLocal?tr("Local evaluation","本機評估"):tr("Saved results","預存結果")} · ${tr("17 Dec 2026","2026 年 12 月 17 日")}</span>
 ${btn("language",tr("繁體中文","English"),"language","","lang="+(lang==="zh"?"en":"zh-Hant"))}</div>`;
 $("#nav").setAttribute("aria-label",tr("Review sections","覆核章節"));
 $("#nav").innerHTML=["brief","history","review","finance","trial","atlas"].map(k=>btn("go",sect(k),"",k,state.section===k?'aria-current="page"':"")).join("");
 $("#foot").innerHTML=`<div><strong>World Standards Engine</strong>${tr("Private research edition · 17 December 2026","內部研究版｜2026 年 12 月 17 日")}${hasSite?`<br><a href="${tr("../","../?lang=zh-Hant")}">${tr("All decisions","所有決策")}</a>`:""}</div>
 <p>${isLocal?tr("Local review. Use fictional files only. Edits stay in this tab and the local evaluation process.","本機覆核，僅使用虛構檔案。編輯內容只在此分頁及本機評估程序處理。"):tr("Saved evaluations. Select an example to inspect its record. Custom files require the local evaluator.","預存評估結果。選取案例可查看紀錄，自訂檔案須使用本機評估器。")} ${advisory()}</p>`;
}
function illustration(key,caption=""){
 const src=art.images[key+"-"+lang+".svg"], mobile=art.images[key+"-"+lang+"-small.svg"];
 return `<figure class="figure" data-plate="${key}"><picture><source media="(max-width:760px)" srcset="${mobile.src}"><img alt="${e(src.desc)}" src="${src.src}"></picture>
 ${caption?`<figcaption>${e(caption)}</figcaption>`:""}</figure>`;
}
function atlas(){
 const key=state.art,pos=art.plates.indexOf(key),title=art.images[key+"-"+lang+".svg"].title;
 const move=(id,label)=>btn("set",label,"textlink","art!"+art.plates[id]);
 const isResearch=["memory","philosophy"].includes(key);
 return head(tr("Visual atlas","圖解集"),tr("Follow one relationship.","看懂關鍵關係"),
   tr("Read the question, follow the evidence and check what remains unknown.","從問題出發，沿著證據找出尚未釐清的事。"))+
   `<div class="album stack"><div class="platestop">${pos?move(pos-1,tr("← Previous","← 上一張")):"<span></span>"}
   ${mark((pos+1)+" / "+art.plates.length)}${pos+1<art.plates.length?move(pos+1,tr("Next →","下一張 →")):"<span></span>"}</div>
   ${select("art",tr("Drawing","圖解"),art.plates.map((p,i)=>[p,(i+1)+" · "+art.images[p+"-"+lang+".svg"].title]))}
   ${illustration(key,art.images[key+"-"+lang+".svg"].desc)}
   ${key==="balance"?go(tr("Review the batch","覆核這批申請"),"orders"):""}
   ${["minimum","postdraw"].includes(key)?go(tr("Check the borrowing","核對貸款申請"),"draw"):""}
   ${key==="roles"?go(tr("Check the principal","核對實際委託人"),"principal"):""}
   ${key==="overlap"?go(tr("Compare the evidence","比較資料來源"),"trial"):""}
   ${key==="wiretime"?go(tr("Replay the minute","按時點重播"),"wire"):""}
   ${key==="userights"?go(tr("Review the two promises","核對兩項承諾"),"service"):""}
   ${key==="ecosystem"?go(tr("Inspect the dated records","檢視時點紀錄"),"companies"):""}
   ${note(isResearch?tr("Research model. Its value over years of institutional use remains to be established.","長期研究模型。仍須透過機構長期使用檢驗價值。"):
   tr("The observed facts and the fictional exercises have separate evidence files. No diagram certifies a transaction.","公開事實與虛構練習分別建檔。圖解不代表對交易的認證。"))}
   <div class="tools">${btn("svg",tr("Save desktop SVG","儲存桌機版 SVG"),"textlink",key+"-"+lang+".svg")}${btn("svg",tr("Save mobile SVG","儲存手機版 SVG"),"textlink",key+"-"+lang+"-small.svg")}</div></div>`;
}
function home(){
 const moments=[
   [tr("30 Jan","1 月 30 日"),tr("A public warning","公開政策訊號"),tr("Two House members ask officials to consider H20 controls. Procurement can check which orders are still open.","兩名眾議員公開提請考慮管制 H20。採購可先查哪些訂單尚可調整。")],
   [tr("9 Apr","4 月 9 日"),tr("A license requirement","收到許可要求"),tr("NVIDIA later reported receiving a direct instruction. Other desks still need their own evidence.","輝達事後披露當日接獲指令。其他單位須另行確認。")],
   [tr("15 Apr","4 月 15 日"),tr("NVIDIA reports the requirement","公司對外揭露"),tr("The filing estimates charges of up to about US$5.5 billion. The amount remains preliminary.","公司申報費用初估上限約 55 億美元，尚未定案。")]];
 const shelf=[
   [tr("Exposure","財務曝險"),tr("What if no loan amount fits?","怎麼調都沒有適用金額？"),
    tr("One test supports US$900,000. The agreement ordinarily requires US$1 million. Check two ways a smaller request could qualify.","一項試算支持 90 萬美元，契約一般最低額卻是 100 萬。查查哪兩種條件可讓小額申請符合要求。"),"draw",tr("Test a fictional loan","試算虛構貸款")],
   [tr("Downstream use","下游用途"),tr("Who is the purchase for?","這筆採購是為了誰？"),
    tr("Keep the equipment and computing capacity fixed. A finding about the indirect purchaser changes what the exporter should do next.","設備與算力相同，新增一項關於間接採購方的判定，就能改變出口商下一步的處置。"),"principal",tr("Compare the evidence","比對兩份資料")],
   [tr("Resilience","商業韌性"),tr("Does more evidence help?","多一份證據有用嗎？"),
    tr("A second record can uncover a mismatch or repeat the same mistake. Compare a capable desk and three levels of access.","第二份紀錄可能揭露不符，也可能重複同一錯誤。比較專業人員與三種存取條件。"),"trial",tr("Compare four conditions","比較四種條件")]];
 return `<div class="hero"><section>${kicker(tr("Semiconductors · Historical study","半導體｜歷史研究"))}
 <h1>${tr("What could NVIDIA have known in time?","輝達能提早知道什麼？")}</h1>
 <p class="read">${tr("A public request to tighten H20 controls preceded the April notice by 69 days. A later filing shows NVIDIA’s compensation committee planned for that risk in March. Could it still change a purchase order? The public record leaves that open.","美國眾議員公開建議加強 H20 管制，69 天後輝達收到通知。事後公開的文件顯示，公司 3 月已在薪酬制度中預作安排。當時還能改哪張採購單？公開資料無從判定。")}</p>
 <div class="actions">${go(tr("Replay 9 April","回到 4 月 9 日"),"opening","btn")}${go(tr("Explore the companies","查看商務關係"),"companies")}${go(tr("Try a transaction","試做一筆交易"),"review")}</div></section>
 <aside class="dark"><div class="eyebrow">${tr("H20 · Three dates in 2025","H20｜2025 年三個關鍵日")}</div><ol class="dates">${moments.map(([date,title,copy])=>`<li><time>${date}</time><i class="dot"></i><div><b>${title}</b><span class="small">${copy}</span></div></li>`).join("")}</ol>
 <div class="caption">${tr("On 28 May, NVIDIA reported a US$4.538 billion charge. Avoidable loss remains unknown.","5 月 28 日，輝達披露 45.38 億美元費用。可避免的損失仍未知。")}</div></aside></div>
 <div class="section-head"><h2>${tr("Before committing capital","投入資本之前")}</h2>
 <p>${tr("WSE is a decision model for institutions. It compares a proposal with dated evidence, rules and financial limits. It returns reasons to pause, questions to resolve or a file ready for human review.","WSE 是機構決策模型。它將提案與特定日期的證據、規則及財務限額逐項核對，列出暫停原因、待解問題，或交由獲授權人員覆核。")}</p></div>
 <div class="shelf">${shelf.map(([kind,title,msg,dest,label],i)=>`<section><span class="eyebrow">0${i+1} · ${kind}</span><h3>${title}</h3><p>${msg}</p>${go(label,dest)}</section>`).join("")}</div>
 <div class="leading">${subhead(tr("Where the claim stops","證據能支持到哪裡？"))}${note(tr("A careful worksheet reached the same decisions on the same records. The strongest opportunity is getting a trustworthy record to the right reviewer while an option remains. Cost and time savings need a real trial.","用同一批紀錄，審慎填寫的工作表得出相同結果。較值得驗證的是在選項仍有效時，將可信紀錄送達負責人。成本及時間效益仍待實測。"))}
 <div class="actions">${go(tr("Trace the sources","核對來源"),"sources")}${go(tr("Check a delivery address","查核送貨地址"),"fields")}${go(tr("Review linked financing","檢視關聯融資"),"finance")}${go(tr("Combine two orders","合併兩張訂單"),"orders")}${go(tr("Reconcile two amounts","核對兩筆金額"),"amounts")}${go(tr("Stress a real contract","測試已申報契約"),"lease")}${go(tr("See the decision architecture","查看決策架構"),"architecture")}</div></div>`;
}
