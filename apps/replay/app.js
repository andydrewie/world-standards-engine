"use strict";
// Fixed, pinned public data only. No uploaded markup, tracking or storage.
const $ = s => document.querySelector(s);
const host = $("#work");
const query = new URLSearchParams(location.search);
let zh = query.get("lang")==="zh-Hant";
const t = (en,tw) => zh ? tw : en;
const l = pair => pair[Number(zh)];
const esc = x => String(x).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll('"',"&quot;");
const fmt = (n,d=0) => n.toLocaleString("en-US",{minimumFractionDigits:d,maximumFractionDigits:d});
const pct = (a,b) => (b>a?"+":"")+fmt(100*(b/a-1),2)+"%";
const pages = {replay:["Decision replay","決策回放"],cost:["Break-even","損益兩平"],power:["Power & emissions","用電與排放"],dividends:["Distributions","股利分派"]};
const labels = {"ready-within-assessed-scope":["Supported in scope","範圍內有佐證"],"review-required":["Needs review","待審查"],"blocked-under-assessed-rules":["Fails this check","未通過此項查核"]};
const states = {yes:["Supported","有佐證"],no:["Contrary evidence","有反證"],conflict:["Conflict","互相衝突"],unknown:["Unverified","未核實"]};
const kinds = {signal:["Signal","線索"],action:["Disclosed action","已揭露行動"],outcome:["Outcome","結果"],correction:["Revision","更新"]};
const root = "https://github.com/andydrewie/world-standards-engine/blob/240cd51b70cf3981affcafab408d5216684d5550/";
const navLink = (href,label) => `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(label)} →</a>`;
const ref = (where,label) => navLink(root+"research/replay/"+where,label);
const dates = d => new Intl.DateTimeFormat(zh?"zh-TW":"en-GB",{day:"numeric",month:"short",year:"numeric",timeZone:"UTC"}).format(new Date(d));
const get = file => published.json(file);
// Verify the exact downloaded bytes too. A file can change after rendering.
host.addEventListener("click", async event => {
  const link=event.target.closest("a[download]");
  if(!link)return;
  event.preventDefault();
  const tag=generation;
  try {
    await published.download(link.getAttribute("href"));
    if(tag===generation)$("#downloadError").hidden=true;
  } catch {
    if(tag===generation){
      $("#downloadError").hidden=false;
      $("#downloadError").textContent=t("Could not verify the download. Reload to retry.","無法核對下載檔案，請重新載入。");
    }
  }
});
let catalog, generation=0;
const calls = new Map();
let selected, filename;
const pageName = () => Object.hasOwn(pages,location.hash.slice(1))?location.hash.slice(1):"replay";
function chrome(page){
  document.documentElement.lang=zh?"zh-Hant":"en";
  $("#lang").lang=zh?"en":"zh-Hant";
  $("#lang").textContent=t("繁體中文","English");
  $("nav").innerHTML=Object.entries(pages).map(([id,title])=>`<a href="#${id}" ${id===page?'aria-current="page"':""}>${l(title)}</a>`).join("");
  $("footer").innerHTML=`<div>${t("Public research · No issuer participation or authority to act established.","公開研究 · 未證實企業參與，無執行授權。")}</div>
  <div>${navLink(root+"docs/REPLAY.md",t("Method & limits","方法及限制"))} · ${navLink(root+"research/replay/trial/README.md",t("Run a blind review","盲測方法"))} · <a href="../prepare/?lang=${zh?"zh-Hant":"en"}">${t("Review a production plan","審查投產方案")} →</a></div>`;
}
const note = (label,content) => `<div class="note"><strong>${label}</strong> ${content}</div>`;
const stamp = (k,title,subtitle) => `<section class="cover"><div class="kicker">${k}</div><h1>${title}</h1><p>${subtitle}</p></section>`;
const button = (id,label,primary=false,disabled=false) => `<button id="${id}" class="${primary?"primary":""}" ${disabled?"disabled":""}>${label}</button>`;
function source(record){
  return `<details class="receipt"><summary>${t("Source & dates","來源及日期")}</summary>
    <p>${navLink(record.source,new URL(record.source).hostname)} · ${esc(record.locator)}</p>
    ${record.ref==="continuity/tsmc-initial"?t("Issuer release on 5 August, archived by the SEC on 6 August.","發行人 8 月 5 日發布，美國證管會於 8 月 6 日存檔。"):""}
    <p>${t("Event","事件")} ${record.event||t("exact day unspecified","確切日期未載明")} · ${t("Public by","公開截至")} ${record.known}</p><code>SHA-256 ${record.sha256}</code></details>`;
}
function yearRing(){
  return `<svg class="clock" viewBox="0 0 200 200" aria-hidden="true"><circle cx="100" cy="100" r="97" fill="none" stroke="currentColor" opacity=".3"/>
   ${Array.from({length:60},(_,i)=>`<path transform="rotate(${i*6} 100 100)" d="M100 10v${i%5===0?18:7}" stroke="currentColor" opacity="${i%5===0?1:.6}"/>`).join("")}
   <circle cx="100" cy="100" r="61" fill="none" stroke="currentColor" opacity=".32"/>
   <path stroke="#d4f4a7" stroke-width="3" fill="none" d="M62 132L100 100L142 32M53 128A55 55 0 1 1 150 123M52 112L53 128L69 126"/><circle cx="100" cy="100" r="6" fill="#fff"/></svg>`;
}
function choices(doc, c, after){
  const call=calls.get(c.id)?.date<=doc.cutoff?calls.get(c.id):null;
  return doc.alternatives.map((a,i)=>{
    const fields = a.requires.map(k=>`<li><b class="${doc.claims[k].state}">${l(states[doc.claims[k].state])}</b> ${esc(l(doc.policy.questions[k]))}</li>`).join("");
    const chosen=call?.id===a.id;
    return `<article class="option ${chosen?"chosen":""}" data-id="${a.id}">
      <div class="row"><span class="badge ${a.status}">${l(labels[a.status])}</span><span class="initial">0${i+1}</span></div>
      <h3>${esc(l(a.label))}</h3><ul>${fields}</ul>
      ${after?(chosen?`<strong>${t("Your earlier choice","原先選擇")} · ${call.date}</strong>`:""):
      `<button data-pick="${a.id}" aria-pressed="${chosen}">${chosen?t("My choice","我的選擇")+" · "+call.date:t("Try this choice","模擬選擇此方案")}</button>`}</article>`;
  }).join("");
}
function replay(doc,c,file,review){
  const i=c.dates.indexOf(doc.cutoff), end=i===c.dates.length-1, after=doc.cutoff>c.entry;
  const active = new Set(Object.values(doc.claims).flatMap(v=>v.currentIds));
  const newest = [...doc.visible].reverse();
  const call = calls.get(c.id)?.date<=doc.cutoff?calls.get(c.id):null;
  const original = doc.alternatives.find(a=>a.id===call?.id);
  const records = newest.map(r=>`<article class="item" data-record="${r.id}">
    <div class="kicker">${dates(r.known)} · ${l(kinds[r.kind])}${active.has(r.id)?"":" · "+t("Earlier record","先前紀錄")}</div>
    <p>${esc(l(r.note))}</p>${source(r)}</article>`).join("");
  const first = newest.find(r=>r.kind==="action" && r.known===newest[0].known) || newest[0];
  const evidence = first?esc(l(first.note)):t("No admissible observation yet. Ask for a dated primary record.","目前沒有可採用的紀錄，請索取有日期的一手資料。");
  const cross = c.id==="tsmc-recovery"?"cost":["tsmc-power","umc-growth","mailiao"].includes(c.id)?"power":null;
  host.innerHTML=`<div class="bar"><label for="case">${t("Replay a decision","選擇歷史案例")}</label>
    <select id="case">${catalog.map(e=>`<option value="${e.id}" ${e.id===c.id?"selected":""}>${l(e.company)} · ${l(e.title)}</option>`).join("")}</select>
    <a class="download" download href="${file}">↓ ${t("Dated record","當日紀錄")} JSON</a></div>
    <section class="hero"><div class="heroText"><div class="kicker"><i></i> ${l(c.company)} &nbsp; / &nbsp; ${after?t("Later review","事後查核"):t("Public record at the time","當時的公開紀錄")}</div>
    <h1>${l(c.title)}</h1><p>${evidence}</p>${first?navLink(first.source,t("Open primary record","查看原始文件")):""}</div>
    <div class="time">${yearRing()}<div class="date">${dates(doc.cutoff)}</div><div class="kicker">${t("Public evidence cutoff","公開佐證截止日")}</div></div></section>
    <div class="controls"><div class="group">${button("prev","← "+t("Back","上一步"),false,i===0)}
    <select id="date" aria-label="${t("Evidence cutoff","證據截止日")}">${c.dates.map(d=>`<option value="${d}" ${doc.cutoff===d?"selected":""}>${d}${d===c.entry?" · "+t("Start","起點"):""}</option>`).join("")}</select>
    ${button("next",t("Next date","下一個日期")+" →",false,end)}</div>
    ${button("jump",end?t("Rewind to start","回到起點"):t("See later evidence","查看後續佐證")+" →",true)}</div>
    <div class="sectionHead"><h2>${after?t("Would you decide differently?","你會改變決定嗎？"):t("What would you do on this date?","只看當時的資料，你會怎麼做？")}</h2>
    <span>${t("Hypothetical choices · Limited checks · No authorization","假設選項 · 有限查核 · 不構成授權")}</span></div>
    ${review?note(t("What a team could change","團隊可考慮的調整"),esc(l(review))):""}
    ${after&&original?note(t("Your choice","先前選擇"),esc(l(original.label))+" · "+call.date+" · "+l(labels[call.status])+" → "+l(labels[original.status])):""}
    <div class="options">${choices(doc,c,after)}</div>
    <div class="sectionHead"><h2>${t("Evidence at this date","當時證據")} · ${newest.length}</h2>
    <span>${l(c.company)} · ${doc.policy.actor} · ${t("Public dates approximate availability. Internal knowledge is unknown.","公開日期為可取得時間的估計。內部知情情況未知。")}</span></div>
    <div class="items">${records||evidence}</div>
    <div class="actions">${button("print",t("Print brief","列印摘要"))} ${cross?`<a href="#${cross}">${l(pages[cross])} · ${t("Full hindsight","含後續資料")} →</a>`:""}
    <a href="${file}" download>${t("Lean inputs & findings","Lean 輸入與結果")} ↓</a></div>
    <p class="muted">${t("These are public reconstructions. The selected action is a temporary rehearsal choice in this tab. JSON contains the assessment. Print to retain your choice.","此為公開資料重建。模擬選擇僅保留於此分頁。JSON 收錄評估內容，請列印以保存個人選擇。")}</p>`;
  const refresh = d => {filename=d;return render()};
  $("#case").onchange=e=>{selected=e.target.value;refresh(null)};
  $("#date").onchange=e=>refresh(e.target.value);
  $("#prev").onclick=()=>refresh(c.dates[i-1]);
  $("#next").onclick=()=>refresh(c.dates[i+1]);
  $("#jump").onclick=()=>refresh(end?c.entry:c.dates.at(-1));
  $("#print").onclick=()=>print();
  for(const b of host.querySelectorAll("[data-pick]")) b.onclick=()=>{
    const a=doc.alternatives.find(o=>o.id===b.dataset.pick);
    if(call?.id===a.id) calls.delete(c.id);
    else calls.set(c.id,{id:a.id,status:a.status,date:doc.cutoff});
    replay(doc,c,file,review);
    $(`[data-pick="${a.id}"]`).focus({preventScroll:true});
  };
}

