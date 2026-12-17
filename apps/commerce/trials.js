const financeTests=k=>({
 "common-evidence":tr("Reconcile across files","跨檔核對"),
 "aggregate-mandate":tr("Combined mandate","合併授權限額"),"crosswalk":tr("Rights across files","跨案權利"),
 "credit-reserve":tr("Reserve for the credit","信用狀準備額"),"policy-export":tr("Shipment mandate","交貨政策"),
 "policy-inventory":tr("Warehouse mandate","倉庫融資政策"),"policy-po":tr("Order mandate","訂單融資政策"),
 "production":tr("Production financing","生產融資"),"proceeds":tr("Combined funding limit","合併融資限制"),
 "sale-status":tr("Performance of the sale","買賣履約"),"shared-claims":tr("Claims on the same assets","同一資產的權利主張"),
 "shared-priority":tr("Right to the proceeds","回收款順位"),"shipment":tr("Shipment conditions","交貨條件"),
 "total-mandate":tr("Overall authority","整體授權"),"warehouse":tr("Warehouse financing","倉庫融資")
})[k]||k;
function reviewBank(b){
 return `<section class="dark flow"><div class="eyebrow">${tr("Independent undertaking","獨立付款承諾")}</div>
 <h2>${e(b.responseDeadline||tr("Deadline missing","尚無回覆期限"))}</h2>
 <h3>${e(status(b.handoff))}</h3>
 <p>${tr("Preserve the issuing bank’s response clock. A sale dispute does not by itself decide whether to honor the instrument.","應保全開狀銀行的回覆期限。買賣爭議本身無法決定是否應履行付款承諾。")}</p>
 <div class="small">${tr("Amount remaining on the instrument","承諾剩餘金額")} · ${money(b.remainingMinor)}</div>
 ${b.urgent?paragraph(tr("Urgent specialist intervention required.","須立即請專業人員介入。")):""}
 ${b.independentStop.length?paragraph(listText(b.independentStop)):""}</section>`;
}
function linkedConflicts(record,labels){
 const {issues,reliance}=record.jointReview.commonEvidence;
 const affects=n=>Object.entries(reliance).filter(([,r])=>r.issueIndexes.includes(n)).map(([k])=>({
  first:tr("Warehouse collateral ceiling","倉儲擔保品上限"),
  second:tr("Production collateral ceiling","生產擔保品上限")
 })[k]||financeTests(k));
 if(!issues.length)return "";
 const explanation={
  "completion-day":tr("The files give incompatible completion dates for one finished batch. Confirm the production log.","同一完工批次有不同完工日。請核對生產日誌。"),
  "stock-line":tr("Compare gross receipts, rejects and allocations line by line. The same available balance can hide a changed count.","逐筆比對收料、報廢及已分配量。可用餘額相同，原始數量仍可能不同。"),
 };
 const filedWith={inventory:tr("Warehouse file","倉庫檔案"),po:tr("Production file","生產檔案"),credit:tr("Bank file","銀行檔案"),export:tr("Shipping file","出貨檔案")};
 return `<div class="paper flow"><h3>${tr("What the separate files miss","合併查核發現")}</h3>
 ${issues.map((i,n)=>`<div class="record"><b>${e(filedWith[i.filedWith])} → ${e(labels[i.target]||tr("Funding","融資"))}</b>
 ${paragraph(i.rule==="permissions"?
    tr("Access records disagree. Ask the grant administrator to confirm permission. The withheld value was excluded.","存取權紀錄不一致。請管理員確認授權。未採用受限內容。"):
    explanation[i.issue]||(i.rule==="objection"?
    tr("A current objection concerns this exact action. Resolve it with the responsible reviewer. An unrelated positive report cannot clear it.","現行異議對應本次行動。須由負責人處理，不能以無關的有利報告解除。"):
    tr("The apparent confirmation depends on an existing source. Obtain a separate check.","表面上獨立的查核依賴既有來源。請另行查證。")))}
 <div class="small">${tag(i.state)} ${affects(n).length?e(tr("Also affects ","連帶影響 ")+listText(affects(n))):""}</div>
 <div class="small">${code(i.issue)} · ${e(listText(i.records))}</div></div>`).join("")}
 </div>`;
}
async function linkedFinancing(){
 const n=state.joint;
 const data=user.finance||await api("joint",{name:n,details:false});
 const file=await api("facility-example",{name:n});
 const credit=data.independentInstrument;
 const r=data.allocation, facts=data.numericalInputs;
 const labels={export:tr("Ship","出貨"),inventory:tr("Finance stock","存貨融資"),po:tr("Fund production","生產融資"),credit:tr("Examine credit","審單")};
 const board=["export","inventory","po","credit"].map(k=>{
   const t=data.components[k];
   return `<div class="record"><div class="row"><b>${e(labels[k])}</b>${tag(t.handoff)}</div>
    ${t.blocking.length||t.open.length?`<p class="small">${e(listText([...t.blocking,...t.open]))}</p>`:""}</div>`;
 }).join("");
 const limits=r.binding.map(k=>({pool:tr("shared recovery","共同回收款"),cash:tr("cash","現金"),first:tr("warehouse","倉庫融資"),second:tr("production","生產限額"),gross:tr("gross credit","總授信")})[k]||k);
 const stop=Object.keys(data.tests).filter(k=>["block","conflict"].includes(data.tests[k])).map(financeTests);
 const reason=stop.length?tr("Resolve these findings before committing further funds · ","投入更多資金前，須先處理以下問題 · ")+listText(stop):
   data.proposedFundingHandoff==="seek-evidence"?tr("An unresolved claim, term or record needs evidence before referral.","權利、條件或紀錄仍待查證。"):advisory();
 const editor=isLocal?
  `<details class="leading" ${user.financeDirty?"open":""}><summary>${tr("Edit all four requests as a linked file","編輯四筆相關交易")}</summary>
  <div class="inside"><form id="linked-form" class="flow">
  <label>${tr("Fictional JSON only · the signed-off scope will not update automatically","僅限虛構 JSON。原覆核範圍不會自動更新。")}
  <textarea id="jointJson" rows="12" required spellcheck="false">${e(user.financeText??JSON.stringify(file,null,2))}</textarea></label>
  <button class="btn">${tr("Re-evaluate all four","重新評估四案")}</button><p id="linked-state" role="status"></p></form></div></details>`:"";
 const ask=`<div class="picker">${select("joint",tr("Linked scenario","關聯情境"),options(catalog.joint))}
 <div class="tools">${shortcuts("joint",[["balanced",tr("At limit","上限")],["overlap",tr("Double use","重複使用")],
 ["change",tr("Rule change","規定改變")],["amendment",tr("License arrives","取得許可")],
 ["repriced",tr("Reduce the draw","降低動用額")],["restored",tr("Exit right","退出權")],["bank-alert",tr("Bank alert","銀行警訊")],
 ["sale-objection",tr("Disputed contract","合約異議")],["priority-gap",tr("Priority gap","順位待查")],
 ["unacknowledged",tr("Before receipt","收到更正前")],["acknowledged",tr("After receipt","收到更正後")],
 ["same-net",tr("Count conflict","數量衝突")],["misfiled",tr("Misfiled objection","放錯檔案的異議")],["one-source",tr("Copied check","重複查核")]])}</div></div>`;
 const stress=data.stockStress;
 return head(tr("Four linked requests · Fictional file","四筆關聯申請｜虛構案件"),tr("Can both loans draw on the same cash?","兩筆融資可以動用同一筆資金嗎？"),
 tr("The warehouse and production teams can each pass a single-file review. Together they may exceed one cash reserve or rely on the same proceeds.","倉庫與生產融資單獨覆核都可能符合條件。合併後可能超過同一筆現金限額，或依賴同一筆回收款。"))+ask+
 (user.financeDirty?note(tr("Changed file. Re-evaluate to see a result.","檔案已變更。請重新評估查看結果。"),true):"")+
 ((user.finance||user.financeDirty)?btn("resetJoint",tr("Restore example","恢復範例"),"textlink"):"")+
 `<div id="facility-result" class="aside reverse" ${user.financeDirty?"hidden":""}><div class="stack">
 ${outcome(data.proposedFundingHandoff,tr("Funding only · ","僅融資部分 · ")+(user.finance?tr("Custom file","自訂檔案"):gloss("joint",catalog.joint))+" · "+data.asOf,reason)}
 ${credit.handoff!==data.proposedFundingHandoff?note(tr("The bank has a different next step. Check its independent response deadline.","銀行須採取不同的下一步，請另查審單回覆期限。")+" "+(credit.responseDeadline||tr("Date unresolved","日期待查"))+" · "+status(credit.handoff)):""}
 ${linkedConflicts(data,labels)}
 <div class="paper flow"><h3>${tr("The combined request","合併申請")}</h3>
 <div class="metrics">${metric(tr("Warehouse","倉庫"),money(facts.warehouse))}
 ${metric(tr("Production","生產"),money(facts.production))}${metric(tr("Total requested","申請總額"),money(r.total))}</div>
 <div class="metrics">${metric(tr("Cash headroom","可用現金"),money(facts.cash))}
 ${metric(tr("Shared proceeds","共同回收款"),facts.relation==="independent"?tr("Separate","分開"):money(facts.pool))}
 ${metric(tr("Joint ceiling","共同上限"),money(r.maximum),listText(limits))}</div>
 ${note(tr("This ceiling tests numerical constraints. The shipment conditions and rights to the cash remain separate.","上限只檢查數值限制。交貨條件及資金權利須另行查核。"))}</div>
 <div>${expandable(tr("Combined checks","合併查核項目"),Object.entries(data.tests).map(([k,v])=>`<div class="record row"><span>${e(financeTests(k))}</span>${tag(v)}</div>`).join(""),"",!!stop.length)}
 ${expandable(tr("If a restriction strands inventory","若限制導致庫存滯銷"),`<div class="metrics">
 ${metric(tr("Stock cost","存貨成本"),money(stress.stockMinor))}
 ${metric(tr("Assumed resale","假設轉售"),money(stress.assumedAlternativeProceedsMinor))}
 ${metric(tr("Exposure after resale","轉售後曝險"),money(stress.strandedStockMinor))}</div>
 ${dl([[tr("Cash if performance required","仍須履約所需現金"),money(stress.grossCashIfPerformanceRequiredMinor)],
 [tr("Conditional exit cash","有條件退出現金"),money(data.conditionalExitCashMinor)]])}
 ${note(tr("These are hypothetical paths. A regulatory restriction cannot create a cancellation right. Check reimbursement, resale permission and costs separately.","此為假設路徑。法規限制不會創造解約權。須另查補償、轉售許可與成本。"))}`)}
 ${jsonBox(tr("Full joint assessment","合併評估明細"),data)}</div></div>
 <aside class="stack">${reviewBank(credit)}
 <div class="paper"><h3>${tr("Separate desk reviews","各單位個別覆核")}</h3>${board}</div></aside></div>
 <p class="small" id="custody-rule">${tr("Internal files for the authorized joint reviewer. Inputs can contain restricted material. A digest can reveal which file was assessed.","限獲授權的合併覆核人員使用。輸入檔可能包含受限資料，雜湊值可供比對送審檔案。")}</p>
 <div class="tools" id="facility-files" ${user.financeDirty?"hidden":""}>${download("linked-proposal",user.financeSaved??file,user.finance?tr("Submitted input","已送出檔案"):tr("Example input","範例輸入"))}
 ${download("linked-assessment",data,tr("Internal results","內部評估結果"))}${go(tr("Test a supplier advance","檢驗預付貨款"),"advance")}</div>${editor}`;
}

