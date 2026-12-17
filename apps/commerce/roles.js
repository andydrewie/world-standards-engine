// Treat the merchant report as one input to a stricter local reconciliation.
// A different billing or delivery party is not a discrepancy by itself.
function resetRoles(){
 Object.assign(user,{roleResult:null,roleText:null,roleSaved:null,roleDirty:false});
}
async function transaction(){
 return tabs("fileType",[["review",tr("Order review","訂單覆核")],["fields",tr("Who was screened?","查過哪些人？")],["sequence",tr("Earlier filings","歷次送審")]])+
   (state.fileType==="sequence"?await sequencePage():state.fileType==="fields"?await roleReview():await fileReview());
}
const fieldIssue=c=>({
 "inactive-target":tr("Check why the opinion names an inactive record.","核對覆核意見為何指向失效的紀錄。"),
 "proposal-mismatch":tr("Request the extract for this exact order revision.","請索取本次訂單版本的欄位紀錄。"),
 "confirm-identity":tr("Get the legal identity from an authorized record. An address alone is insufficient.","請用獲授權的紀錄確認法律身分，地址本身不足為據。"),
 "proposal-party-missing":tr("Reconcile the party named on the order.","請核實訂單應記載的對象。"),
 "role-disagreement":tr("The submitted party differs from the one on the order. Reconcile the change.","所報對象與訂單所載不符，須查明變更。"),
 "opinion-mismatch":tr("The opinion predates the field or covers a different version or site. Ask for a fresh check.","覆核早於欄位紀錄，或適用其他版本或場址，須重新查核。"),
 "internal-stop":tr("An objection to this exact record remains. Confirm who can resolve it.","這筆紀錄仍有暫停指示，請確認誰有權處理。"),
 inquiry:tr("Ask the reviewer to resolve the outstanding question.","請覆核人員釐清尚未解決的問題。"),
 "missing-review":tr("Obtain a current, independent review of this role and site.","針對這個角色與場址，取得現行有效的獨立查核。"),
 "missing-source":tr("Obtain the authorized source record for this role.","請取得該角色獲授權的來源紀錄。"),
 "conflicting-assignments":tr("Reconcile competing assignments or review split deliveries separately.","釐清指派衝突。分批交貨請分案審查。")
})[c]||c;
function roleCard(x,people){
 const issue=[...x.blocking,...x.open];
 const owner=tr(x.owner,({"Sales":"業務","Receivables":"應收帳款","Treasury":"財務","Logistics":"物流",
   "Production":"生產","Legal":"法務","Operations":"營運","Access control":"權限管理","Compliance":"法遵"})[x.owner]);
 const party=n=>people.get(n)||tr("Identity unresolved","身分待查");
 const body=issue.map(i=>paragraph(fieldIssue(i.code))).join("")+
  (x.proposalRole?dl([[tr("Order names","訂單載明"),party(x.expected)]]):
  paragraph(tr("This role can differ from the buyer. Check it separately.","此角色可與買方不同，須單獨查核。")))+
  x.active.map(({record:r,opinions})=>`<div class="record">
   <div class="small">${e(r.id)} · ${e(r.known)}</div>
   ${dl([[tr("Filed party","所報對象"),party(r.party)],[tr("Site","場址"),r.site],
   [tr("Source","來源"),r.origin]])}
   ${opinions.map(c=>`<div class="small">${e(c.reviewer)} · ${e(c.known)} · <b>${e(({
      clear:tr("Reviewed","已查核"),stop:tr("Stop","暫停"),question:tr("Question","待查")})[c.result])}</b></div>`).join("")}</div>`).join("")+
  `<p class="small">${e(tr("Responsible team","負責單位"))} · ${e(owner)} · ${code(x.field)}</p>`;
 return expandable(local(x),body,tag(x.state),issue.length>0);
}
async function roleReview(){
 const name=state.role, packet=await api("role-example",{name});
 const file=user.roleSaved??packet;
 const r=user.roleResult||await api("roles",{name});
 const people=new Map(r.merchant.entities.map(o=>[o.id,o.label]));
 const labels=keys=>keys.map(k=>local(r.slots[k]));
 const picker=`<div class="picker">${select("role",tr("Source records","來源紀錄"),options(catalog.roles))}
   ${shortcuts("role",[["order",tr("Complete","齊全")],["address",tr("Address only","只有地址")],
    ["processor",tr("Missing review","漏查")],["alert",tr("Credit alert","授信警訊")],
    ["tenant",tr("Different user","使用者不符")],["new-site",tr("New site","新場址")]])}</div>`;
 const issues=Object.values(r.slots).filter(x=>x.state!=="supported");
 const notes=[r.blocking.length?tr("Pause for ","須暫停查核的角色：")+listText(labels(r.blocking)):"",
   r.open.length?tr("Missing or disputed evidence for ","佐證待補或有異議：")+listText(labels(r.open)):"",
   r.unplacedReviews.length?tr("One or more reviews lack a usable field.","有無法對應有效欄位的覆核意見。"):""].filter(Boolean);
 const editor=isLocal?`<details class="leading" ${user.roleDirty?"open":""}><summary>${tr("Edit the source extract and order","編輯來源紀錄與訂單")}</summary>
 <div class="inside"><form id="role-form" class="flow"><label>${tr("Fictional JSON only. An edit does not refresh the underlying review.","只用虛構 JSON。編輯後，原始覆核不會自動更新。")}
 <textarea id="roleJson" rows="12" required spellcheck="false">${e(user.roleText??JSON.stringify(packet,null,2))}</textarea></label>
 <button class="btn">${tr("Recheck all roles","重新查核所有角色")}</button>
 <p id="role-state" role="status"></p></form></div></details>`:"";
 return head(tr("Authorized records · Fictional export","獲准查閱的紀錄｜模擬出口"),
  tr("Did the buyer check miss a factory?","查過買方，卻漏了加工廠？"),
  tr("Compare an order with the parties named by the warehouse, credit team and service operator. A different billing party may be legitimate. A missed check still needs a response.","將訂單與倉儲、授信及營運團隊的紀錄比對。帳單受方與買方不同可能合理，漏查的角色仍須補查。"))+picker+
  (user.roleDirty||user.roleResult?btn("resetRoles",tr("Restore example","恢復範例"),"textlink"):"")+
  `<div id="roles-result" ${user.roleDirty?"hidden":""}>
    <div class="aside reverse"><div class="stack">
    ${outcome(r.handoff,tr("Combined review","合併覆核")+" · "+r.asOf,
     notes.join(" · ")||tr("The ten role checks add no objection. The order still needs its own review.","十項角色查核未增加異議。訂單仍須另外覆核。"))}
    <div class="paper flow"><h3>${tr("Fields and opinions","欄位與覆核意見")}</h3>
    ${issues.map(x=>roleCard(x,people)).join("")}
    ${Object.values(r.slots).filter(x=>x.state==="supported").map(x=>roleCard(x,people)).join("")}</div></div>
    <aside class="stack"><section class="dark flow"><div class="eyebrow">${tr("Order alone","單看訂單")} · ${e(r.merchant.proposal.order)}</div>
     <h2>${e(status(r.merchantHandoff))}</h2>
     <p>${e(r.merchantHandoff==="human-review"?tr("The submitted file says the parties were checked. Confirm the exact roles that reached the reviewer.","訂單記載已查核交易各方。仍須核對實際送審的角色。"):
     tr("The underlying order has its own unresolved issues. Inspect the order even if the role checks are complete.","訂單本身仍有未決事項。即使各角色均已查核，仍須覆核訂單。"))}</p>
     <div class="small">${e(listText([...r.merchant.blocking,...r.merchant.open]))}</div></section>
     ${note(tr("An omitted firm can remain invisible. Reconcile the actual source columns and any prior objections. This review never queries restriction lists or authorizes shipment.","未入檔的企業可能仍無法辨識。請核對實際來源欄位及先前異議。本覆核不連線查詢限制名單，也不授權出貨。"))}
     ${illustration("roles")}</aside></div>
     <div class="leading">${jsonBox(tr("Internal assessment","內部評估"),r)}</div>
     <p class="small">${tr("Internal only. The original file can include later entries. Keep inputs and digests private.","限內部使用。原始檔可能含日後的紀錄。請保密輸入及摘要雜湊值。")}</p>
     <div class="tools">${download("source-fields",file,tr("Input","輸入檔"))}${download("role-review",r,tr("Internal results","內部評估結果"))}</div>
    </div>`+editor;
}


