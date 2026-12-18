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

function serviceCaveats(x){
 const notices=[];
 if(x.operatorRoleDisputes.length)notices.push(note(tr("An operator filed an adverse statement as a reviewer. Confirm the issuer role and resolve the objection.",
   "營運方以覆核人身分提出反面紀錄。須核實其角色並處理異議。")+" "+x.operatorRoleDisputes.join(", "),true));
 if(x.knownAfterExpiry.length)notices.push(note(tr("Learned after expiry. Check the timing. An old unfavorable report can still require a pause.",
   "逾期才得知，須查清時序。較早的反面紀錄仍可能使交易暫緩。")+" "+x.knownAfterExpiry.join(", "),true));
 return notices.join("");
}

async function serviceReview(){
 if(state.poolMode==="continuation")return continuationPage();
 if(state.poolMode==="objection")return objectionPage();
 const name=state.service, saved=user.service;
 const lead=head(tr("Repeat order · Earlier service","追加訂單｜先前服務"),
    tr("Did another customer have a right to the same capacity?","其他客戶也有權使用這份容量嗎？"),
    tr("A fictional contract reserves part of a shared site for one customer. Before shipping more equipment, check two promises about that existing capacity.",
       "虛構契約在共用機房中為一位客戶預留部分容量。追加出貨前，先查這份既有容量所涉及的兩項承諾。"));
 const pick=`<div class="picker">${select("service",tr("Review file","審查資料"),options(catalog.services))}
   ${shortcuts("service",[["activity",tr("Activity alone","只有活動紀錄")],["use-only",tr("Use verified","已核實使用情形")],
    ["idle-right",tr("Unused right","閒置權利")],["gap",tr("One missing day","缺一天")],["interested",tr("Self-review","自行覆核")],["permitted",tr("Both verified","兩項均有佐證")]])}
   <div class="tools">${go(tr("Does removing access end service?","關閉權限就代表服務結束了嗎？"),"continuation")}
   ${go(tr("What if the objection disappears?","異議從檔案中消失了呢？"),"objection")}</div></div>`;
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
   ${serviceCaveats(x)}${coverageRow(R)}${coverageRow(S)}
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

// Private capacity review. An admission is actual allocation on the named
// slice. A launch entitlement alone never counts as admission.
function poolStatement(row,record){
 const meanings={present:tr("Present","有"),absent:tr("Absent","無"),unknown:tr("Unknown","不明")};
 const title={operator:tr("Operator","營運方"),reviewer:tr("Second witness","第二佐證方")}[record.role];
 const state={
   "mandate-mismatch":tr("Unusable for this order","不適用於此訂單"),
   "different-scope":tr("Different scope","適用範圍不同"),
   "outside-period":tr("Different period","期間不符"),
   "premature-opinion":tr("Issued before the interval closed","觀察期尚未結束便出具意見"),
   "unconfirmed-issuer":tr("Check issuer","出具方待查"),
   inconclusive:tr("Incomplete coverage","覆蓋不全"),
   exception:tr("Outside allocation reported","通報有其他帳戶獲分配"),
   expired:tr("Expired","已過期"),"check-interest":tr("Review possible interest","須查利益關係"),
   current:tr("Reports no outside allocation","通報未分配給其他帳戶"),
 }[row.admission];
 const keys=[
  [tr("Could launch","可啟動新執行個體"),row.launchAccess],
  [tr("Already allocated at opening","期初已有分配"),row.signals.opening],
  [tr("Admitted on a new launch","啟動時轉入"),row.signals.launches],
  [tr("Running instance attached","既有執行個體轉入"),row.signals.attachments],
  [tr("Any other admission","其他分配途徑"),row.signals.other],
  [tr("Still allocated at close","期末仍有分配"),row.signals.closing]];
 return `<section class="paper flow pool-witness">
   <div class="eyebrow">${e(title)} · ${e(record.issuer)}</div>
   <h3>${e(state)}</h3>
   <div class="small">${e(record.from)} → ${e(record.through)}</div>
   <dl class="pool-steps">${keys.map(([k,v],i)=>`<div class="${i===0?"context":v}"><dt>${e(k)}</dt><dd>${e(meanings[v])}</dd></div>`).join("")}</dl>
   ${row.inconsistent?note(tr("A closing allocation contradicts the reported opening and admissions. Challenge the statement.",
     "期末已有分配，卻與期初及期間的紀錄矛盾。須向出具方查證。"),true):""}
   <div class="small">${e(tr("Known on","得知日"))} ${e(record.known)} · ${code(row.id)}</div></section>`;
}

async function continuationPage(){
 const name=state.continuation, saved=user.continuation;
 const lead=head(tr("Capacity review · Synthetic order","預留容量查核｜虛構訂單"),
      tr("Did service end when access changed?","關閉權限，服務就結束了嗎？"),
      tr("An existing allocation can continue. An instance that was already running can enter a reservation without a new launch. Check the earlier promise before sending more equipment.",
         "原有的容量分配可能持續。既有的執行個體也可能直接轉入預留容量，沒有重新啟動。追加出貨前，先查清楚先前的承諾。"));
 const pick=`<div class="picker">${select("continuation",tr("Earlier capacity","先前容量"),options(catalog.continuations))}
   ${shortcuts("continuation",[
     ["withdrawn",tr("Launch disabled","停用新啟動")],["continuing",tr("Still allocated","原分配持續")],
     ["attached",tr("Moved in","中途轉入")],["cleared",tr("All paths checked","逐項查明")]])}
   <div class="tools">${go(tr("Check the underlying rights","核對既有權利"),"service")}
   ${go(tr("What if the objection disappears?","異議從檔案中消失了呢？"),"objection")}</div></div>`;
 const packet=saved?.packet??await api("continuation-example",{name});
 const form=isLocal?`<details id="continuation-edit"><summary>${tr("Change the evidence","修改佐證")}</summary>
  <div class="inside"><form id="continuation-form" class="flow">
    ${note(tr("Use fictional data only. In All paths checked, change attachments from absent to unknown for one witness. Does launch access change the result?",
     "僅限虛構資料。選「逐項查明」，把一方的 attachments 從 absent 改為 unknown。再試著改變啟動權限，結果會不同嗎？"))}
    <label>${tr("Order and scoped observations","訂單與指定範圍的佐證")}
     <textarea id="continuationJson" rows="12" required spellcheck="false">${e(saved?.raw??JSON.stringify(packet,null,2))}</textarea></label>
    <button class="btn" type="submit">${tr("Review changes","重新覆核")}</button>
    <p id="continuation-state" role="status">${saved?.dirty?tr("Recheck the edited file.","請重查修改後的資料。"):""}</p>
  </form></div></details>`:"";
 if(saved?.dirty)return lead+pick+form+'<div id="continuation-result" hidden></div>';
 const r=saved?.result??await api("continuation",{name}),x=r.review,m=x.mandate;
 const R=x.topics.rights,S=x.topics.service;
 const adverse=t=>["block","conflict"].includes(t.state);
 const a=r.observations.filter(k=>k.admission==="exception");
 const why=!x.aligned?tr("Match the reservation, user and reporting period to this order first.","先查預留容量、使用者及期間是否符合本筆訂單。"):
    x.handoff==="reassess"?tr("The decision date has passed. Reassess the current proposal.","已過決策日，請重查目前提案。"):
    a.some(k=>k.inconsistent)?tr("The closing report contradicts the other entries. Resolve the discrepancy before committing.","期末通報與其他分項矛盾。先查明原因，再考慮承諾。"):
    S.state==="conflict"?tr("A contrary statement remains in the file. A new favorable statement cannot settle it.","仍有異議。新的正面證明不足以消除原紀錄。"):
    a.some(k=>k.signals.opening==="present")?tr("Another account had an allocation at the start. Disabling new launches does not end an existing allocation.","期初已分配給其他帳戶。停用新啟動權限無法終止原分配。"):
    a.some(k=>k.signals.attachments==="present")?tr("A running instance entered the reservation. Quiet snapshots at the ends would miss it.","既有執行個體在期間內轉入。只查期初和期末會漏掉這筆分配。"):
    adverse(S)?tr("There is a reported outside allocation. Resolve the exception.","有其他帳戶獲分配的通報。請釐清異議。"):
    adverse(R)?tr("The contract issue stands even if no other account received capacity.","即使沒有其他帳戶獲分配，權利爭議仍須處理。"):
    x.prior.handoff!=="human-review"?tr("The order still needs attention beyond the earlier service checks.","訂單本身仍有事項待處理。"):
    S.sharedOriginDays.length?tr("Two statements trace back to the same record. Seek independent support.","兩份意見追溯到同一份紀錄。請另取獨立佐證。"):
    x.open.length?tr("Confirm the opening allocation and all ways in. Review the contract separately. A permissions change alone leaves the question open.","查清期初分配與所有轉入途徑，另查合約。只看權限變更仍無法判定。"):
    tr("Both promises have support. Route the proposal for human judgment.","兩項承諾均有佐證。轉交有權人員判斷。");
 const cards=r.observations.map(row=>poolStatement(row,x.records.find(a=>a.id===row.id)??row)).join("");
 return lead+pick+form+`<div class="stack" id="continuation-result">
  ${outcome(x.handoff,x.asOf+" · "+x.order+" · "+money(x.orderFaceMinor),why)}
  ${serviceCaveats(x)}
  <section class="flow">
   ${subhead(tr("What the witnesses reported","雙方的通報內容"),
    tr("Each row concerns other accounts on this slice. An allocation counts even when idle. Permission to launch is context only.",
       "各項只查其他帳戶在此預留容量的情形。即使閒置也算分配。啟動權限僅供參考。"))}
   <div class="pool-pair">${cards||note(tr("No statements available in this view.","此查閱範圍內沒有可用的通報。"))}</div>
  </section>
  <div class="aside reverse"><div class="stack">${coverageRow(R)}${coverageRow(S)}</div>
   <aside class="paper flow"><h3>${tr("Limits of this review","本次查核限制")}</h3>
    ${dl([[tr("Reservation","預留容量"),m.pool],[tr("From","起日"),m.start],[tr("Through","迄日"),m.end],
     [tr("Order alone","原訂單審查"),status(x.prior.handoff)]])}
    ${paragraph(tr("The operator and reviewer must account for every way in. A hidden allocation can survive both checks. The order amount is not a loss estimate.",
     "營運方與查核方須涵蓋所有轉入途徑。兩方都漏報的分配仍可能未被發現。訂單面額不代表損失。"))}
    ${note(advisory(),true)}</aside></div>
  <div class="paper flow">${note(tr("Internal only. The original input can include restricted material. Do not forward it.",
    "限內部使用。原始輸入可能包含限制查閱的內容，請勿轉寄。"))}
    <div class="tools">${download("continuation-input",packet,tr("Original synthetic input","原始虛構輸入"))}
    ${download("continuation-review",r,tr("Internal review","內部覆核結果"))}</div>
    ${jsonBox(tr("Inspect the full decision record","查看完整決策紀錄"),r)}
  </div></div>`;
}

// Only synthetic named cases enter this view. The desk cannot submit a
// journal or a checkpoint. Do not reconstruct private metadata from a result.
async function objectionPage(){
 const name=state.objection, r=await api("objection",{name});
 const lead=head(tr("Repeat order · Fictional exercise","追加訂單｜虛構演練"),
   tr("The objection disappeared. Can the order proceed?","看不見異議了。訂單就能繼續嗎？"),
   tr("An exporter loses access to a report about earlier service. The custodian may have separate permission to record that a dispute is still open.",
      "出口商無法再查閱先前的服務報告。保管人可能另有權限，登記這筆訂單仍有未決異議。"));
 const pick=`<div class="picker">${select("objection",tr("Fictional history","虛構歷程"),options(catalog.objections))}
   ${shortcuts("objection",[
     ["visible",tr("1 · Report visible","1｜看得到報告")],["removed",tr("2 · Access lost","2｜撤回權限")],
     ["pending",tr("3 · Sent","3｜已送出")],["resolved",tr("4 · Accepted","4｜已接受")],
     ["reopened",tr("5 · Challenged","5｜再提異議")]])}</div>`;
 const statusText={
   clear:tr("No open objection on record","登記簿中無未決異議"),
   outstanding:tr("Unresolved for this order","此訂單仍有未決異議"),
   unavailable:tr("History cannot be verified","無法核實歷史紀錄"),
   defective:tr("Register needs reconciliation","登記紀錄有誤，須釐清")
 }[r.history.state];
 const why=r.history.stop?
   tr("An earlier objection still blocks this version of the order. Ask the custodian to reconcile the record.",
      "先前的異議仍使這版訂單暫緩。請保管人核對登記紀錄。"):
   r.currentHandoff==="hold-proposal"?
    tr("A current objection stands on its own. A clear register cannot lift it.",
       "本次資料本身就有異議。即使登記簿沒有未決案件，也不能放行。"):
   r.history.state!=="clear"?
    tr("Ask for an authorized status check. No one can infer the answer from the missing report.",
       "請有權限的人員查明狀態。無法從一份看不見的報告推論結果。"):
   r.currentHandoff==="human-review"?
    tr("The register and current assessment both support a referral. An authorized person decides.",
       "登記紀錄和本次審查均支持送審，由獲授權人員另行決定。"):
    tr("The register cannot supply missing evidence for the current review.",
       "登記簿無法補足本次審查缺少的證據。");
 return lead+pick+`<div class="stack" id="objection-result">
  ${outcome(r.handoff,r.order+" · "+r.asOf,why)}
  <div class="pool-pair"><section class="paper flow">
  <div class="small">${tr("Current file alone","只看本次檔案")}</div>
  <h3 id="snapshot-status">${e(status(r.currentHandoff))}</h3>
  ${paragraph(tr("The same current file appears in steps 2 to 5. Compare the handoffs above.",
    "第 2 至第 5 步的本次檔案完全相同。請比較上方處置結果。"))}</section>
  <section class="paper flow">
  <div class="small">${tr("Separate review history","另行查核的歷史紀錄")}</div>
  <h3 id="register-status">${e(statusText)}</h3>
  ${paragraph(tr("A reviewer proposes a correction. The order desk must accept it for these exact terms. A new challenge reopens the dispute.",
    "覆核人提出更正後，訂單部門須就相同條件確認接受。若有新的異議，須重啟審查。"))}
  </section></div>
  <section class="paper flow">
   <h3>${tr("What the order desk receives","訂單部門收到的內容")}</h3>
   ${paragraph(tr("Only a status is returned from the register. Even this reveals information. Keep it internal. A missing entry or a restored old copy can defeat this check.",
      "登記簿只回傳狀態。即使如此，仍可能透露資訊，僅供內部使用。漏登或還原舊版可能使查核失效。"))}
   ${note(advisory(),true)}
   <div class="tools">${download("objection-status",r,tr("Save internal review","儲存內部審查結果"))}
     ${go(tr("Review the original promises","查核原承諾"),"service")}</div>
   ${jsonBox(tr("Inspect the internal response","查看內部回覆"),r)}
  </section></div>`;
}