const slider = (key,label,min,max,val,unit) => `<label class="slider"><span>${label}</span><output id="${key}Val" for="${key}">${val}${unit}</output>
   <input id="${key}" type="range" min="${min}" max="${max}" value="${val}" aria-label="${label}" data-unit="${unit}"></label>`;
const read = key => {
  const control=$("#"+key), value=+control.value;
  $("#"+key+"Val").value=value+control.dataset.unit;
  return value;
};
const dataLink = (file, obj) => {
  const blob = new Blob([JSON.stringify(obj,null,2)],{type:"application/json"});
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob);a.download=file;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
function cost(d){
  host.innerHTML=stamp(t("TSMC  /  Q3 2018  /  Hindsight","台積電  /  2018 第三季  /  事後分析"),
    t("When would prevention pay for itself?","要避免多少損失才能回本？"),
    t("TSMC recorded NT$2,596,046,000 in consolidated cost of revenue. Test a control installed before the interruption. Changing a delivery promise afterwards cannot erase a cost already incurred.","台積電在合併營業成本認列新臺幣 2,596,046,000 元的損失。此處測試事前防護措施。事後改交期無法消除已發生的成本。"))+
  `<div class="split"><section class="panel">
   <h2>${t("Your assumptions","你的假設")}</h2><p>${t("How much additional loss could the control have prevented beyond existing safeguards? Include implementation and delay in the same window.","既有防護之外還可避免多少損失？請計入同期間的導入與延誤成本。")}</p>
   ${slider("cost",t("All-in cost","總成本"),0,500,100,t("m TWD"," 百萬元"))}
   ${slider("low",t("Low avoided share","最低避免比例"),0,100,1,"%")}
   ${slider("high",t("High avoided share","最高避免比例"),0,100,5,"%")}
   ${source(d.report)}</section>
   <section class="panel dark"><div class="kicker">${t("Hypothetical net  /  NT$","假設淨效益  /  新臺幣")}</div><div id="net" aria-live="polite"></div>
   <p>${t("WSE-attributable savings remain unknown. Neither end of this range is a forecast. Establish the incremental effect against a feasible, costed alternative first.","可歸因於 WSE 的節省仍未知。兩端數值均為假設，須先以可執行且有成本資料的方案驗證新增效益。")}</p>
   ${button("save",t("Save assumptions","儲存假設"))}</section></div>
   <div class="actions">${ref("continuity/README.md",t("Why the 3% estimate stays separate","為何分開列示 3% 預估值"))} ${ref("trial/README.md",t("Test using a held-back outcome","保留實際結果，事後比對"))}</div>
   <div class="sectionHead"><h2>${t("Enforcement history","處分紀錄")} · ${d.incidents.length}</h2><a href="cost.json" download>JSON ↓</a></div>
   <p>${t("Latest record as of 12 Dec 2026. Check the actor, currency and reversal before comparing any amounts. A disposition establishes neither payment nor preventability.","截至 2026 年 12 月 12 日的紀錄。比較金額前先確認主體、幣別與撤銷狀態。處分紀錄無法證明已付款或可避免。")}</p>
   ${d.incidents.map(x=>`<details class="ledger" data-ref="${x.id}"><summary>${esc(x.entity)} · ${l(x.title)}<b>${x.revoked?t("Revoked · ","已撤銷 · "):""}${x.penalty.currency} ${fmt(x.penalty.amount)}</b></summary>
    <div>${t("Disposition","處分")} ${x.penaltyDate||"—"} · ${t("Public by","公開截至")} ${x.available}</div>
    <p>${esc(l(x.finding))}</p>${note(t("Possible intervention","可考慮的行動"),esc(l(x.intervention)))}<p>${esc(l(x.limit))}</p>
    ${navLink(x.sources[0].url,t("Primary source","一手資料"))}</details>`).join("")}`;
  function update(){
    const cost=read("cost")*1000000,lo=read("low"),hi=read("high");
    $("#save").disabled=lo>hi;
    if(lo>hi){
      $("#net").innerHTML=`<h2>${t("Low share exceeds high share. Adjust the range.","下限高於上限，請調整範圍。")}</h2>`;
      return;
    }
    // Integer percentages. This particular documented base is an exact multiple of 100.
    const a=d.loss/100*lo-cost, b=d.loss/100*hi-cost;
    $("#net").innerHTML=`<div class="figure">${fmt(a)} <small>${t("to","至")}</small> ${fmt(b)}</div>
       <div class="line">${t("Break-even share","損益兩平比例")} <b id="break">${fmt(100*cost/d.loss,3)}%</b></div>
       <div class="line">${t("Gross avoidance","避免總額")} <b>${fmt(a+cost)} – ${fmt(b+cost)}</b></div>`;
    $("#save").onclick=()=>dataLink("conditional-cost.json",{model:"retrospective/1.0",hypothetical:true,currency:"TWD",source:d.report,loss:d.loss,lowPct:lo,highPct:hi,cost,netLow:a,netHigh:b,breakEvenRatio:[cost,d.loss],wseSavings:null});
  }
  host.oninput=update;update();
}
function power(d){
  const company=d.umc.fy25.parent, years=d.tsmc.data.years;
  const totals=[d.umc.fy24.parent,company].map(v=>v.renewableMWh+v.purchasedExcludingRenewablesMWh);
  const tonnes=company.scope2MarketTonnesCO2e;
  const [a,b]=[years["2024"],years["2025"]];
  const pair=(label,x,y,suffix="")=>`<div class="line"><span>${label} <b>${pct(x,y)}</b></span>${fmt(x)} → ${fmt(y)} ${suffix}</div>`;
  const choice=(id,label)=>`<button data-set="${id}">${label}</button>`;
  const f=d.factors;
  const base=Math.round(1000*Number(f["2023"].kgCO2ePerKWh));
  const reference=Math.round(1000*Number(f["2024"].kgCO2ePerKWh));
  host.innerHTML=stamp(t("Electricity  /  FY2024 → FY2025","用電  /  2024 → 2025"),
    t("Can electricity use rise as emissions fall?","用電增加，排放能下降嗎？"),
    t("Compare each company with its own prior year. Then test how much the emissions factor must fall to offset a growing load.","先看各家公司與前一年的差異，再試算排放係數要降多少，才能抵銷用電成長的影響。"))+
   `<div class="split"><section class="panel"><div class="kicker">${t("UMC · parent","聯電 · 母公司")}</div>
   <h2>${t("More electricity, fewer reported tonnes","用電增加，申報排放下降")}</h2>
   ${pair(t("Electricity","用電量"),...totals,"MWh")}
   ${pair(t("Market-based Scope 2","市場基準範疇二"),tonnes[2024],tonnes[2025],"tCO₂e")}
   <p>${t("Taiwan and Singapore fabs. Electricity sums purchased power excluding renewables and the renewable volume. The FY2025 report provides both years’ Scope 2.","臺灣及新加坡廠。用電量以不含綠電的外購電量加上綠電量重建，兩年範疇二均取自 2025 年報告。")}</p>
   ${navLink(d.umc.fy24.url,"FY24")} · ${navLink(d.umc.fy25.url,"FY25")} · <a href="${d.xbrl}" download>${t("WSE-transformed XBRL","WSE 轉換的 XBRL")} ↓</a></section>
   <section class="panel"><div class="kicker">${t("TSMC · issuer-wide series","台積電 · 公司整體數列")}</div>
   <h2>${t("Lower intensity, more total tonnes","單位強度降低，總量增加")}</h2>
   ${pair(t("Electricity ≈","用電量約"),a.electricityGWh,b.electricityGWh,"GWh")}
   ${pair(t("Market-based Scope 2","市場基準範疇二"),a.scope2T,b.scope2T,"tCO₂e")}
   <p>${t("Scope 2 per 12-inch wafer layer fell","每 12 吋晶圓光罩層範疇二下降")} ${fmt(100*(1-b.scope2Intensity/a.scope2Intensity),1)}%. ${t("Rounded energy chart totals. Reporting populations can change. A contract alone cannot establish physical reductions.","依能源圖表約計，報導範圍可能變動。單靠合約無法證實實體減排。")}</p>
   ${navLink(d.tsmc.sources.fy25.url,"FY25")} · ${navLink(d.tsmc.sources.climate25.url,t("Accounting basis","計算基準"))} · ${ref("power/README.md",t("Procurement","採購"))}</section></div>
   <div class="sectionHead"><h2>${t("Meet the whole load","滿足全部用電需求")}</h2><a href="power.json" download>JSON ↓</a></div>
   <section class="split"><div class="panel"><div class="kicker">${t("Hypothetical Taiwan site","假設的臺灣廠區")}</div>
   <p>${t("Start at 100,000 MWh of public retailer purchases. Test the published 2023 and 2024 factors or set your own second-year assumption.","起點為向公用售電業購電 100,000 MWh，套用 2023、2024 公告係數或自訂第二年假設。")}</p>
   ${slider("growth",t("Load growth","用電成長"),0,60,10,"%")}
   ${slider("factor",t("Next factor","次年係數"),0,700,reference," gCO₂e/kWh")}
   <div class="actions">${choice(reference,"2024 · "+reference)} ${choice(400,t("Test 400","測試 400"))} ${choice(base,t("Hold 494","維持 494"))}</div>
   ${navLink(f[2023].page.url,"2023 · "+base)} · ${navLink(f[2024].page.url,"2024 · "+reference)} · ${ref("grid/README.md",t("2025 tariff split","2025 費率分類"))}</div>
   <div class="panel dark"><div class="kicker">${t("Allocated electricity emissions","用電分攤排放量")}</div>
   <div id="result" aria-live="polite"></div>
   <p>${t("Use comparable annual purchase boundaries. These factors cannot establish marginal grid impacts, hourly supply or physical emissions avoided.","限相同年度購電邊界比較。係數無法證實電網邊際影響、逐時供電或實際避免的排放。")}</p>
   ${button("save",t("Save scenario","儲存情境"))}</div></section>
   <section class="panel separate"><div class="kicker">${t("Separate exercise  /  UMC foundry group","另一項練習  /  聯電晶圓代工集團")}</div>
   <h2 id="need"></h2><p>${t("Keep the 2025 target at 25% and assume the same eligible renewable volume. The five companies used 4,139,226 MWh including 1,039,895 renewable MWh. Apply only the growth slider here.","維持 2025 年目標 25%，假設合格綠電量不變。五家公司合計用電 4,139,226 MWh，含綠電 1,039,895 MWh。此處只套用用電成長率。")}</p>
   ${note(t("Reported benefit","已公布效益"),t("UMC reports 187,919 MWh of additional savings worth about NT$729m. Project costs, net value and WSE’s effect remain unknown.","聯電公布新增節電量 187,919 MWh，效益約 7.29 億元。專案成本、淨效益與 WSE 影響未知。"))}
   ${ref("value/README.md",t("Inspect the three reporting boundaries","查看三種報導範圍"))}</section>`;
  function update(){
    const g=read("growth"),factor=read("factor"),mwh=1000*(100+g);
    const prior=100*base, next=(100+g)*factor;
    const bar=(label,x)=>`<div class="measure">${label} <b>${fmt(x)} tCO₂e</b></div><div class="track"><div style="width:${100*x/Math.max(prior,next)}%"></div></div>`;
    $("#result").innerHTML=`<div class="figure">${pct(prior,next)}</div>
       ${bar("100,000 MWh",prior)}${bar(fmt(mwh)+" MWh",next)}
       <div class="line">${t("Flat total at","總量持平係數")} <b>${fmt(100*base/(100+g),3)} gCO₂e/kWh</b></div>
       <div class="muted">${t("A reduction requires a strictly lower factor. Threshold rounded.","要降低總量須低於該係數。臨界值為約數。")}</div>`;
    const gap=Math.max(0,d.demand*(100+g)-d.procured*400)/400;
    $("#need").textContent=t("Additional renewable supply at +","成長率 +")+g+"% · "+fmt(gap,3)+" MWh";
    $("#save").onclick=()=>dataLink("electricity.json",{model:"retrospective/1.0",hypothetical:true,baseMWh:100000,baseGramsPerKWh:base,nextMWh:mwh,nextGramsPerKWh:factor,before:prior,after:next,unit:"tCO2e",physicalAvoided:null,factors:f,groupStress:{growthPct:g,currentVolume:d.procured,currentDemand:d.demand,targetPct:25,gapMWh:gap}});
  }
  for(const b of host.querySelectorAll("[data-set]")) b.onclick=()=>{$("#factor").value=b.dataset.set;update()};
  host.oninput=update;update();
}