function scenePick(current){
 const s=catalog.scenes.find(i=>i.id===state.scene);
 const controls=current==="conditions"?
 select("simDate",tr("Evidence available by","資料截至"),dateList(s.start,s.end))+
 select("simDesk",tr("Reviewing desk","審查角色"),byName(catalog.actors)):
 select("base",tr("Compare with D","與 D 比較"),[["A",tr("A · Conventional","A · 一般審查")],["C",tr("C · Authorized","C · 授權紀錄")]])+
 select("duration",tr("Both need this many days","雙方處理天數"),Array.from({length:6},(_,i)=>[i,i+" "+tr("days","天")]));
 return `<div class="picker"><div class="inputs">${select("scene",tr("Scenario · full story","情境設定｜全程"),options(catalog.scenes))}${controls}</div>
  <div class="tools">${shortcuts("scene",[["receipt",tr("Conflicting recipient","收貨人不符")],
  ["equal",tr("Same-day control","同日對照")],["clerical",tr("Recording error","登錄錯誤")],["clean",tr("Complete","完整紀錄")],["unreported",tr("Unreported change","未通報異動")]])}</div>
  <p class="case-title">${e(local(s))}</p>
 <p class="small">${tr("Training setup. The scenario label can include events outside the selected desk’s file. The assessments below use the dated records only.","演練設定可能預告所選角色尚未知悉的情節。以下僅依當時可見的資料評估。")}</p></div>`;
}
function methods(x){
 const group=Object.entries(x.options).map(([k,o])=>{
   const r=o.report;
   const reasons=r.blocking.length?r.blocking:r.open;
   const facts=r.events.filter(v=>v.kind==="independent"||v.kind==="instruction"||reasons.includes(v.key));
   return `<article class="paper flow"><div class="row"><span class="eyebrow">${k} · ${tr(...accessLabel[k])}</span>${tag(r.handoff)}</div>
   <p>${tr("Worksheet","工作表")} · <strong>${e(status(o.worksheet.handoff))}</strong></p>
   ${reasons.length?paragraph(listText(reasons.map(roleName))):paragraph(tr("All modeled checks support referral.","模型所列項目均支持送審。"))}
   <div class="metrics">${metric(tr("Visible records","可查紀錄"),r.visible.length)}${metric(tr("Access cost now","目前取證費"),money(o.admission.costMinor))}</div>
   ${expandable(tr("What the desk could see","該角色能查到哪些資料"),facts.length?facts.map(f=>
     `<div class="record"><span class="meta">${e(f.known)} · ${e(f.channel)}</span>
     <p><b>${e(roleName(f.key))}</b> · ${e(f.value)}</p><p class="small">${e(f.id)} · ${e(f.source)}</p></div>`).join(""):
      paragraph(tr("No applicable corroborating records on this view.","此範圍內無適用的佐證紀錄。")))}
   ${jsonBox(tr("Full comparison and linked records","完整比較與關係紀錄"),o)}</article>`;
 }).join("");
 return `<div class="flow">${note(tr("The conventional desk sees its own records and public sources. C adds authorized files. D adds hypothetical network access. The worksheet is rerun on each identical set of inputs.","一般審查採用內部與公開紀錄。C 加入授權資料，D 另有假設的網路存取權。每種情境均以相同輸入重跑工作表。"))}
 <div class="row"><h2>${e(x.asOf)}</h2><div class="meta">${tr("Assumed last opportunity","假設最後可行日")} · ${x.optionThrough}</div></div>
 <div class="split">${group}</div>
 ${note(x.matched?tr("All four worksheet decisions match WSE. Any difference across columns comes from the information available. An undisclosed change can fool every method.","四項工作表判斷均與 WSE 一致。各欄差異源於可得資訊。未揭露的異動可能使所有方法都誤判。"):
   tr("An independent comparison differs. Review both files.","獨立比較有差異，請檢查兩份紀錄。"),!x.matched)}
 <div class="tools">${download("experiment-"+state.scene+"-"+x.asOf,x)}${btn("set",tr("Test the economics →","檢驗經濟效益 →"),"textlink","simTab!costs")}</div></div>`;
}
function costs(x){
 const c=x.comparison,a=x.conditions[x.baseline],d=x.conditions.D;
 const lag=x.matchedLagSensitivity.find(r=>String(r.reviewDays)===state.duration);
 const flag=v=>v===true?tr("Yes","是"):v===false?tr("No","否"):"—";
 const costs=`<div class="metrics">${metric(tr("Additional checks","新增資料"),c.additionalRecords)}
 ${metric(tr("Earlier on same record","同一紀錄提早天數"),c.sameRecordLeadDays??"—")}
 ${metric(tr("Additional cost","新增成本"),money(c.incrementalCostMinor))}</div>`;
 const side=(k,v)=>`<div class="paper flow"><h3>${k} · ${tr(...accessLabel[k])}</h3>
 ${dl([[tr("Earliest current signal","目前有效的最早訊號"),v.firstSignalOn],[tr("Access cost to deadline","截至期限的查證費"),money(v.costMinor)],
 [tr("Time left in days","剩餘天數"),v.marginDays],[tr("Ready in time","來得及處理"),lag?flag(k==="D"?lag.candidateTimely:lag.baselineTimely):"—"]])}</div>`;
 let price=note(tr("The file lacks a usable valuation. A numeric benefit is withheld.","缺乏有效估值，無法量化效益。"),true);
 if(c.status==="conditional"&&lag){
   const bound=lag.breakEvenMinor==null?(lag.breakEvenRule==="never"?tr("No break-even","無損益平衡點"):tr("All tested amounts","全部測試金額")):
     ((lag.breakEvenRule==="at-most"?"≤ ":"≥ ")+money(lag.breakEvenMinor));
   price=`<div class="paper flow">
    <div class="eyebrow">${tr("Difference for D · hypothetical US$100,000 remedy","D 的增量價值｜假設可補救 10 萬美元")}</div>
    <div class="metrics">${metric(tr("Break-even benefit","損益平衡效益"),bound)}
    ${metric(tr("No effective remedy","無法補救"),money(lag.netIfNoRemedyMinor))}
    ${metric(tr("Fully effective remedy","補救完全有效"),money(lag.netIfEffectiveMinor))}</div>
    <p>${tr("The economic comparison assumes a lawful right and an achievable response. The record proves neither. Positive results are conditional upper scenarios, never an expected saving.","這項比較假設具有合法權利且可及時行使。紀錄無法證明兩者。正值是附條件的情境上限，並非預期節省金額。")}</p>
   </div>`;
 }
 return `<div class="flow"><h2>${tr("At the last opportunity","最後可行日")} · ${x.optionThrough}</h2>
 <p>${tr("Both desks get the same response time. Move it from zero to two days and check whether the earlier record changes the set of possible actions.","雙方使用相同的處理天數。從零天改為兩天，檢查提早取得紀錄是否增加可行選項。")}</p>
 ${costs}<div class="split">${side(x.baseline,a)}${side("D",d)}</div>${price}
 ${note(tr("Legitimate order · extra access plus delay at US$2,000 per day through the deadline. Later waiting costs remain unobserved here. Net ","正常訂單另計查證費，延遲每日假設 2,000 美元。只算到截止日，後續等待成本未知。淨額 ")+money(c.netIfLegitimateMinor))}
 <p class="small">${tr("All amounts are synthetic. A record that arrives earlier may still miss the action deadline. The outcome and preventable loss at NVIDIA are unknown.","金額均為虛構。即使提前收到紀錄，仍可能來不及行動。輝達的反事實結果與可避免損失未知。")}</p>
 ${jsonBox(tr("All current assumptions and lag tests","假設與時間敏感度"),x)}
 ${download("option-"+state.scene,x)}</div>`;
}
const stepName=k=>({
 request:tr("Request","請求"),dispatch:tr("Sent","發出"),grant:tr("Access","權限"),delivery:tr("Delivered","送達"),
 acknowledgement:tr("Acknowledged","確認收悉"),verification:tr("Checked","獨立查驗"),disposition:tr("Action","處理"),
 closure:tr("Closed","結案"),history:tr("Earlier notice","先前通知"),stops:tr("Stop resolved","停止事項排除"),
 merchant:tr("Order review","交易審查")
})[k]||k;
function correspondence(x){
 const title=tr("A sender can record dispatch before the recipient has seen the notice.","發文方完成寄送時，收件方可能還沒看見通知。");
 return `<div class="picker"><div class="inputs">
 ${select("notice",tr("Scenario · full story","情境設定｜全程"),options(catalog.notice))}
 ${select("dayN",tr("Review date","覆核日"),dateList("2026-12-01","2026-12-15"))}
 ${select("deskN",tr("Desk","角色"),[["exporter",tr("Exporter","出口商")],["distributor",tr("Distributor","經銷商")]])}</div>
 <div class="tools">${shortcuts("notice",[["sent",tr("Sent","已發出")],["delivered",tr("Delivered","已送達")],["complete",tr("Closed","已結案")],["corrected",tr("Corrected","已更正")],["hidden",tr("Unreported","未通報")]])}</div>
 <p class="small">${tr("Training setup. Names describe the full scenario. The result below covers only what this desk could know by the selected date.","演練名稱概括完整情節。以下僅顯示所選角色截至當日可知的結果。")}</p></div>
 <div class="aside reverse"><div class="stack">
 ${outcome(x.handoff,(state.deskN==="exporter"?tr("Exporter","出口商"):tr("Distributor","經銷商"))+" · "+state.dayN,x.challenge?local(x.challenge):advisory())}
 <div>${x.agreementSteps.map(s=>expandable(stepName(s.id),paragraph(local(s)),tag(s.state))).join("")}</div></div>
 <aside class="stack">${note(title)}<div class="paper flow"><h3>${tr("Order alone","僅審查訂單")}</h3>${tag(x.merchant.handoff)}
 <h3>${tr("Visible receipt","可見回執")}</h3>
 ${x.receipt?dl([[tr("Request","請求代號"),x.receipt.request],[tr("Received","送達日期"),x.receipt.received],[tr("Purpose","用途"),x.receipt.purpose]]):
 paragraph(tr("No usable receipt here.","此處無可用回執。"))}</div>
 <p class="small">${tr("This is a registered example. It tests correspondence, not the identity of a sender. The separate local receiver exercise checks signatures and repeat use.","這是登錄案例，用於核對紀錄是否相符，無法辨識實際發送者。簽章與重複使用另由本機程式演練。")}</p>
 ${jsonBox(tr("Complete internal record","完整內部紀錄"),x)}
 ${download("notice-"+state.notice+"-"+state.deskN+"-"+state.dayN,x,tr("Save internal file including agreement and terms","儲存含協議與條款的內部檔案"))}</aside></div>`;
}
async function trials(){
 const chosen=state.simTab;
 let body="";
 if(chosen==="notice")body=correspondence(await api("notice",{name:state.notice,date:state.dayN,actor:state.deskN}));
 if(chosen==="conditions")body=scenePick(chosen)+methods(await api("trial",{name:state.scene,date:state.simDate,actor:state.simDesk}));
 if(chosen==="costs")body=scenePick(chosen)+costs(await api("option",{name:state.scene,baseline:state.base}));
 if(chosen==="trace"){
   const x=await api("trace",{name:state.trace});
   const names=[tr("Matched events","事件相符"),tr("Corrected record","紀錄更正"),tr("Withdrawn event","撤回事件"),
     tr("Altered transfer","交接異常"),tr("Statement only","只有聲明"),tr("Restricted access","查閱受限")];
   body=`<div class="stack">${select("trace",tr("EPCIS event file","EPCIS 事件檔案"),catalog.trace.map((k,i)=>[k,names[i]]))}
   ${outcome(x.result.handoff,x.trace.profile,tr("Commissioning, dispatch and receipt describe the physical lot. A record does not establish who operated the equipment afterwards.","建檔、出貨與收貨描述實體批次。紀錄無法證明後來由誰操作設備。"))}
   ${dl([[tr("Active events","有效事件"),x.trace.activeEventIDs.length],[tr("Reasons to reopen","重審原因"),listText(x.trace.suspensionReasons)]])}
   ${jsonBox(tr("Event history and scope","事件歷程與範圍"),x.trace)}${checks(x.result)}
   ${download("epcis-"+state.trace,x)}</div>`;
 }
 return head(tr("Evidence experiments · Fictional transactions","證據實驗｜虛構交易"),
 tr("What did the extra record change?","多一份紀錄，改變了什麼？"),
 tr("Compare the same order across four information conditions. A conflict warrants investigation. It cannot establish intent or diversion.","以同一訂單比較四種資訊條件。紀錄衝突值得調查，不能據此判斷意圖或轉移。"))+
 tabs("simTab",[["conditions",tr("Access","資料存取")],["costs",tr("Cost & time","成本與時間")],
 ["notice",tr("Notices","交接通知")],["trace",tr("Custody","保管鏈")]])+body;
}
