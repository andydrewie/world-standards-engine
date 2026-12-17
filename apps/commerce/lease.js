// A bounded contract sensitivity. The same Python schedule is used in the
// terminal, the loopback review, and the pre-evaluated offline cases.
async function financing(){
 const top=tabs("financeType",[["linked",tr("Linked requests","關聯申請")],
                               ["draw",tr("GPU financing","GPU 融資")],
                               ["wire",tr("Before the wire","匯款時點")],
                               ["lease",tr("Core Scientific · lease timing","Core Scientific｜租約時點")]]);
 return top+(state.financeType==="wire"?await wirePage():state.financeType==="lease"?await lease():state.financeType==="draw"?await drawPage():await linkedFinancing());
}
function leaseSource(row){
 return `<div class="record"><strong>${sourceLink(row.url,row.locator)}</strong>
  <div class="small">${e(row.knownOn)} · ${e(row.accession)}</div>
  <div class="small stamp">SHA-256 · ${e(row.sha256)}</div></div>`;
}
function scheduleBox(x){
 if(!x.schedule.length)return "";
 const dates=x.schedule.map(r=>`<div class="record"><h3>${e(r.nominalOn)}</h3>${dl([
   [tr("Opening principal","期初本金"),money(r.openingPrincipalMinor)],
   [tr("Principal repaid","償還本金"),money(r.principalMinor)],
   [tr("Regular coupon","一般利息"),r.regularCouponMinor===null?tr("First period omitted","略去首期"):money(r.regularCouponMinor)],
   [tr("Remaining","剩餘本金"),money(r.closingPrincipalMinor)]])}</div>`).join("");
 return expandable(tr("Principal by nominal date","各名義日期還本表"),dates,mark(x.schedule.length));
}
async function lease(){
 const grid=catalog.lease;
 const days=grid.dates.map(day=>[day,day==="unknown"?tr("Unknown","未知"):day]);
 const x=await api("lease",{as_of:state.leaseAsOf,final_commencement:state.leaseStart,credits_end:state.leaseEnd,
                           exception:state.leaseRisk||null});
 const policy=tr("Assumed terms","條件假設");
 const risks={
  "termination":tr("Lease termination","租約終止"),
  "terms-unverified":tr("Current terms unconfirmed","現行條款未確認"),
  "principal-change":tr("Principal changed","本金異動"),
  "lease-set-unknown":tr("Lease coverage unclear","租約範圍不明")
 };
 const inputs=`<div class="picker flow"><div class="formgrid">
 ${select("leaseAsOf",tr("Public file through","公開資料截至"),grid.asOf.map(v=>[v,v]))}
 ${select("leaseRisk",policy,[["",tr("Original terms held fixed","假設原始條款不變")],...grid.exceptions.map(k=>[k,risks[k]])])}
 ${select("leaseStart",tr("All covered rents accrue in full","全部適用租約開始計收全額租金"),days)}
 ${select("leaseEnd",tr("All covered revenue credits end","全部適用的租金抵減結束"),days)}</div>
 <p class="small">${tr("Dates in 2029 are assumptions. The source date controls which documents can support the calculation.","2029 年日期是假設值。覆核時點決定能使用的文件。")}</p>
 <div class="chips">${btn("milestone",tr("Last day in time","最後一日"),"itemlink","on")}
 ${btn("milestone",tr("One day late","晚一天"),"itemlink","after")}
 ${btn("milestone",tr("Missing evidence","缺少證據"),"itemlink","missing")}</div></div>`;
 const a=x.alternate,t=x.timing;
 const flag=local(x.reason);
 const label=head(tr("Filed agreement · Hypothetical dates","已申報契約｜假設日期"),
  tr("Can a single day move the first repayment?","只差一天，首期還本日會變嗎？"),
  tr("Test the lease conditions for a Core Scientific subsidiary. This separate financing example illustrates a deadline a reviewer could miss. It has no established connection to H20.","以 Core Scientific 子公司的融資合約測試租約條件。這是獨立的期限案例，未證實與 H20 有關。"));
 const detail=x.terms;
 const records=x.issuerSchedule, balance=x.cashBridge?.ytdDisclosures?.at(-1);
 const supporting=detail?`<div class="paper flow">
 <div class="eyebrow">${tr("Executed terms","簽署條款")}</div><h3>${e(detail.issuer)}</h3>
 ${paragraph(tr("The 7.75% secured notes use the later of two milestones across the covered leases. The first installment falls on a May 15 or November 15 at least 15 days later. Check the covered leases, operator’s records and any amendment.","依 7.75% 有擔保票據條款，取全部適用租約兩項條件中較晚的日期。至少相隔 15 日後，逢 5 月 15 日或 11 月 15 日首次還本。須核實租約範圍、營運紀錄及修約。"))}
 ${dl([[tr("Tenant as defined","契約承租方"),detail.tenantDefined],[tr("Face amount","票面總額"),money(detail.faceMinor)]])}
 ${leaseSource(detail)}
 ${expandable(tr("Other controlling clauses","其他相關條款"),[detail.issuerRef,...detail.conditions].map(leaseSource).join(""))}
 </div>`:"";
 const reserve=balance?.sources.find(s=>s.termId==="septemberNotes");
 const independent=records?`<div class="paper flow">
 <div class="eyebrow">${tr("Issuer’s assumption","公司申報假設")}</div>
 <h3>${e(records.assumedFirstDate)}</h3>
 ${paragraph(tr("The issuer used this date in its maturity schedule. The actual lease milestones remain unverified.","公司以此日期估計還本時程。實際租約條件完成日仍待核實。"))}
 ${balance?dl([[tr("Period ended","報告期末"),balance.periodEnd],[tr("Restricted reserve","受限準備金"),money(balance.restrictedReserveMinor)]]):""}
 ${leaseSource(records)}${reserve?leaseSource(reserve):""}</div>`:"";
 const primary=t.nominalFirstDate?`<div id="terms-result" class="dark flow">
  <div class="eyebrow">${tr("Conditional first installment","按假設推算的首期還本")}</div>
  <h2>${e(t.nominalFirstDate)}</h2>
  <h3>${money(t.firstPrincipalMinor)}</h3>
  ${dl([[tr("Later milestone","較晚條件日"),t.triggerOn],[tr("Interval in days","相隔日數"),t.daysToFirst],
  [tr("Latest qualifying date","最晚符合日期"),t.latestTriggerForFirst]])}
  <p class="small">${e(local(t.prefundRule))}</p>
 </div>`:note(flag,true);
 const alternate=a?`<div class="paper flow">
  <div class="eyebrow">${tr("Move the later milestone one day","較晚條件日再延後一天")}</div>
  <h2>${e(a.triggerOn)} → ${e(a.nominalFirstDate||"—")}</h2>
  ${dl([[tr("First date shifts by","首期變動天數"),a.firstDateShiftDays+" "+tr("days","天")],
        [tr("Extra regular coupons","增加一般利息"),money(a.regularCouponDeltaMinor)],
        [tr("Extra principal at maturity","到期多還本金"),money(a.maturityPrincipalDeltaMinor)],
        [tr("Change in total principal","本金總變化"),money(a.totalPrincipalDeltaMinor)]])}
  ${paragraph(a.firstDateShiftDays?tr("More principal remains outstanding for longer. Check the restricted reserve and deposit obligation before counting any cash as free.","本金延後償還會延長計息期間。判斷可用現金前，須核對受限準備金與存款義務。"):
      tr("Both dates fall in the same payment window. Try the last day in time.","兩者仍落在同一還本期。試試「最後一日」。"))}
 </div>`:"";
 return label+inputs+`<div class="aside reverse"><div class="stack">
 ${primary}${alternate}${scheduleBox(x)}${note(local(x.warnings))}
 ${jsonBox(tr("Terms, amounts and calculation","條款、金額與計算"),x)}
 ${download("lease-"+x.asOf,x,tr("Save the conditional schedule","儲存假設還款表"))}</div>
 <aside class="stack">${supporting}${independent}</aside></div>`;
}
