"use strict";
const $ = s => document.querySelector(s);
const room = $("#room"), reader = document.documentElement.dataset.mode === "reader";
const repo = "https://github.com/andydrewie/world-standards-engine/blob/240cd51b70cf3981affcafab408d5216684d5550/";
const revision = $("#wse-return")?.dataset.revision;
const guide = (revision ? new URL("../"+revision+"/",repo).href : repo)+"docs/PREPARE.md";
const url = new URL(location.href);
let packet, stage, selected = "relay", zh = url.searchParams.get("lang")==="zh-Hant", serial=0;
const t = (en,cn) => zh ? cn : en;
const esc = x => String(x??"—").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const title = v => esc(Array.isArray(v)? v[+zh] : v);
const terms = {
  demand:["Order terms","訂單條款"],funding:["Entity funding","法人資金"],customer:["Buyer consent","客戶同意"],
  governance:["Route review","核決路徑審查"],safety:["Shift safety","輪班安全"],utilities:["Plant capacity","廠務供應"],
  "labor.roster":["Complete roster","完整班表"],"labor.unionConsent":["Union consent","工會同意"],
  "labor.meetingConsent":["Labor meeting","勞資會議"],"labor.announcement":["Announcement","公告"],
  "labor.filing":["Overtime filing","加班報備"],"environment.baseline":["Developer and milestone","開發單位與承諾"],
  "environment.agency":["Environmental approval","環評主管機關核准"],"environment.industry":["Industry approval","目的事業主管機關核准"],
  "rights.provenance":["Provenance","來源"],"rights.license":["Original grant","原授權"],"rights.ownerConsent":["Sublicense consent","再授權同意"],
  manager:["Delegated manager","授權經理人"],shareholders:["Shareholders","股東會"]
};
const word = k => Object.hasOwn(terms,k)?title(terms[k]): title(Object.hasOwn(packet.words,k)?packet.words[k]:k);
const num = n => n==null?"—":Number(n).toLocaleString("en-US");
const short = s => !s?"—":new Date(s+"T00:00:00Z").toLocaleDateString(zh?"zh-TW":"en-GB",{month:"short",day:"numeric",timeZone:"UTC"});
const money = v => v==null?"—":v%1000000===0?num(v/1000000)+"m":num(v);
const days = v => v==null?word("unknown"):v===0?t("On deadline","當日交付"):v<0?t(`${-v}d late`,`晚 ${-v} 天`):t(`${v}d spare`,`提前 ${v} 天`);
const bad = f => !["satisfied","not-applicable"].includes(f.evaluation);
const trail = {"missing":["Missing evidence","缺少佐證"],"conflict":["Conflicting evidence","佐證衝突"],"outside":["Outside capability","超出評估能力"],"excluded":["Not applicable","不適用"]};
const outcome = f => f.coverage==="assessed"?word(f.evaluation):title(trail[f.coverage]);
const stageNames = [["Proposal","提案"],["Buyer agrees","客戶同意"],["Conditional decision","附條件決議"],["Evidence withdrawn","佐證撤回"],["First lot delivered","首批交貨"]];
function switcher(){
  return `<nav aria-label="${t("Prepared snapshots","預設案例")}">${stageNames.map((name,i)=>`
    ${i===4?`<span>${t("or","或")}</span>`:""}
    <button data-stage="${i}" aria-pressed="${i===stage}"><b>${["01","02","03","04a","04b"][i]}</b> ${title(name)}</button>`).join("")}</nav>`;
}
function compare(p,a){
  const target = (Date.parse(p.target)-Date.parse(p.date))/86400000;
  const high = Math.max(1,target,...a.alternatives.map(x=>x.elapsed||0))*1.06;
  const x = n => Math.max(0,n/high*400);
  return `<div class="compare"><div class="columns meta">
    <span>${t("Inspect a plan","檢視方案")}</span><span>${t("Estimate · TWD","估計 · 新臺幣")}</span>
    <span class="axis">${short(p.date)}<strong>${t("Due","期限")} ${short(p.target)}</strong></span>
    <span>${t("First lot","首批交貨")}</span><span>${t("Assessment","評估")}</span></div>
    ${a.alternatives.map((o,i)=>{
      const plan=p.options[i], w=x(o.elapsed), goal=x(target);
      const line = o.line? x((Date.parse(o.line)-Date.parse(p.date))/86400000):0;
      const style=o.status.split("-")[0];
      const alert=o.findings.find(f=>f.evaluation==="blocked")||o.findings.find(bad);
      return `<button data-plan="${esc(o.id)}" class="columns ${style}" aria-pressed="${o.id===selected}">
        <b>${title(o.label)}</b><span class="price">${money(plan.low)} – ${money(plan.high)}</span>
        <svg viewBox="0 0 400 24" preserveAspectRatio="none" aria-hidden="true">
          <path d="M0 12H400" stroke="#e1e8e4" stroke-width="2"/>
          ${o.elapsed!=null?`<path d="M0 12H${w}" stroke="currentColor" stroke-width="8"/>
          <path d="M${line} 12H${w}" stroke="#ffffff" stroke-dasharray="1 3" stroke-width="8"/>
          <circle cx="${w}" cy="12" r="5" fill="currentColor"/>`:""}
          ${target>=0?`<path d="M${goal} 0v24" stroke="#1b3e44" stroke-dasharray="3 2" stroke-width="1.5"/>`:""}
        </svg>
        <span>${short(o.finish)} <small>${days(o.slack)}</small></span>
        <span class="verdict">${word(o.status)}<small>${alert?title(alert.title):t("Check retained limits","確認其餘限制")}</small></span></button>`;
    }).join("")}</div>`;
}
function detail(f,a){
  const evidence=f.support.map(s=>`<div class="receipt"><b>${word(s.key)} · ${word(s.fit)} · ${word(s.state)}</b>
    ${s.records.map(r=>`<div>${r.recorded} · ${esc(r.ref)} · ${word(r.state)} · ${esc(r.entity)} / ${esc(r.site)} / ${r.period}</div>`).join("")}</div>`).join("");
  return `<details class="issue ${bad(f)?"action":""}"><summary>${title(f.title)} <span>${outcome(f)}</span></summary>
    ${f.why?`<p>${title(f.why)}</p>`:""}
    ${bad(f)?`<p><strong>${title(f.owner)}</strong> · ${title(f.next)}</p>`:""}
    ${f.authority.map(k=>{const s=a.sources[k];return `<p><a href="${esc(s.url)}" target="_blank" rel="noopener">${title(s.title)} →</a> · ${esc(s.locator||s.id)}<br>${title(s.rule)}</p>`}).join("")||`<p>${t("Planning assumption or reviewer attestation in this exercise.","演練規劃假設或審查人員的聲明。")}</p>`}
    ${evidence}<small>${esc(f.interpretationId)} · ${esc(f.reason)}</small>
    <pre>${esc(JSON.stringify(f.observed,null,2))}</pre></details>`;
}
function issues(o,a){
  const open=o.findings.filter(bad);
  return `<div class="panel"><div class="meta">${t("Evidence review","佐證審查")} / ${esc(o.id)}</div>
    <h2>${title(o.label)}</h2>
    <p>${t("First lot waits for the line and the water recovery test.","首批交貨需待產線就緒及回收水測試完成。")}</p>
    <div class="timing">${[[t("Line","產線"),o.line],[t("Water test","回收水測試"),o.water],[t("First lot","交貨"),o.finish]].map(([k,v])=>`<div>${k}<b>${short(v)}</b></div>`).join("")}</div>
    <h3>${t("Resolve first","待處理")} · ${open.length}</h3>
    ${open.map(f=>detail(f,a)).join("")||`<p>${t("No modeled prerequisite open. Check remaining scope before action.","受評前提均已符合，行動前須另查其餘範圍。")}</p>`}
    <h3>${t("All questions by area","依領域檢視所有問題")}</h3>
    ${Object.entries(a.areas).map(([k,label])=>{
      const group=o.findings.filter(f=>f.area===k), gaps=group.filter(bad).length;
      return `<details class="area"><summary>${title(label)} <span>${gaps?gaps+t(" open"," 待處理"):group.every(f=>f.why)?title(trail.excluded):t("Reviewed","已評估")}</span></summary>${group.map(f=>detail(f,a)).join("")}</details>`;
    }).join("")}</div>`;
}
function ledger(d,v){
  const c=d.decision, obs=d.observations.at(-1), a=v.assessment;
  return `<aside><div class="panel">
    <div class="meta">${t("Decision record","決策紀錄")} / ${d.asOf}</div>
    <h2>${c?t("Conditional choice","附條件決議"):t("For discussion","待討論")}</h2>
    ${c?`<p>v${c.version} · ${esc(c.body)} · ${esc(c.option)}</p><strong>${esc(c.text)}</strong>
    <p>${esc(c.condition)}<br>${esc(c.owner)} · ${c.due}<br>${c.receipt?esc(c.receipt.ref)+" · "+c.receipt.recorded+(c.receipt.late?t(" · Late"," · 逾期"):""):t("Awaiting receipt","待收佐證")}</p>`:""}
    ${d.needsReview?`<p class="attention">${t("Return to reviewers","重新審議")}<br>${d.reopen.map(esc).join(" · ")}</p>`:""}
    ${obs?`<h3>${t("Observed in simulation","模擬執行紀錄")}</h3><p>${obs.delivered} · ${days(-obs.vsTarget)}<br>TWD ${num(obs.spent)} · Δ ${num(obs.aboveHigh)} ${t("vs high estimate","相對估計上限")}</p><p>${t("Verify actual dates of process use and buyer acceptance. Late delivery alone cannot establish misuse.","核對製程實際使用日及客戶驗收。交貨延遲本身無法證明違規使用。")}</p>`:""}
    ${d.challenges.map(h=>`<blockquote>${esc(h.text)}<small>${word(h.kind)} · ${esc(h.author)} · v${h.version} · ${esc(h.target)}</small></blockquote>`).join("")}
    <h3>${t("Proposed route","建議核決路徑")}</h3><p>${title(a.route.label)}<br>${esc(a.route.basis)}</p>
    <p>${title(a.route.prompt)} <a href="${repo}research/commitment/governance/README.md">${t("Source checks","來源核對")} →</a></p>
    <p>${t("A simulated decision grants no authority. Permits, signatures and customer consent stay separate.","模擬決議無核決效力，許可、簽署及客戶同意須分別確認。")}</p>
    <details><summary>${t("History","歷程")} · ${d.events.length}</summary>${d.versions.map(x=>`<p>v${x.version} · ${x.proposal.cutoff} · ${esc(x.reason)}<br>${x.changes.map(y=>esc(y.option+"/"+y.ruleId)).join(" · ")}<small>${x.unchangedFindings} ${t("unchanged comparisons","項未改變")}</small></p>`).join("")}<pre>${esc(JSON.stringify(d.events.filter(e=>!e.proposal),null,2))}</pre></details>
    </div></aside>`;
}
function render(){
  const d=packet.doc, v=d.versions.at(-1), p=v.proposal, a=v.assessment,r=a.recommendation;
  const opt=id=>a.alternatives.find(o=>o.id===id);
  const o=opt(selected)||a.alternatives[0]; selected=o.id;
  document.documentElement.lang=t("en","zh-Hant");
  $("#skip").textContent=t("Skip to the decision","跳至決策");
  $("#mode").textContent=reader?t("Prepared exercise","預設演練"):t("Local exercise","本機演練");
  $("#language").textContent=t("繁體中文","English");
  const observation=d.observations.at(-1);
  const story = stage===0?t("Only the partner line meets the deadline within the shift limits. The file still lacks buyer consent for this site and process.","只有協力產線能在工時限制內如期交貨。這個廠址與製程還缺客戶同意的佐證。"):
    stage===1?t(`The buyer accepts the partner line. Check the time left for a retest (${days(opt("relay").slack)}).`,`客戶已同意使用協力產線。預計交貨只比期限${days(opt("relay").slack)}，複測時間很緊。`):
    stage===2?t("The simulated board requires a backup test slot before reserving capacity. Compare outcomes 04a and 04b.","模擬董事會要求先確認備援測試時段，才能預留產能。比較兩種後續情境。"):
    stage===3?t("The extension lost its supporting evidence. Recheck the environmental deadline. Buyer consent still stands.","環評展延的佐證已撤回，須重審期限。客戶同意仍有佐證。"):
    stage===4?t(`On the other branch, the lot arrives ${days(-observation.vsTarget)} and TWD ${money(observation.aboveHigh)} above the high estimate.`,`另一情境下，交貨${days(-observation.vsTarget)}，支出超出估計上限新臺幣 ${num(observation.aboveHigh)} 元。`):
    title(p.objectives);
  room.innerHTML=`${switcher()}
    <section class="hero">
      <div><div class="meta">${t("Simulation","模擬")} · ${esc(p.id)} · ${title(a.organization.name)} / ${esc(p.entity)} · ${p.date.slice(0,4)}</div>
      <h1>${t(`Can we promise the first lot by ${short(p.target)}?`,`首批能在 <span style="white-space:nowrap">${short(p.target)}</span> 如期交貨嗎？`)}</h1>
      <p>${story}</p></div>
      <div class="exports"><button class="primary" id="brief">↓ ${t("Meeting brief","會議摘要")}</button>
      <button id="save">↓ JSON</button><button id="xbrl">↓ XBRL</button>
      ${reader?`<a href="${guide}">${t("Local preparation guide","本機提案指南")} →</a>`:`<button id="tools">${t("Edit & record","編輯與記錄")} →</button>`}</div>
    </section>
    ${d.needsReview?`<div role="status" class="attention"><b>${t("Reconsider the recorded choice","重新審議已記錄的決議")}</b>
      · ${d.reopen.map(k=>title(a.alternatives.find(x=>x.id===k.split("/")[0])?.findings.find(f=>f.ruleId===k.split("/")[1])?.title||k)).join(" · ")||t("Review the conditions and changed record.","核對條件與紀錄變更。")}
      ${d.observations.length?t("The plans below show the original assessment.","以下方案為原始評估。"):""}</div>`:""}
    <div class="line"><span>${title(p.action)}</span><small>${t("Evidence through","資料截至")} ${p.cutoff}</small></div>
    ${compare(p,a)}
    <section class="result"><div><strong>${d.observations.length?t("At the meeting · ","會議當時 · "):""}${t("Ranking priority","排序依據")}</strong> · ${word(p.preference)}　${r.alternativeId?title(opt(r.alternativeId).label)+" · ":""}${word(r.status)}</div><div>${t("Simulation only · no authority to act","僅供演練 · 無執行授權")}</div></section>
    <div class="layout">${issues(o,a)}${ledger(d,v)}</div>
    <section class="panel notes"><details id="limits"><summary>${t("Scope, assumptions and evidence trail","範圍、假設與佐證")}</summary>
    <p>${title(p.owner)} · ${esc(p.site)} · ${title(p.objectives)}</p>
    <p>${t("Public issuer facts are reference material. No company supplied this exercise. All hours, permits, internal reviews, costs and outcomes are hypothetical.","公開發行公司資料僅供參考，無公司參與。工時、許可、內部審查、成本與結果均為假設。")}</p>
    ${Object.values(a.scope).map(s=>`<p>${title(s)}</p>`).join("")}
    <p>${t("Lean checks evidence fit and evaluates the supplied rules. The simulator cannot verify authenticity, complete coverage, a legal vote or profitability.","Lean 檢查佐證吻合度並執行所提供的規則。模擬器無法驗證真實性、完整性、表決效力或獲利。")}</p>
    <p>${t("One-time estimates","一次性估計")} · ${p.priceDate} · ${t("FY2025 consolidated assets","2025 年合併資產")} TWD ${num(a.finance.assets?.value)} · ${t("User limit","自訂上限")} ${num(p.capBps)} bp · TWD ${num(a.finance.capTWD)}. ${t("Group assets cannot establish entity funding.","集團資產無法證明法人可用資金。")}</p>
    <pre>${esc(JSON.stringify(a.finance.assets,null,2))}</pre><code>SHA-256 · ${d.head}</code>
    </details></section><footer>${t("Research exercise · v","研究演練 · v")}${v.version} · <a href="${guide}">${t("Operating guide","操作指南")}</a> · <a href="${repo}research/commitment/pilot/README.md">${t("Paired trial","配對試驗")}</a></footer>`;
  document.querySelectorAll("[data-stage]").forEach(b=>b.onclick=()=>loadStage(+b.dataset.stage));
  document.querySelectorAll("[data-plan]").forEach(b=>b.onclick=()=>{
    selected=b.dataset.plan;render();document.querySelectorAll("[data-plan]")[p.options.findIndex(x=>x.id===selected)].focus({preventScroll:true});
  });
  $("#brief").onclick=()=>download("brief.txt",packet.brief[+zh]);
  $("#save").onclick=()=>download("history.json",JSON.stringify(d));
  $("#xbrl").onclick=async()=>{
    if(!reader)return getReport();
    const ticket=serial;
    try{
      await published.download(stage+".zip","assessment.zip");
      if(ticket===serial)error("");
    }catch{
      if(ticket===serial)error(t("Could not verify the XBRL file. Reload to retry.","無法核對 XBRL 檔案，請重新載入。"));
    }
  };
  if(!reader)$("#tools").onclick=edit;
  room.dataset.head=d.head;
  room.setAttribute("aria-busy","false");
}
function download(name,content){
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([content]));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function error(message){
  $("#error").hidden=!message;$("#error").textContent=message;
}
async function loadStage(n){
  const ticket=++serial;
  room.setAttribute("aria-busy","true");error("");
  try{
    const name=n+".json";
    let data;
    if(reader)data=await published.json(name);
    else{
      const response=await fetch(name);
      if(!response.ok)throw Error(response.status);
      data=await response.json();
    }
    if(serial!==ticket)return;
    if(!data.doc?.head||!data.doc.versions?.length)throw Error("Packet");
    packet=data;stage=n;selected="relay";render();
    if(ticket>1)document.querySelector("[data-stage='"+n+"']").focus({preventScroll:true});
  }catch(e){
    if(ticket===serial){
      if(!packet)room.replaceChildren();
      error(t("Could not open or verify that snapshot. No change applied. Reload to retry.","無法載入或核對紀錄，未套用變更。請重新整理。"));
      room.setAttribute("aria-busy","false");
    }
  }
}
document.documentElement.lang=t("en","zh-Hant");
$("#language").onclick=()=>{zh=!zh;if(packet)render();};
loadStage(0);
