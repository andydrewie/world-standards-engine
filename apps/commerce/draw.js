// Keep the consideration of a proposed borrowing separate from performance after a draw.
async function drawPage(){
 const name=state.draw, saved=user.draw;
 const lead=head(tr("Filed credit agreement · Invented equipment purchase","已申報授信合約｜虛構設備採購"),
   tr("Can this amount fit both limits?","這筆申請同時符合上下限嗎？"),
   tr("Compare the minimum request with the amount supported by the equipment. Then check who could agree to a smaller loan.",
      "先比較最低申請額與採購設備所支持的金額，再查誰有權同意較小的申請。"));
 const pick=`<div class="picker">${select("draw",tr("Try another file","選擇案例"),options(catalog.borrowings))}
 ${shortcuts("draw",[["partial",tr("One unaccepted","一組未驗收")],["unconfirmed",tr("Status unknown","驗收待查")],["consent",tr("With consent","另有同意")],["remainder",tr("Full remainder","剩餘全額")],
 ["missing",tr("Missing report","缺少報告")],["confirmed",tr("Learned later","事後得知")]])}</div>`;
 const packet=saved?.packet??await api("borrowing-example",{name});
 const form=isLocal?`<details id="draw-edit"><summary>${tr("Change the fictional loan file","修改虛構貸款資料")}</summary>
 <div class="inside"><form id="draw-form" class="flow">
 ${note(tr("Use synthetic data only. Try changing the cutoff or a purchase price. Every evidence row is a stipulation.",
    "限用虛構資料。可調整查核日或採購金額。所有佐證均為情境假設。"))}
 <label>${tr("Documentary review","文件覆核")}
 <textarea spellcheck="false" id="drawJson" rows="9" required>${e(saved?.raw??JSON.stringify(packet,null,2))}</textarea></label>
 <button class="btn" type="submit">${tr("Review this file","重新覆核")}</button>
 <p id="draw-state" role="status">${saved?.dirty?tr("Unsubmitted changes","變更尚未送出"):""}</p></form></div></details>`:"";
 if(saved?.dirty)return lead+pick+form+'<div id="draw-result" hidden></div>';
 const b=saved?.result??await api("borrowing",{name}), a=b.reconstructed;
 const x=b.screen, r=x.reconstructed, t=x.terms, accepted=t.route==="accepted";
 const labels={
  title:tr("Equipment title","設備所有權"),lien:tr("First priority","第一順位擔保權"),
  "insurance-file":tr("Separate insurance proof","另查保險佐證"),"installation-certificate":tr("Officer’s signed statements","負責主管證明"),
  "testing-certificate":tr("Testing certificate received","收到測試證明"),delivery:tr("Delivery","交付"),
  "power-contract":tr("Contracted power","電力契約"),power:tr("Power supply started","供電開始"),
  coverage:tr("Required coverage","保險範圍"),"independent-d":tr("Independent review of withheld clause","未公開條款的獨立覆核"),
  amount:tr("Selected price test","指定金額檢核")
 };
 const meaning=key=>({open:tr("Missing","待補"),supported:tr("Supported","有佐證"),block:tr("Contrary evidence","反面佐證"),
 conflict:tr("Conflict","有衝突"),pending:tr("Pending","未到期"),due:tr("Due today","今日到期"),
 overdue:tr("Past due, check receipt","已到期，查收件紀錄"),late:tr("Delivered late","逾期送達"),timely:tr("Delivered on time","按期送達")})[key];
 const msg=a.blocking.includes("minimum")?tr("The proposed amount is below the ordinary floor. The desk has confirmed no smaller agreement for this request.","申請額低於一般下限。本例已確認這筆申請沒有另行取得小額同意。"):
   a.blocking.includes("late-request")?tr("The signed request arrived after noon on the sixth preceding business day.","已簽字的申請書在前六個營業日當天中午過後才送達。"):
   a.coverageObjections.length?tr("Check the objection to actual coverage against the separate insurance certificate.","另查保險證明，核對對實際承保範圍的異議。"):
   a.open.includes("lesser")?tr("Verify the agent’s consent to this exact amount.","查明代理行是否同意這個確切金額。"):
   r.certainExcessMinor?tr("The request exceeds even the upper bound by ","即使條件最有利仍超出 ")+money(r.certainExcessMinor):
   r.possibleExcessMinor?tr("Check the additional written acceptance before counting the extra amount.","計入差額前須先核實其他叢集的書面驗收。"):
   tr("The amount fits this calculation. A lender must still examine all other conditions.","金額在試算範圍內。貸方仍須審查所有其他條件。");
 const why=a.ordinaryPossible===false?tr("No ordinary amount fits.","一般規定下沒有適用金額。"):
    a.ordinaryPossible===null?tr("The limits need evidence.","額度仍待核實。"):
    a.ordinarySupported?tr("The two amounts overlap.","兩項金額限制有交集。"):tr("The amount depends on missing proof.","金額取決於待補證據。");
 const band=`<section class="paper flow"><h3>${why}</h3>
 ${dl([[tr("Request","申請金額"),money(t.amountMinor)],
 [tr("Minimum · 2.03(b)","最低額 · 2.03(b)"),money(a.minimumMinor)],
 [tr("Supported ceiling","有佐證的上限"),money(a.supportedUpperMinor)],
 [tr("Best possible ceiling","最佳情況下的上限"),money(a.possibleUpperMinor)]])}
 ${a.specificAgreement===true?note(tr("A separate agreement covers this smaller request only.","本例另有同意文件，僅涵蓋本次較小的申請。")):""}
 ${paragraph(tr("Below US$1 million, check for the entire smaller commitment balance or the agent’s agreement to this amount. The price test alone cannot resolve the request.",
 "低於 100 萬美元，須核對是否為較小的全部剩餘承諾額，或代理行是否另行同意本次金額。僅通過價格試算仍不足以決定。"))}
 ${a.addedBaseMinor>0?dl([[tr("Further eligible costs needed for the ordinary floor","達一般下限尚需的合格成本"),money(a.addedBaseMinor)]]):""}
 ${a.addedBaseMinor>0?paragraph(tr("A sensitivity only. Changing the amount requires fresh evidence and a timely request.","僅為敏感度試算。改動金額須重新備證並按時提出申請。")):""}
 ${dl([[tr("Signed filing due in New York","紐約送件期限"),a.requestByNewYork],[tr("Delivered","已送達"),a.checks.received.value],
 [tr("Holds","暫停原因"),listText(a.blocking)],[tr("Open items","待查事項"),listText(a.open)]])}</section>`;
 const follows=x.filings.map(f=>{
   const title=({report:tr("Report on the data halls","機房報告"),completion:tr("Delivery and power certificate","交付及供電證明"),
      rack:tr("Rack serial numbers","機櫃序號")})[f.id];
   const dates=[[tr("Due","期限"),f.dueOn],[tr("Delivery","送達"),f.deliveredOn],[tr("First known","首次知悉"),f.knownOn]];
   return `<div class="record flow"><b>${e(title)} · ${e(f.clause)}</b><p>${e(meaning(f.state))}</p>
    ${dl(dates)}${f.knownAfterDue&&f.state==="timely"?paragraph(tr("Only the desk’s knowledge was late.","送達未遲，覆核人員較晚才得知。")):""}</div>`;
 }).join("");
 const files=x.filings.length?`<section class="paper flow"><h3>${tr("After a draw","假設已撥款")}</h3>
 ${paragraph(accepted?tr("In this scenario the draw occurred. The two 30-day deadlines move from Saturday to Monday. The rack list has its own 60-day clock.",
 "本例另行假設已撥款。兩項 30 日期限從週六順延至週一。機櫃清單另有 60 日期限。"):
 tr("In this scenario the ordinary route leaves the separate rack deadline.","本例另假設依一般程序撥款，仍須遵守機櫃清單期限。"))}
 ${follows}${paragraph(tr("An absent record calls for a receipt check. It cannot establish default.","資料欠缺時先查收件紀錄。不能單憑缺件認定違約。"))}</section>`:"";
 const lines=r.purchases.map(c=>[c.id+" · "+(c.acceptance?meaning(c.acceptance.state):tr("Purchase","採購")),money(c.priceMinor)]);
 const checks=r.checks.map(c=>[labels[c.id],meaning(c.state)]);
 const review=`<div class="paper flow"><h3>${tr("What counted?","計入了哪些金額？")}</h3>
 ${dl(lines)}${dl([[tr("Supported purchase base","有佐證的採購額"),money(r.confirmedPurchasesMinor)],
 [tr("90% of that base","採購額的 90%"),money(r.supportedMinor)],[tr("90% including unresolved items","併計待查項目的 90%"),money(r.possibleMinor)],
 [tr("Requested loan","擬借款"),money(t.amountMinor)]])}
 ${paragraph(accepted?tr("Only accepted clusters count on this path. The test assumes no other purchases or fees.",
 "此程序只計入已驗收的叢集。假設沒有其他採購或費用。"):
 tr("The ordinary route needs separate evidence of delivery, power and other conditions.","一般程序須另核對交付、電力及其他條件。"))}</div>`;
 return lead+pick+form+`<div class="aside reverse" id="draw-result"><div class="stack">
 ${outcome(a.handoff,x.asOf+" · "+tr("Reconstruct the draw date","依已知資料回查撥款日"),msg)}
 ${files}${band}${review}<div class="paper flow"><h3>${tr("Checks on the selected path","所選程序的檢核")}</h3>${dl(checks)}</div>
 <div class="paper flow"><div class="tools">${download("draw-file",packet,tr("Synthetic input","虛構輸入"))}
 ${download("draw-result",b,tr("Decision record","覆核紀錄"))}</div>${jsonBox(tr("Review all checks and sources","檢視全部條件與來源"),b)}</div></div>
 <aside class="stack"><div class="paper flow"><h3>${tr("By the end of June 4","截至 6 月 4 日結束")}</h3>
 <p>${e(x.reviewDay)} · ${tag(b.original.handoff)}</p>
 ${dl([[tr("90% of supported costs","有佐證金額的 90%"),money(x.original.supportedMinor)]])}
 ${x.reconsidered.length||b.changed.length?paragraph((b.handoffChanged?tr("Later evidence changed the decision. Keep the first finding.","事後取得的證據改變了判斷。請保留原結論。"):tr("Later evidence changed the basis. The handoff is the same.","事後取得的證據改變了判斷依據，處理方式不變。"))):""}</div>
 ${note(local(x.limits),true)}
 ${go(tr("Revisit the hour before funding","回到匯款前一小時"),"wire")}
 <div class="paper flow"><h3>${tr("Check the agreement","查閱合約")}</h3>
 <p>${sourceLink(x.profile.url,tr("CoreWeave · filed March 31, 2026","CoreWeave｜2026 年 3 月 31 日申報"))}</p>
 ${paragraph(tr("See DC Funding Conditions and sections 2.03, 4.02, 5.22 and 5.29. Public terms and fictional evidence. Verify withheld terms with counsel.",
 "請查核 DC Funding Conditions 及第 2.03、4.02、5.22、5.29 節。條文來自公開契約，資料為虛構。未公開部分須由法律顧問確認。"))}
 </div></aside></div>`;
}
