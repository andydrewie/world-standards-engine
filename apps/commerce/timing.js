// Timed selections are experimental controls. The answers include only the
// visible file. Do not print the scenario's hidden records on these screens.
async function wirePage(){
 const x=await api("wire",{name:state.wireCase,at:state.wireTime});
 const t=x.settlement, deadlines=x.minutesToDeadline;
 const upper=x.conditions.original, ask=upper.requestedMinor;
 const caution=t?tr("A wire has been reported. Separate settlement follow-up from review of the original request.",
                      "已收到匯款通報。須將款項後續處理與原申請覆核分開。"):
    tr("The desk has no confirmed wire time. It cannot assume the money is still available.",
       "尚未確認匯款時間，不能推定款項仍可攔下。");
 const msg=x.blocking.includes("insurance-conflict")?tr("An objection about actual coverage conflicts with the insurance file. Reach the responsible officer now.",
             "實際承保範圍遭質疑，與保險文件牴觸。立即聯絡負責人。"):
    x.blocking.includes("reduction.notice")?tr("The claimed reduction lacks three full intervening business days under this exercise.",
             "本例聲稱的減額未預留三個完整營業日。"):
    x.blocking.includes("register.disagreement")?tr("The current register and the amount on file disagree.","最新承諾額紀錄與卷內餘額不符。"):
    x.blocking.includes("register.excess")?tr("The request exceeds the recorded commitments.","申請額超過帳載承諾餘額。"):
    x.open.length?tr("Wait for evidence of the applicable borrowing conditions and balance.","等待補齊動支條件與餘額佐證。"):
    tr("The selected conditions support referral at this minute. The lender still has other duties to check.",
       "依本分鐘已知資料，指定條件足以送交覆核。貸方尚須另查其他義務。");
 const mins=deadlines===0?tr("Due now","已屆時限"):deadlines>0?tr(deadlines+" min left","尚餘 "+deadlines+" 分鐘"):tr(-deadlines+" min past","已過 "+(-deadlines)+" 分鐘");
 const experiment=tr("Try file B at 12:15 and again at 13:10. A deadline can be later than the wire. What could the desk still do?",
 "試看 B 卷宗中午 12:15 與下午 1:10 的紀錄。款項可能提早匯出，當時還能怎麼做？");
 const labels=tr("File ","卷宗 ");
 return head(tr("4 June 2026 · New York · Fictional request","2026 年 6 月 4 日｜紐約｜虛構申請"),
     tr("Can the lender still intervene?","貸方還來得及介入嗎？"),experiment)+
   `<div class="picker flow">
   <div class="formgrid">${select("wireCase",tr("Evidence history","證據歷程"),catalog.wires.map((c,i)=>[c.id,labels+String.fromCharCode(65+i)]))}
   ${select("wireTime",tr("Review at","覆核時刻"),catalog.wireMinutes.map(t=>[t,t]))}</div>
   ${shortcuts("wireTime",["11:30","12:15","12:45","13:00","13:10"].map(t=>[t,t]))}</div>
   <div class="stack" id="minute-file">
   ${outcome(x.handoff,x.at+" · "+tr("Funding conditions","動支條件"),msg)}
   <div class="metrics">${metric(tr("Time to lender deadline","距貸方匯款時限"),mins,"13:00 · "+tr("To the agent","匯至代理行"))}
    ${metric(tr("Wire time","匯款時間"),t?t.wire:tr("Unknown","未確認"),t?tr("Reported at ","通報時間 ")+t.reported:tr("No receipt yet","未獲通報"))}
    ${metric(tr("Borrower credited","借款人入帳"),tr("Unknown","未確認"))}</div>
   ${note(caution,true)}
   <div class="paper flow"><h3>${tr("How much remains?","還剩多少承諾額？")}</h3>
   ${dl([[tr("Request","申請額"),money(ask)],[tr("Opening register","期初紀錄"),money(x.register?.openingMinor??null)],
        [tr("Claimed reduction","申報減額"),money(x.register?.cutMinor??null)],
        [tr("Balance per register","紀錄所示餘額"),money(x.remainingByRegisterMinor)],
        [tr("Balance in the file","卷內餘額"),money(upper.checks.remaining.value)]])}
   ${x.register?.cutMinor?paragraph(tr("Notice ","通知日 ")+x.register.notice+" · "+tr("Effective date ","生效日 ")+x.register.effective):""}
   ${x.interveningDays.length?paragraph(tr("Full business days in between","中間完整營業日")+" · "+x.interveningDays.join(" · ")):""}</div>
   <div class="paper flow"><h3>${tr("What the document says","契約怎麼規定？")}</h3>
   ${paragraph(tr("The wire to the agent is due by 1 p.m. The agent credits the borrower separately. A problem in the file does not settle whether a lender can delay payment.",
   "貸方須在下午 1 時前（含）匯款至代理行，再由代理行另行入帳。卷宗有疑點並不能決定貸方是否有權延後付款。"))}
   <p>${sourceLink(x.policy.url,tr("Filed form · sections 2.03, 2.04 and 2.06","公開契約｜第 2.03、2.04、2.06 節"))}</p>
   ${go(tr("Check the borrowing limits","查核金額上下限"),"draw")}</div>
   <div class="tools">${download("wire-minute",x,tr("Save the timed result","儲存時點結果"))}</div>
   ${jsonBox(tr("Inspect the available records","檢視當時資料"),x)}</div>`;
}

