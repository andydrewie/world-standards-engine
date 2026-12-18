// Keep the complete profile in JSON. Present the decisive mismatch first.
async function valuationPage(){
 const name=state.price, saved=user.pricing;
 const packet=saved?.packet??await api("values-example",{name});
 const register=saved?.register??await api("values-register",{name});
 const pretty=v=>typeof v==="string"?v:JSON.stringify(v,null,2);
 const intro=head(tr("Fictional export · Source records","虛構出口案｜核對來源"),
   tr("Can the total be right and both entries wrong?","總額正確，兩筆卻都錯了？"),
   tr("Compare the amount assigned to each shipment with the holder’s ledger. The invoice, port value and amount charged to a license can all differ.",
   "逐批比對原始計價資料與登錄簿。發票總額、出口地價值和實際動用的許可額度可能各不相同。"));
 const opts=`<div class="picker">${select("price",tr("Which file should we check?","比較哪些資料？"),options(catalog.valuations))}
 ${shortcuts("price",[["offset",tr("Offsetting errors","差額互抵")],["matched",tr("Reconciled","逐筆相符")],
    ["under",tr("One cent short","少一美分")],["missing",tr("No receipt","缺回執")],
    ["overdue",tr("Too late","逾時")]])}</div>`;
 const form=isLocal?`<details id="pricing-edit"><summary>${tr("Check a synthetic source file","核對自訂的虛構資料")}</summary>
 <div class="inside"><form id="price-form" class="flow">
 ${note(tr("Use fictional business records and a separately retained reference. Never supply official export filings or customer information.",
    "僅用虛構商務紀錄及另存的核對資料。請勿輸入正式出口申報內容或客戶資料。"))}
 <label>${tr("Inspection and proposed orders","內部覆核資料與訂單")}
 <textarea spellcheck="false" id="priceJson" rows="8" required>${e(pretty(packet))}</textarea></label>
 <label>${tr("Independent reference pair","兩份外部核對摘要")}
 <textarea spellcheck="false" id="priceReceipt" rows="4" required>${e(pretty(register))}</textarea></label>
 <button class="btn" type="submit">${tr("Check these records","核對這些紀錄")}</button>
 <p id="price-state" role="status">${saved?.dirty?tr("Unsubmitted changes","變更尚未送出"):""}</p></form></div></details>`:"";
 if(saved?.dirty)return intro+opts+form+'<div id="price-result" hidden></div>';
 const v=saved?.result??await api("values",{name}), c=v.comparison;
 const summary=saved?tr("Follow the issues below to review the supplied record.","請依下方提示核對送審紀錄。"):({
  offset:tr("Both records total US$10,000. One movement is US$1 high, the other US$1 low. Reconcile the two allocations before relying on the balance.",
            "兩份紀錄合計都是 10,000 美元。一批多記 1 美元，另一批少記 1 美元。釐清前不可採用此餘額。"),
  matched:tr("Both entries now agree. Ten devices and US$10,000 exactly use the remaining allowance. An authorized person must decide.",
             "兩筆相符。10 台設備及 10,000 美元剛好用盡剩餘額度。仍須由有權人決定。"),
  invoice:tr("The ledger includes both legs of freight. It overstates this draw by US$420.","登錄簿連兩段運費都算入，動用金額高估了 420 美元。"),
  port:tr("Domestic freight belongs in this port value. Using it for this draw adds US$250.","本例出口地價值包含境內運費，用來扣抵許可額度會多算 250 美元。"),
  under:tr("The ledger fits exactly. The source allocation is one cent higher. Check the current terms.","登錄簿數字剛好符合上限，原始分配金額卻多一美分。請核實現行條件。"),
  copied:tr("A copy cannot independently confirm the allocation.","只有複本，無法獨立核實金額分配。"),
  unverified:tr("The second invoice lacks a verified link to the proposed order.","還需核實第二張發票與本次訂單的關係。"),
  overdue:tr("The carrier received the citation one minute after the stipulated deadline. Escalate.","承運人收到證明的時間超過指定期限一分鐘。請交由主管覆核。"),
  disputed:tr("Planning needs no receipt. An existing dispute still needs a decision.","規劃時尚無須回執，但已有爭議，須先處理。"),
  "after-term":tr("The last scheduled departure falls outside the reviewed term. Check the actual instrument.","末批預定離境時間已超出本案覆核期間。請查實際許可內容。"),
  fresh:tr("The earlier reservation still counts until its cancellation time is established.","尚無法確認取消時間，先前預留的額度仍須計入。"),
  timed:tr("The independently verified cancellation is available exactly at the review minute.","在覆核截止時刻，已可核實先前的預留額度確實取消。"),
  plan:tr("The amounts are ready for planning review. Dispatch needs a separate check.","可將金額送交規劃覆核。交運前須另外審查。"),
  missing:tr("The amounts agree. Obtain the required dispatch evidence before relying on them.","金額相符。交運前仍須取得指定的佐證。")
 })[name];
 const moves=v.matches.map(m=>`<div class="record flow"><div class="row"><strong>${e(m.move)}</strong>
 ${mark(m.sourceCents===null?tr("Check currency","幣別待查"):m.sourceCents===m.ledgerCents?
   tr("Equal amounts","金額相符"):tr("Different amounts","金額不符"))}</div>
 ${dl([[tr("Source allocation","原始分配"),money(m.sourceCents)],[tr("Ledger","登錄簿"),money(m.ledgerCents)],
 [tr("Source less ledger","原始金額減登錄金額"),m.sourceCents===null?"—":money(m.sourceCents-m.ledgerCents)]])}</div>`).join("");
 const totals=c.amounts.map(a=>`<div class="record flow"><strong>${e(a.ref)}</strong>${dl([
 [tr("Delivered invoice","含運發票"),money(a.invoiceCents)],[tr("Port value","出口地價值"),money(a.portDollars*100)],
 [tr("License draw","動用額度"),money(a.drawCents)]])}</div>`).join("");
 return intro+opts+form+`<div id="price-result" class="aside reverse"><div class="stack">
 ${outcome(v.handoff, v.at+" · "+(v.stage==="plan"?tr("Planning","規劃"):tr("Before departure","離境前")),summary)}
 <section class="paper flow"><h3>${tr("Check each movement","逐批核對")}</h3>
 ${moves||paragraph(tr("No independently supported movement values.","無法獨立確認逐批金額。"))}
 ${dl([[tr("Stops","停止原因"),listText(v.blocking)],[tr("Open questions","待釐清"),listText(v.open)]])}</section>
 <div class="paper flow"><div class="tools">${download("evidence",packet,tr("Records","覆核資料"))}
 ${download("receipts",register,tr("References","核對摘要"))}${download("result",v,tr("Result","結果"))}</div>
 ${jsonBox(tr("Inspect the assessment","檢視完整評估"),v)}</div></div>
 <aside class="stack"><div class="paper flow"><h3>${tr("Which value applies?","該用哪個金額？")}</h3>
 ${totals||note(tr("Obtain the reviewed USD values.","請先取得核實的美元金額。"))}
 ${!saved?paragraph(tr("In this example, domestic freight adds US$250 at the port. Overseas freight adds US$170 to the invoice. A separate review sets the draw.",
 "此例出口地價值含 250 美元境內運費，發票再加 170 美元境外運費。另行核實許可額度的扣抵金額。")):""}
 <h3>${tr("Order and ledger alone","僅看訂單與登錄簿")}</h3>${tag(v.booking.handoff)}
 </div>${note(tr("Internal conditions only. No government filing, restored credit, authorization or reservation.",
 "僅核對內部條件，未申報、回補額度、核准或預留。"),true)}
 ${go(tr("Check two simultaneous orders","合併核對兩張訂單"),"orders")}</aside></div>`;
}