function ledger(rows){
  const observed=rows[0].receipt;
  const names=new Map(rows.map(r=>[r.code,t(r.name,r.shortZh)]));
  const n=rows.filter(r=>r.residual!==0).length;
  host.innerHTML=stamp(t("TWSE  /  "+names.size+" issuers  /  "+observed.tableDate,"證交所  /  "+names.size+" 家公司  /  "+observed.tableDate),
    t("Why don’t the cash totals match?","股利分派總額為什麼對不上？"),
    t("Across "+rows.length+" distribution decisions, "+n+" differences appear if we read only the ordinary cash field. Check preferred shares and capital surplus before raising a warning.",rows.length+" 筆分派決議中，只看普通股現金欄會出現 "+n+" 筆差額。發出警示前，先核對特別股及資本公積。"))+
    `<div class="bar"><select id="issuer" aria-label="${t("Issuer","公司")}"><option value="">${t("All companies","所有公司")}</option>
      ${[...names].map(([code,name])=>`<option value="${code}">${code} · ${esc(name)}</option>`).join("")}</select>
      <label><input type="checkbox" id="exceptions"> ${t("Show initial differences","只列原有差額")}</label>
      <a download href="dividends.json" class="download">${t("Records","紀錄")} JSON ↓</a></div>
    <div id="list"></div>
    ${note(t("Coverage","範圍"),t("Source snapshot available by 12 December 2026. Board and meeting dates describe reported stages. A balanced schedule cannot establish cash payment, affordability, record-date shares or a better alternative.","截至 2026 年 12 月 12 日取得的資料。董事會與股東會日期為公布進度。帳面平衡無法證實已付款、支付能力、基準日股數或更佳方案。"))}
    <p>${ref("bridges/industrial.md",t("Industrial issuers","工業公司"))} · ${ref("bridges/banks.md",t("Financial holdings","金控公司"))} · ${ref("distributions/snapshot.json",t("Frozen TWSE rows","證交所資料快照"))}</p>
    <small>${esc(observed.credit)} ${navLink(observed.license,t("Terms","條款"))}</small>`;
  const amount=(label,val)=>`<div class="line">${label}<b>${val===null?t("Unknown","未知"):fmt(val)}</b></div>`;
  function filter(){
    const visible=rows.filter(r=>(!$("#issuer").value||r.code===$("#issuer").value)&&(!$("#exceptions").checked||r.residual!==0));
    $("#list").innerHTML=visible.map((r,i)=>{
      const receipt=r.receipt;
      return `<details class="ledger" data-issuer="${r.code}" ${!i?"open":""}><summary>${r.code} · ${esc(names.get(r.code))} · ${r.boardDate}
        <b>${r.residual?t("Check funding","查核來源"):t("Direct match","直接相符")} · NT$${fmt(r.cash)}</b></summary>
        ${t(r.stage==="董事會決議"?"Board resolution":"Shareholder confirmation",r.stage)} ${r.shareholderDate||""} · ${r.period} · ${r.businessId}
        ${amount(t("Distributable earnings","可分配盈餘"),r.distributable)}
        ${amount(t("Less ending undistributed earnings","減期末未分配盈餘"),r.ending)}
        ${amount(t("Less ordinary cash field","減普通股現金"),r.cash)}
        ${amount(t("Initial difference","原有差額"),r.residual)}
        ${Object.entries(r.classCash).map(([code,val])=>amount(t("Less preferred ","減特別股 ")+code,val)).join("")}
        ${amount(t("Add ordinary cash funded from capital surplus","加回資本公積支應普通股現金"),r.impliedCapitalCash)}
        ${amount(t("Unexplained balance","未解釋餘額"),r.finalResidual)}
        <p>${t("Ask treasury for the bank settlement and record-date share ledger. Treat stock distributions separately.","請財務調取銀行交割與基準日股東名簿，股票股利另行處理。")}</p>
        ${navLink(receipt.dataset,"TWSE t187ap45_L")} · ${t("Row","列")} ${receipt.rowIndex} · <code>${receipt.rowSha256}</code></details>`;
    }).join("")||`<p>${t("No initial differences for this selection.","所選公司沒有初始差額。")}</p>`;
  }
  host.onchange=filter;filter();
}
async function render(){
  const tag=++generation, page=pageName();
  chrome(page);
  $("#downloadError").hidden=true;
  host.oninput=host.onchange=null;
  host.setAttribute("aria-busy","true");
  try {
    if(page==="replay"){
      catalog??=await get("index.json");
      const c=catalog.find(c=>c.id===(selected||query.get("case")))||catalog[0];
      selected=c.id;
      const cutoff=c.dates.includes(filename)?filename:c.entry;
      const file=`${c.id}-${cutoff}.json`, doc=await get(file);
      const review=cutoff===c.dates.at(-1)?await get(c.id+"-review.json"):null;
      if(tag!==generation)return;
      if(doc.cutoff!==cutoff||doc.policy.id!==c.id||doc.executionAuthorized!==false)throw Error("Stale record");
      replay(doc,c,file,review);
    }else{
      const d=await get(page+".json");
      if(tag!==generation)return;
      ({cost,power,dividends:ledger})[page](d);
    }
  }catch(e){
    if(tag===generation)host.textContent=t("Could not open or verify this record. Reload to retry.","無法取得或核對紀錄，請重新載入。");
    console.error(e);
  }finally{
    if(tag===generation)host.setAttribute("aria-busy","false");
  }
}
$("#lang").onclick=()=>{
  const previous=[...host.querySelectorAll("input, #issuer")].map(el=>[el.id,el.value,el.checked]);
  zh=!zh;
  const url=new URL(location);
  url.searchParams.set("lang",zh?"zh-Hant":"en");history.replaceState(null,"",url);
  render().then(()=>{
    for(const [id,value,checked] of previous){
      const x=document.getElementById(id);
      if(x){x.value=value;x.checked=checked;}
    }
    host.oninput?.();host.onchange?.();
  });
};
window.onhashchange=()=>{window.scrollTo(0,0);render()};
render();
