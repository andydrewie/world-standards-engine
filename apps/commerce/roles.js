// Treat the merchant report as one input to a stricter local reconciliation.
// A different billing or delivery party is not a discrepancy by itself.
function resetRoles(){
 Object.assign(user,{roleResult:null,roleText:null,roleSaved:null,roleDirty:false});
}
async function transaction(){
 return tabs("fileType",[["review",tr("Order review","訂單覆核")],["fields",tr("Who was screened?","查過哪些人？")],["principal",tr("For whom?","為誰採購？")],["service",tr("Service rights","使用權")],["sequence",tr("Earlier filings","歷次送審")],["batch",tr("Shared balance","共用額度")],["values",tr("Amounts","金額核對")]])+
   (state.fileType==="service"?await serviceReview():state.fileType==="principal"?await principalReview():state.fileType==="values"?await valuationPage():state.fileType==="batch"?await batchScreen():state.fileType==="sequence"?await sequencePage():state.fileType==="fields"?await roleReview():await fileReview());
}
const fieldIssue=c=>({
 "inactive-target":tr("Check why the opinion names an inactive record.","核對覆核意見為何指向失效的紀錄。"),
 "proposal-mismatch":tr("Request the extract for this exact order revision.","請索取本次訂單版本的欄位紀錄。"),
 "confirm-identity":tr("Get the legal identity from an authorized record. An address alone is insufficient.","請用獲授權的紀錄確認法律身分，地址本身不足為據。"),
 "proposal-party-missing":tr("Reconcile the party named on the order.","請核實訂單應記載的對象。"),
 "separate-party-review":tr("The same ID appears in the reported blocked owner set or an associated ownership tier. Pause for a separate sanctions review of this participant. The identity check cannot settle this.","相同識別碼出現在所報受封鎖所有人清單或依持股推算的層級。先暫停，交制裁法務另查這名參與者。確認身分仍不足。"),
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
    ["minority",tr("1% owner","持股 1%")],["tier",tr("50% of processor","加工廠股權 50%")],
    ["below",tr("49.99% of processor","加工廠股權 49.99%")],["tenant",tr("Different user","使用者不符")],["new-site",tr("New site","新場址")]])}</div>`;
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

// A quantity consumed by a shipment replaces that reservation. The common
// snapshot has no authority to create, release or restore an entitlement.
async function batchPage(){
 const name=state.batch,saved=user.batch;
 const packet=saved?.packet??await api("batch-example",{name});
 const register=saved?.register??await api("batch-register",{name});
 const pretty=v=>typeof v==="string"?v:JSON.stringify(v,null,2);
 const intro=head(tr("Synthetic export · private register","虛構出口案｜內部登錄簿"),
   tr("Can both orders fit?","兩張訂單能一起出貨嗎？"),
   tr("Two teams can each see enough room for their own order. Check all pending requests against one balance before committing.",
   "兩個團隊可能各自看到足夠的額度。承諾交貨前，先把所有待審需求放在同一份餘額表上核對。"));
 const opts=`<div class="picker">${select("batch",tr("Which records are on file?","目前有哪些紀錄？"),options(catalog.balances))}
 ${shortcuts("batch",[["alone",tr("Larger order alone","只看大筆訂單")],["shared",tr("Both orders","合併訂單")],
    ["returned",tr("Goods returned","貨物已退回")],["released",tr("Unused space released","解除未用預留量")],
    ["value",tr("One cent over","超過一美分")]])}</div>`;
 const form=isLocal?`<details id="batch-edit"><summary>${tr("Check a synthetic file and receipt","核對自訂虛構資料與回執")}</summary>
 <div class="inside"><form id="batch-form" class="flow">
 ${note(tr("Supply a separately retained receipt. It pins the submitted file. It cannot expose a shipment missing from both records.",
    "提供另行保存的回執，用來確認送審內容。如果出貨紀錄在兩邊都遺漏，就查不出來。"))}
 <label>${tr("Orders and movement schedule","訂單及異動明細")}
 <textarea spellcheck="false" id="batchJson" rows="9" required>${e(pretty(packet))}</textarea></label>
 <label>${tr("Independent receipt","獨立保存的回執")}
 <textarea spellcheck="false" id="bookJson" rows="4" required>${e(pretty(register))}</textarea></label>
 <button class="btn" type="submit">${tr("Check the balance","核對可用餘額")}</button>
 <p id="batch-state" role="status">${saved?.dirty?tr("Unsubmitted changes","變更尚未送出"):""}</p></form></div></details>`:"";
 if(saved?.dirty)return intro+opts+form+'<div id="batch-result" hidden></div>';
 const v=saved?.result??await api("batch",{name}), b=v.balance;
 const summary=({
  shared:tr("Each team sees 800 devices available. Together they need 801. The batch exceeds the internal limit by one device and US$5,000.",
           "兩個團隊各自看到可用 800 台，合計卻要 801 台。整批超出內部限額一台及 5,000 美元。"),
  alone:tr("The larger request exactly uses both balances. A referral alone reserves nothing.",
           "較大的一筆剛好用完兩種額度。送審不會預留額度。"),
  quantity:tr("The value fits. The count exceeds the limit by one device.","金額符合要求，但數量多一台。"),
  value:tr("The quantity fits. The combined value exceeds the limit by one cent.","數量剛好符合，合計金額超出一美分。"),
  released:tr("399 devices shipped. A verified cancellation removes the last reserved unit. The next 801 now fit.",
    "已出貨 399 台。剩餘一台的預留量經核實已撤銷，下一批 801 台恰好符合。"),
  converted:tr("399 shipped and one remains reserved. The original booking still accounts for 400 devices.",
    "已出貨 399 台，仍預留一台。原先登錄的 400 台仍須全數計入。"),
  returned:tr("A physical return does not replenish the balance in this policy. Obtain a separate rights review.",
           "依本案政策，退回實物不會恢復可用額度。應另行查明相關權利。"),
  "second-limit":tr("The grant has room. The company set a lower limit.","許可額度足夠，公司另有較低上限。"),
  overlap:tr("A serial appears in both orders. Reconcile the physical allocation.","兩張訂單包含同一序號。應先查清實際配貨。"),
  "new-user":tr("The new user falls outside the recorded scope. Obtain an updated examination.",
    "新使用者不在原紀錄範圍內，須重新查核。"),
  denied:tr("A refusal still stops the proposal even with room in the register.","即使登錄簿有餘額，許可遭拒仍須暫停。"),
  restricted:tr("The end-use file remains unavailable.","仍無法查閱最終用途檔案。"),
  stale:tr("Obtain a current register before relying on these figures.","須先取得最新登錄簿才可採用這些數字。"),
  unconfirmed:tr("An unconfirmed prior shipment could change the figures. Check the original movement record.",
                "前一批尚未獲證實，可能影響試算。請查出貨原始紀錄。"),
  "unverified-value":tr("An invoice alone cannot establish the value charged against this line.",
                "僅憑發票無法確定應扣抵多少許可金額。")
 })[name];
 const volume=(u,c)=>Number(u).toLocaleString("en-US")+tr(Math.abs(u)===1?" device":" devices"," 台")+" · "+money(c);
 const table=b.limits.map(item=>`<div class="record flow"><h3>${e(item.key==="grant"?tr("Grant line","許可項次"):item.key)}</h3>
    ${dl([[tr("Stipulated limits","指定上限"),volume(item.units.limit,item.cents.limit)],
          [tr("After earlier use","扣除先前用量後"),volume(item.units.before,item.cents.before)],
          [tr("This batch","本次申請"),volume(b.requested.units,b.requested.cents)],
          [tr("After both deductions","兩者扣除後"),volume(item.units.after,item.cents.after)]])}</div>`).join("");
 const other=v.orders.map(r=>`<div class="record flow"><div class="row"><strong>${e(r.order)}</strong>${tag(r.handoff)}</div>
 ${dl([[tr("Shipment","出貨"),r.move],[tr("Line value","扣抵金額"),money(r.allocatedValueMinor)],
 [tr("Trade issues","交易待辦"),listText([...r.blocking,...r.open])]])}</div>`).join("");
 return intro+opts+form+`<div id="batch-result" class="aside reverse">
 <div class="stack">
 ${outcome(v.handoff,v.asOf+" · "+e(v.line.instrument),
    saved?tr("Review this batch against the supplied record. Check each unresolved condition.","請依所附紀錄核對這批申請，逐項檢查未決條件。"):summary)}
 <div class="paper flow"><h3>${tr("Conditional arithmetic","有前提的試算")}</h3>
 ${table}${dl([[tr("Stops","停止原因"),listText(v.blocking)],[tr("Still open","待補查"),listText(v.open)]])}</div>
 ${note(tr("One line, whole devices and reviewed US dollar values. This fictional company permits no overage. Check the actual instrument and refresh the ledger. Nothing was reserved.",
 "單一項次，採用整台數與覆核過的美元金額。本虛構公司不容許超額。請核對實際許可及最新登錄狀態，這次覆核未預留額度。"),true)}
 <div class="paper flow"><div class="tools">${download("batch",packet,tr("Requests and book","申請與登錄紀錄"))}
 ${download("receipt",register,tr("Receipt","回執"))}${download("review",v,tr("Result","結果"))}</div>
 ${jsonBox(tr("Inspect internal result","檢視內部結果"),v)}</div>
 </div><aside class="stack"><div class="paper flow"><h3>${tr("Order review alone","分別覆核訂單")}</h3>${other}</div>
 ${go(tr("Check the source amounts","核對原始金額"),"amounts")}
 ${go(tr("See the two-order example","看兩張訂單的圖解"),"balance")}</aside></div>`;
}
