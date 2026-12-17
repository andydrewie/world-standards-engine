// Evidence about past service is separate from rights over the existing pool.
// These are dated statements, never job logs, device identities or a client list.
function coverageRow(t){
 const days=t.supportingPairs.map(v=>v.day).concat(t.missingDays).sort();
 const flag=t.state==="block"||t.state==="conflict";
 const strips=days.map(day=>{
   const pair=t.supportingPairs.find(v=>day===v.day);
   const shared=t.sharedOriginDays.includes(day);
   const desc=pair?tr("Independent support","有獨立佐證"):shared?tr("Sources overlap","資料同源"):tr("Missing support","缺佐證");
   return `<span class="cell-day ${pair?"paired":shared?"echo":"gap"}" aria-label="${e(day+" · "+desc)}" role="img" title="${e(day+" · "+desc)}">
      <b>${pair?"✓":shared?"=":"?"}</b>${day.slice(5).replace("-","/")}</span>`;
 }).join("");
 const sources=t.supportingPairs.map(p=>[p.day,p.operator+" + "+p.reviewer]);
 const issue=t.exceptions.map(v=>`<div class="service-exception">
    <b>${e(tr("Exception in this interval","期間內有反例"))}</b>
    ${paragraph(v.from+" – "+v.through)}
    ${paragraph(v.contradicted?tr("The contrary record conflicts with paired statements covering the whole interval.",
      "該期間每天都有兩方佐證，與反面紀錄衝突。"):tr("The exact day is unresolved within the stated interval.","只能確認這段期間內有異議，無法指定某一天。"))}
    ${code(v.id)}</div>`).join("");
 const title=t.id==="rights"?tr("Who held the right?","誰有權使用？"):tr("Who received service?","實際提供給誰？");
 return `<section class="paper flow"><div class="tools"><h3>${title}</h3>${tag(t.state)}</div>
  ${paragraph(t.id==="rights"?tr("Only the named customer could use the reserved share.","預留的容量僅限指定客戶使用。"):
      tr("Nobody else received service from that share.","未以這份容量對其他對象提供服務。"))}
  <div class="service-strip">${strips}</div>
  <p class="small">${e(tr("✓ Paired evidence   ·   ? Missing   ·   = Shared source","✓ 雙方佐證　? 待補　= 同源"))}</p>
  ${issue}
  ${!flag&&t.missingDays.length?paragraph(t.sharedOriginDays.length?tr("An apparent second record repeats the source. Ask for independent evidence.",
   "第二份紀錄有相同來源，請另取獨立佐證。"):tr("Request a scoped confirmation for the missing days.","請就缺漏日期另取限定範圍的確認。")):""}
  ${t.checkInterestDays.length?paragraph(tr("A named participant or group is linked to the reviewer or source. Check the relationship and seek other evidence.",
    "覆核人或資料來源涉及已知參與方或同集團成員，請先核對關係並另取佐證。")):""}
  ${t.missingDays.length?paragraph(t.id==="rights"?tr("Ask the contract owner to cover every grant, even when unused.","請契約負責人確認全部授權，包含未使用的權利。"):
    tr("Ask for limited confirmation of any outside service. Leave out raw logs.","請向服務查核人員確認是否曾對外服務，無須索取原始紀錄。")):""}
  ${sources.length?expandable(tr("Daily references","逐日佐證編號"),dl(sources),mark(sources.length),false):""}</section>`;
}