async function inspectionPage(){
 const x=await api("inspection",{at:state.inspectTime});
 const fmt=s=>s.slice(0,10)+" "+s.slice(11,19);
 const fmt2=s=>fmt(s)+" "+s.slice(19);
 const cards=x.filings.slice().reverse().map((r,i)=>expandable(
    r.number+" · "+fmt(r.filed.eastern),
    `<p lang="en"><strong>${e(r.title)}</strong></p>
     ${r.question?paragraph(local(r.question))+note(local(r.limit)):note(tr("The filing is recorded. Hold the text-based question until the recorded PDF time.","已有送件紀錄。須等到 PDF 所載更新時刻，才依內文提出問題。"))}
     ${dl([[tr("Filing · New York","送件｜紐約"),fmt2(r.filed.eastern)],[tr("Filing · Taipei","送件｜臺北"),fmt2(r.filed.taipei)],
           [tr("PDF time · UTC","文件更新｜UTC"),r.pdfUpdated?fmt(r.pdfUpdated.utc):"—"]])}
     <p>${sourceLink(r.url,tr("Public inspection PDF","公開檢閱檔"))}</p>`, "", i===0)).join("");
 const moments=catalog.inspectionTimes;
 const pick=moments.map(t=>[t,fmt(t)]);
 const focus=moments.indexOf(state.inspectTime);
 return head(tr("Federal Register · Public inspection","美國聯邦公報｜公開檢閱"),
    tr("When could a reviewer ask?","何時能先提出問題？"),
    tr("Filing, the recorded PDF update and legal effect can have different clocks. Replay a public review one second at a time near each release.",
       "送交公開檢閱、PDF 更新與法律生效時間可能不同。逐秒比對各次公布前後可供覆核的資料。"))+
    `<div class="picker flow">
     ${select("inspectTime",tr("Observe through · UTC","查至此刻｜UTC"),pick)}
     <div class="tools">${focus?btn("set",tr("← Earlier","← 較早"),"textlink","inspectTime!"+moments[focus-1]):""}
      ${focus+1<moments.length?btn("set",tr("Later →","較晚 →"),"textlink","inspectTime!"+moments[focus+1]):""}</div>
     ${shortcuts("inspectTime",[["2022-10-07T15:15:00Z",tr("Oct 2022","2022 年 10 月")],
       ["2026-01-13T21:15:07Z",tr("Jan 2026","2026 年 1 月")],["2026-11-16T21:15:11Z",tr("Nov 2026","2026 年 11 月")]])}</div>
    <div class="flow" id="instant-view">
     <div class="metrics clocks">${metric(tr("New York","紐約"),fmt(x.observedBy.eastern))}${metric(tr("Taipei","臺北"),fmt(x.observedBy.taipei))}</div>
     ${note(tr("These times suggest when to look. Check the actual text, access, operative date, coverage and any exceptions separately. A later download cannot prove what someone read earlier.",
     "此處時刻只能提示何時可著手查核。須另查原文、實際存取、生效日、範圍與例外。事後下載無法證實當時有人讀過。"))}
     ${cards||note(tr("No selected filing yet.","選取範圍內尚無送件紀錄。"))}
     <div class="tools">${download("public-inspection",x,tr("Save this view","儲存此時點資料"))}</div>
     ${jsonBox(tr("Recorded filing times","送件時刻紀錄"),x)}</div>`;
}