// Keep the register separate from the submitted records. Never rebuild a
// missing or mismatched register from a user's proposed text.
async function sequencePage(){
 const name=state.sequence, saved=user.holder;
 const packet=saved?.packet??await api("sequence-example",{name});
 const register=saved?.register??await api("sequence-register",{name});
 const intro=head(tr("One file · multiple revisions","同一提案，歷次送審"),
   tr("Does the earlier payment still count?","先前付款要計入嗎？"),
   tr("A US$50,000 invoice predates a payment. Review the whole file, then try a smaller draw or verify a correction.",
      "原始發票為 50,000 美元，之後已有付款。先比對各版資料，再試算降低金額或核實更正的結果。"));
 const opts=`<div class="picker">${select("sequence",tr("Fictional case","虛構案例"),options(catalog.sequences))}
    ${shortcuts("sequence",[["gap",tr("Older invoice","付款前的發票")],["trim",tr("Reduce by 1¢","少付一美分")],
        ["correction",tr("Verified correction","核實更正")]])}</div>`;
 const pretty=v=>typeof v==="string"?v:JSON.stringify(v,null,2);
 const form=isLocal?`<details id="holder"><summary>${tr("Review your own synthetic sequence","比對自訂的虛構歷次紀錄")}</summary>
 <div class="inside"><form id="sequence-form" class="flow">
 ${note(tr("Use the separately kept register. A digest cannot show whether an event was ever filed. The example register is illustrative.",
    "須使用另行保管的登錄簿。摘要無法證明所有事件均已登錄。此處的登錄簿僅為示例。"))}
 <label>${tr("One proposal, earliest version first","同一提案，最早版本在前")}
 <textarea spellcheck="false" id="sequenceJson" rows="9" required>${e(pretty(packet))}</textarea></label>
 <label>${tr("External digest list, including this revision","外部摘要清單，含本次版本")}
 <textarea spellcheck="false" id="registerJson" rows="4" required>${e(pretty(register))}</textarea></label>
 <button type="submit" class="btn">${tr("Check the register","比對登錄簿")}</button>
 <p id="sequence-state" role="status">${saved?.dirty?tr("Unsubmitted changes","變更尚未送出"):""}</p></form></div></details>`:"";
 if(saved?.dirty)return intro+opts+form+'<div id="sequence-result" hidden></div>';
 const v=saved?.result??await api("sequence",{name});
 const r=v.current;
 const explanation=saved?tr("Review every unresolved item before relying on a prior version.","依賴先前版本前，請查明所有未解事項。"):({
    gap:tr("The last two files support US$35,000. Revision 1 recorded US$15,000.01 already paid. That leaves US$34,999.99.",
       "最後兩版資料均支持申請 35,000 美元，但第一版已列付款 15,000.01 美元，只剩 34,999.99 美元。"),
    trim:tr("The revised request uses the remaining US$34,999.99 and the payment record.",
       "本次依付款紀錄，只申請剩餘的 34,999.99 美元。"),
    correction:tr("A later independent examination corrects the earlier entry. The cash limit still applies.",
       "後續獨立查核更正先前的紀錄。現金限額依然適用。")
 })[name];
 const comparisons=v.comparisons.map(item=>{
   const p=item.prior;
   return `<div class="record flow"><div class="row"><strong>r${p.revision} → r${r.proposal.revision}</strong> ${tag(item.handoff)}</div>
    ${dl([[tr("Earlier file","先前資料"),p.asOf],[tr("Earlier request","先前申請"),money(p.amountMinor)],
        ...(p.unpaidMinor==null?[]:[[tr("Recorded balance","當時未付餘額"),money(p.unpaidMinor)]]),
        [tr("Pair alone","單次比對"),listText(item.unresolvedHistory)],
        ...(Object.keys(item.disposition.reconciled).length?[[tr("Reconciled later","其後解決"),listText(Object.keys(item.disposition.reconciled))]]:[]),
        [tr("Still unresolved","尚未解決"),listText(item.disposition.remaining)]])}</div>`;
 }).join("");
 return intro+opts+form+`<div id="sequence-result" class="aside reverse"><div class="stack">
   ${outcome(v.handoff,tr("Full register","全部紀錄")+" · "+e(v.case)+" · r"+r.proposal.revision,explanation)}
   <div class="paper flow">
    ${dl([[tr("Current request","本次申請"),money(r.proposal.amountMinor)],
     [tr("This version alone","單看本次"),status(r.handoff)],
     [tr("Last two only","只比對最後兩版"),v.comparisons.length?status(v.latestPair):"—"],
     [tr("All versions","比對全部版本"),status(v.handoff)],
     [tr("Earlier stops","先前未解限制"),listText(v.blockingHistory)],
     [tr("Earlier questions","先前待補資料"),listText(v.openHistory)],
     [tr("Current issues","本次疑義"),listText([...r.blocking,...r.open])]])}
    ${note(advisory())}</div>
   <div class="paper flow"><h3>${tr("Internal records","內部檔案")}</h3>
   <div class="tools">${download("sequence",packet,tr("Revisions","歷次提案"))}
   ${download("register",register,tr("Register","登錄簿"))}${download("review",v,tr("Result","覆核結果"))}</div>
   ${jsonBox(tr("Comparison and current findings","歷次比對與本次結果"),v)}</div>
 </div><aside class="stack"><div class="paper flow"><h3>${tr("Each record against the request","各版資料與本次申請比對")}</h3>${comparisons}</div>
 ${note(tr("The register must be complete. If an earlier file and its register entry both disappear, this check can miss a payment.",
           "登錄簿須完整。若先前文件與登錄資料同時遺失，這項查核可能漏掉付款。"),true)}</aside></div>`;
}
