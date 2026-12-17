// Keep the consideration of a proposed borrowing separate from performance after a draw.
async function drawPage(){
 const name=state.draw, saved=user.draw;
 const lead=head(tr("Filed credit agreement · Invented equipment purchase","已申報授信合約｜虛構設備採購"),
   tr("Which clusters count toward the loan?","哪些 GPU 叢集能計入貸款基礎？"),
   tr("The lender can check written acceptance before rack numbers are due. That leaves separate questions about title, insurance and the next filing.",
      "機櫃序號尚未到期前，貸方已可核對書面驗收。所有權、保險與後續文件仍須個別查驗。"));
 const pick=`<div class="picker">${select("draw",tr("Try another file","選擇案例"),options(catalog.draws))}
 ${shortcuts("draw",[["partial",tr("Partial acceptance","部分驗收")],["excess",tr("One cent over","超額一美分")],
 ["missing",tr("Missing report","缺少報告")],["confirmed",tr("Learned later","事後得知")]])}</div>`;
 const packet=saved?.packet??await api("draw-example",{name});
 const form=isLocal?`<details id="draw-edit"><summary>${tr("Change the fictional loan file","修改虛構貸款資料")}</summary>
 <div class="inside"><form id="draw-form" class="flow">
 ${note(tr("Use synthetic data only. Try changing the cutoff or a purchase price. Every evidence row is a stipulation.",
    "限用虛構資料。可調整查核日或採購金額。所有佐證均為情境假設。"))}
 <label>${tr("Documentary review","文件覆核")}
 <textarea spellcheck="false" id="drawJson" rows="9" required>${e(saved?.raw??JSON.stringify(packet,null,2))}</textarea></label>
 <button class="btn" type="submit">${tr("Review this file","重新覆核")}</button>
 <p id="draw-state" role="status">${saved?.dirty?tr("Unsubmitted changes","變更尚未送出"):""}</p></form></div></details>`:"";
 if(saved?.dirty)return lead+pick+form+'<div id="draw-result" hidden></div>';
 const x=saved?.result??await api("draw",{name}), r=x.reconstructed, t=x.terms, accepted=t.route==="accepted";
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
 const msg= r.certainExcessMinor?tr("The request exceeds even the upper bound by ","即使條件最有利仍超出 ")+money(r.certainExcessMinor):
   r.possibleExcessMinor?tr("Check the additional written acceptance before counting the extra amount.","計入差額前須先核實其他叢集的書面驗收。"):
   tr("The amount fits this calculation. A lender must still examine all other conditions.","金額在試算範圍內。貸方仍須審查所有其他條件。");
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
 ${outcome(r.handoff,x.asOf+" · "+tr("Reconstruct the draw date","依已知資料回查撥款日"),msg)}
 ${files}${review}<div class="paper flow"><h3>${tr("Checks on the selected path","所選程序的檢核")}</h3>${dl(checks)}</div>
 <div class="paper flow"><div class="tools">${download("draw-file",packet,tr("Synthetic input","虛構輸入"))}
 ${download("draw-result",x,tr("Decision record","覆核紀錄"))}</div>${jsonBox(tr("Review all checks and sources","檢視全部條件與來源"),x)}</div></div>
 <aside class="stack"><div class="paper flow"><h3>${tr("Known on the day","當日已知")}</h3>
 <p>${e(x.reviewDay)} · ${tag(x.original.handoff)}</p>
 ${dl([[tr("90% of supported costs","有佐證金額的 90%"),money(x.original.supportedMinor)]])}
 ${x.reconsidered.length?paragraph(tr("New records changed the basis. Preserve the earlier finding.","新資料改變了判斷依據，保留當時的結論。")):""}</div>
 ${note(local(x.limits),true)}
 <div class="paper flow"><h3>${tr("Check the agreement","查閱合約")}</h3>
 <p>${sourceLink(x.profile.url,tr("CoreWeave · filed March 31, 2026","CoreWeave｜2026 年 3 月 31 日申報"))}</p>
 ${paragraph(tr("See DC Funding Conditions and sections 4.02, 5.22 and 5.29. Public terms and fictional evidence. Verify withheld terms with counsel.",
 "請查核 DC Funding Conditions 及第 4.02、5.22、5.29 節。條文來自公開契約，資料為虛構。未公開部分須由法律顧問確認。"))}
 </div></aside></div>`;
}
