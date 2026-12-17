// Two files can have the same party identities and capacity but different professional findings.
async function principalReview(){
 const name=state.principal, saved=user.principal;
 const lead=head(tr("Fictional shipment · Japan","虛構交易｜運往日本"),
   tr("Who is the purchase for?","這筆採購是為了誰？"),
   tr("The order names a local user. Check the buying arrangement, the remote user and any other principal separately. A legal reviewer supplies those findings.",
      "訂單上是當地使用者。另查代購安排、遠端使用者及其他委託人。各項判定均由出口法務提供。"));
 const pick=`<div class="picker">${select("principal",tr("Counsel’s record","法務意見"),options(catalog.principals))}
 ${shortcuts("principal",[["missing",tr("Identity only","僅確認身分")],["cleared",tr("Reviewed","已覆核")],
 ["purchase",tr("Indirect buyer","間接買方")],["beneficiary",tr("Owner match","持股交集")],["received",tr("New objection","新增異議")]])}</div>`;
 const packet=saved?.packet??await api("principal-example",{name});
 const form=isLocal?`<details id="principal-edit"><summary>${tr("Review synthetic evidence","覆核虛構證據")}</summary>
 <div class="inside"><form id="principal-form" class="flow">
 ${note(tr("Use fictional records only. Try removing one opinion or changing the contract. A change of scope requires a new assessment.",
    "限用虛構資料。可嘗試移除一份意見或更改契約。範圍有變，須重新覆核。"))}
 <label>${tr("Role file, service and professional opinions","角色資料、服務紀錄及專業意見")}
 <textarea spellcheck="false" id="principalJson" rows="9" required>${e(saved?.raw??JSON.stringify(packet,null,2))}</textarea></label>
 <button class="btn" type="submit">${tr("Check the evidence","核對證據")}</button>
 <p id="principal-state" role="status">${saved?.dirty?tr("Unsubmitted changes","變更尚未送出"):""}</p></form></div></details>`:"";
 if(saved?.dirty)return lead+pick+form+'<div id="principal-result" hidden></div>';
 const x=saved?.result??await api("principal",{name});
 const summary=!x.applies?tr("Outside the selected review. Obtain the applicable rules and advice.","超出指定範圍，請查明適用規定並徵詢專業意見。"):
   x.blocking.length?tr("Counsel flagged a covered relationship. Stop for separate authorization review. No violation has been established.",
   "法務指出可能涉及受管制的關係。先暫停，另查授權。無法據此認定違法。"):
   x.earlierIssues.separateParties.length?tr("An operational party matches the reported ownership screen. Ask sanctions counsel to review the role and any exact authorization. A separate opinion on who benefits cannot resolve this match.",
   "作業紀錄與持股審查出現相同對象。請制裁法務查明實際角色及授權範圍。另行釐清受益關係，仍不足以排除這項問題。"):
   x.roleHandoff!=="human-review"?tr("Check the earlier issues as well as these three questions.","另查先前的問題，不能只看這三項。"):
   x.open.length?tr("The identity check leaves open who the transaction serves.","身分已查，但交易是為誰辦理仍待確認。"):
   tr("All three exclusions have applicable professional support in this example. People decide separately.","本例三項排除均有適用的專業意見。仍須由人員另行決定。");
 const stateLabel=key=>({supported:tr("Excluded by counsel","法務已排除"),open:tr("Needs review","待查"),
   block:tr("Covered finding","法務認定涵蓋"),conflict:tr("Conflicting findings","意見衝突")})[key];
 const basis=x.checks.map(c=>`<div class="record flow"><b>${e(local(c))}</b>
   <span>${stateLabel(c.state)}</span>
   ${c.inquiries.length||c.covered.length||c.excluded.length?dl([
   [tr("Opinions","意見編號"),listText([...c.covered,...c.excluded])],
   [tr("Questions","待查事項"),c.inquiries.length]]):""}</div>`).join("");
 const ratio=x.allocation.shareBps;
 return lead+pick+form+`<div class="aside reverse" id="principal-result"><div class="stack">
 ${outcome(x.handoff,x.asOf+" · "+tr("Proposed transfer","擬議移轉"),summary)}
 <div class="paper flow"><h3>${tr("Three independent questions","分別查核三個問題")}</h3>${basis}
 ${paragraph(tr("Keep the 40% allocation fixed. Compare Reviewed with Indirect buyer. The second record contains a new finding about the purchasing arrangement.",
 "算力占比同為 40%，比較「已覆核」和「間接買方」。後者多了一項關於代購安排的判定。"))}</div>
 <div class="paper flow"><div class="tools">${download("for-whom-file",packet,tr("Synthetic input","虛構輸入"))}
 ${download("for-whom-result",x,tr("Decision record","覆核紀錄"))}</div>
 ${jsonBox(tr("Inspect the opinions and timing","檢視意見及時點"),x)}</div></div>
 <aside class="stack"><div class="paper flow"><h3>${tr("Earlier role screen","先前的角色審查")}</h3>
 ${tag(x.roleHandoff)}${x.earlierIssues.separateParties.length?dl(x.earlierIssues.separateParties.map(v=>[v.slot,v.alias])):""}
 ${dl([[tr("Aggregate TPP","彙總 TPP"),x.aggregateTPP==null?"—":x.aggregateTPP.toLocaleString("en-US")],
 [tr("Share of total compute","總算力占比"),ratio===null?"—":(ratio/100).toFixed(2)+"%"]])}
 ${paragraph(tr("The figures come from different assessments. Neither number decides who the purchase serves. No share gives automatic clearance.",
 "這兩個數字來自不同的評估，無法單獨判斷實際委託人。任何占比均不自動放行。"))}</div>
 ${x.applies?`<section class="paper flow"><h3>${tr("Check the two rules","分別查核兩項規定")}</h3>
 <p>${sourceLink("https://www.govinfo.gov/content/pkg/FR-2026-11-19/pdf/2026-23529.pdf#page=4",
 tr("BIS explanation · 19 November 2026","美國 BIS 說明｜2026 年 11 月 19 日"))}</p>
 ${paragraph(tr("Check on whose behalf the equipment moves under 744.23. Examine remote access under 744.24 separately.",
 "依第 744.23 條確認這批設備為誰移轉，另依第 744.24 條查核遠端存取。"))}</section>`:""}
 ${note(tr("Recheck both rules with the actual principals and permissions. The earlier technical screen only considers the filed roles.","請按實際委託人及許可範圍重查兩項規定。先前技術篩查只考慮已填報的角色。"))}
 ${note(advisory(),true)}${go(tr("Check the service promise","另查服務承諾"),"service")}${go(tr("Inspect the ten roles","查看十個角色"),"fields")}</aside></div>`;
}