async function serviceReview(){
 const name=state.service, saved=user.service;
 const lead=head(tr("Repeat order · Earlier service","追加訂單｜先前服務"),
    tr("Did another customer have a right to the same capacity?","其他客戶也有權使用這份容量嗎？"),
    tr("A fictional contract reserves part of a shared site for one customer. Before shipping more equipment, check two promises about that existing capacity.",
       "虛構契約在共用機房中為一位客戶預留部分容量。追加出貨前，先查這份既有容量所涉及的兩項承諾。"));
 const pick=`<div class="picker">${select("service",tr("Review file","審查資料"),options(catalog.services))}
   ${shortcuts("service",[["activity",tr("Activity alone","只有活動紀錄")],["use-only",tr("Use verified","已核實使用情形")],
    ["idle-right",tr("Unused right","閒置權利")],["gap",tr("One missing day","缺一天")],["interested",tr("Self-review","自行覆核")],["permitted",tr("Both verified","兩項均有佐證")]])}</div>`;
 const packet=saved?.packet??await api("service-example",{name});
 const form=isLocal?`<details id="service-edit"><summary>${tr("Change the fictional records","修改虛構紀錄")}</summary>
   <div class="inside"><form id="service-form" class="flow">
   ${note(tr("Use fictional data only. Try removing a supporting attestation or changing the pool. Keep original bindings intact.",
     "限用虛構資料。可移除一份佐證或更換容量編號，保留原始紀錄的適用範圍。"))}
   <label>${tr("Order, service period and attestations","訂單、服務期間及佐證")}
   <textarea id="serviceJson" rows="10" required spellcheck="false">${e(saved?.raw??JSON.stringify(packet,null,2))}</textarea></label>
   <button class="btn" type="submit">${tr("Review this file","覆核此檔")}</button>
   <p id="service-state" role="status">${saved?.dirty?tr("Recheck the edited file.","請重查修改後的資料。"):""}</p>
   </form></div></details>`:"";
 if(saved?.dirty)return lead+pick+form+'<div id="service-result" hidden></div>';
 const x=saved?.result??await api("service",{name}),m=x.mandate;
 const R=x.topics.rights,S=x.topics.service;
 const adverse=t=>["block","conflict"].includes(t.state);
 const why=!x.aligned?tr("Confirm the pool, customer and complete reporting period against the order.","先核對預留容量、客戶及完整服務期間是否與提案相符。"):
    adverse(R)&&S.state==="supported"?tr("An exception challenges exclusive rights. The two service records support a different promise. Resolve the contract issue first.",
    "雖有佐證顯示未對外服務，專屬使用權卻有異議。須先處理契約問題。"):
    adverse(S)||adverse(R)?tr("A contrary statement requires review. Check each period with the contract owner.",
    "有反面紀錄，須由契約負責人逐段核對。"):
    x.prior.handoff!=="human-review"?tr("The underlying order still requires attention. Service evidence cannot resolve a separate objection.",
    "原訂單仍有未決事項，服務佐證無法排除其他異議。"):
    R.checkInterestDays.length||S.checkInterestDays.length?tr("Check for a conflict of interest before relying on this confirmation.",
    "採信前須先排除利益衝突。"):
    R.state==="open"&&S.state==="supported"?tr("Evidence of use cannot exclude an unused right. Ask the contract owner about earlier grants.",
    "知道使用情形，仍無法排除閒置權利。請契約負責人查核先前授權。"):
    x.open.length?tr("Check the gaps in the earlier period. A device report cannot establish either promise.",
    "請查明先前期間的資料缺口。設備報告無法證明任何一項承諾。"):
    tr("Both promises have corroboration for this period. A person must decide whether to commit.",
    "該期間兩項承諾均有佐證。是否作出承諾仍由有權人員決定。");
 return lead+pick+form+`<div class="aside reverse" id="service-result"><div class="stack">
   ${outcome(x.handoff,x.asOf+" · "+x.order,why)}
   ${coverageRow(R)}${coverageRow(S)}
   <div class="paper flow"><div class="tools">${download("service-input",packet,tr("Synthetic input","虛構輸入"))}
   ${download("service-review",x,tr("Decision record","覆核紀錄"))}</div>
   ${jsonBox(tr("Inspect evidence and earlier findings","檢查佐證與前階段判斷"),x)}</div>
   </div><aside class="stack"><section class="dark flow">
   <div class="eyebrow">${tr("Repeat order","追加訂單")}</div><h2>${money(x.orderFaceMinor)}</h2>
   <p>${e(tr("Order face value. The possible loss is unknown.","訂單面額。可能損失未知。"))}</p></section>
   <section class="paper flow"><h3>${tr("Scope of the promise","承諾範圍")}</h3>
   ${dl([[tr("Share","預留容量"),m.pool],[tr("Site","機房"),m.site],[tr("Customer","客戶"),m.user],
    [tr("Starts","起日"),m.start],[tr("Ends","迄日"),m.end],[tr("Order alone","原訂單審查"),status(x.prior.handoff)]])}
   ${paragraph(tr("The review covers an earlier period. Verify reviewer independence and completeness separately.",
    "本次僅核對先前的服務期間。覆核人是否獨立、資料是否完整仍須另查。"))}</section>
   ${note(advisory(),true)}${go(tr("Compare the principal review","比較委託關係查核"),"principal")}</aside></div>`;
}
