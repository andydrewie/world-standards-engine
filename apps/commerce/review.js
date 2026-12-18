const actionName=a=>({
  export:tr("Chip movement","晶片移轉"),advance:tr("Supplier advance","預付貨款"),reserve:tr("Capacity deposit","產能訂金"),
  factor:tr("Receivables financing","應收帳款融資"),inventory:tr("Warehouse finance","倉庫融資"),po:tr("Order financing","訂單融資"),
  credit:tr("Documentary credit","跟單信用狀"),guarantee:tr("Demand guarantee","見索即付保函"),acquire:tr("Supplier acquisition","收購供應商")
})[a]||a;
const roleName=k=>({
  seller:tr("Seller","賣方"), buyer:tr("Buyer","買方"), payer:tr("Payer","付款人"),
  beneficiary:tr("Payee","收款人"), consignee:tr("Consignee","收貨人"), owner:tr("Owner","所有人"),
  operator:tr("Operator","營運商"), endUser:tr("End user","最終使用者"), controller:tr("Controller","控制方"),
  financier:tr("Financier","融資方"),billedTo:tr("Billing entity","開票對象"),recipient:tr("Recipient","收件方"),
  beneficialOwner:tr("Beneficial owner","實質所有人"),user:tr("Compute user","算力使用者"),
  site:tr("Site","場址"),serial:tr("Equipment ID","設備識別碼"),use:tr("End use","最終用途"),
  amountMinor:tr("Amount","金額"),account:tr("Account","帳戶")
})[k]||k;
const fileQuestions=()=>[
 tr("What are we trying to do?","要達成什麼目的？"),tr("What is exchanged?","交換什麼？"),
 tr("Who is involved?","涉及哪些當事人？"),tr("Who owes what?","誰對誰負有什麼義務？"),
 tr("What must be true?","哪些陳述必須屬實？"),tr("What independent support exists?","有哪些獨立佐證？"),
 tr("Which requirements apply?","適用哪些規定？"),tr("What can go wrong?","什麼可能導致損失？"),
 tr("Who bears the loss?","誰承擔損失？"),tr("Which alternatives remain?","還有哪些替代方案？"),
 tr("What would reopen the review?","哪些變更須重審？"),tr("Who can accept the risk?","誰能接受剩餘風險？")];
const findingTitle=c=>lang==="zh"?c.zh:c.question;
const questionLabel=k=>({
 "identity":"依新條件重查交易各方的法人身分。","ownership":"逐層追溯實質所有權，另查控制權。",
 "screening":"依實際當事人及基準日向負責單位取得篩查結果。","license":"取得涵蓋該批貨品、交易對象及用途的有效許可判斷。",
 "end-use":"向獨立查核人確認用途、使用權與限制。","end-user":"確認最終使用者與營運人，另查算力使用權。",
 "account":"透過已知聯絡管道回撥，獨立核對帳戶。","collection":"確認收款授權、受讓權與優先順位。",
 "competing-claims":"暫緩撥款，釐清先順位權利或取得有效解除文件。","capital-stress":"核對可動用現金、到期支出及壓力情境。調整付款後重新送審。",
 "capital-recovery":"重測替代供應商復原期、庫存天數及產線中斷風險。","capital-cap":"確認所有相關額度的總曝險，另計有條件的回收。",
 "filing-scope":"核對實際移轉及當事人是否與送審資料相符。","authority":"取得現行授權表，確認提案與覆核分工。",
 "presentation-match":"另行查驗提示文件，立即保全銀行回覆期限。","policy-conflict":"暫停並核對命令來源、優先順位與例外程序。",
 "priority":"確認擔保有效性、估值與順位。","invoice-balance":"核對先前付款及發票餘額，避免重複支付。",
 "resource-consistency":"查核計量、耗用範圍、良率與委外作業。","custody-chain":"重組交接事件，解決缺漏或矛盾。",
 "ear.permission":"向主管機關核對許可決定與條件。","ear.cloud":"查驗實際算力使用人、用途、設備與適用法規。"
})[k];
function actionFor(c){
 if(lang==="en")return c.next;
 if(c.state==="supported")return "保留佐證，條件改變時重新查核。";
 if(c.state==="outside")return "此項不在本次判斷範圍內。";
 return questionLabel(c.id)||(c.id.startsWith("ear.")||c.id.startsWith("ofac.")?
   "由法務核對適用規定、日期與例外。詳見英文依據。":
   "由負責人核對此項條件與下列紀錄。處理矛盾或補齊證據後再送審。");
}
function headingFor(x,caseId){
 const special={
 "changed-user":tr("Can the new user rely on the old license review?","更換使用者後，原許可審查仍有效嗎？"),
 "export":tr("Can the exporter release 800 accelerators?","可以放行 800 件加速器嗎？"),
 "stress":tr("Can treasury still advance US$40,000?","財務部還能預付 4 萬美元嗎？"),
 "delay":tr("Does one extra day change the decision?","復原期多一天，結論會變嗎？"),
 "cent":tr("Does one cent break the cash floor?","多付一美分就會跌破下限嗎？"),
 "payee":tr("Can an affiliate collect this payment?","關係企業能代收這筆款項嗎？"),
 "one-stack":tr("Can the line still supply 800 units?","產線還能供應 800 件嗎？"),
 "duplicate":tr("Does another lender have a claim?","另有貸方主張權利嗎？"),
 "dispute":tr("Does a sale dispute stop examination?","買賣爭議會停止審單嗎？")};
 return special[caseId]||gloss("case",catalog.cases)||actionName(x.action);
}
function headline(current,change,caseId){
 if(caseId==="older-invoice"&&change?.unresolvedHistory.includes("invoice-balance"))return tr("The US$35,000 request passes on its own. This invoice predates a payment. The later balance is one cent short. Confirm a reversal or use US$34,999.99 and the updated ledger.","單看本次資料，申請的 35,000 美元可送審。但所附發票早於上次付款，實際可用餘額少一美分。請核實沖銷紀錄，或改附最新明細並將金額降至 34,999.99 美元。");
 if(caseId==="reduced-draw")return tr("The updated ledger shows US$15,000.01 paid. This request uses the remaining US$34,999.99. The decision still belongs to a person.","最新明細顯示已付 15,000.01 美元。本次申請餘額 34,999.99 美元，仍須由權責人員決定。");
 if(caseId==="reconciled-draw")return tr("New independent records correct the previous payment figure. The cash test now limits the request to US$35,000.","新的獨立紀錄更正了先前的已付金額。現在現金測試的上限為 35,000 美元。");
 if(caseId==="past-due")return tr("The rent fell due after the previous cash count. Obtain a fresh balance and confirm settlement before changing the limit.","租金已在上次盤點現金後到期。調整限額前，請取得最新餘額並確認清償情形。");
 if(change?.unresolvedHistory.length)return tr("The new file omits an earlier concern. Resolve the original finding before relying on this review.","新檔案漏列先前的疑慮。應先釐清原判斷，才可依賴此次覆核。");
 if(caseId==="changed-user")return tr("The buyer and shipment stayed the same. The end user changed from customer to second-user. Reconfirm who can use the equipment and which permission applies.","買方和貨運安排不變。最終使用者由 customer 改為 second-user。須重新確認設備使用權與適用許可。");
 if(caseId==="stress")return tr("An extra US$20,000 in operating costs leaves US$35,000 under the cash test. The proposed payment exceeds it by US$5,000.","營運支出增加 2 萬美元後，現金測試僅容許支付 35,000 美元。申請額超出 5,000 美元。");
 if(caseId==="delay")return tr("The cash test holds. Recovery now leaves three uncovered days against a two-day tolerance.","現金測試符合。復原期間有三天空窗，超過兩天容許上限。");
 if(caseId==="dispute")return tr("Preserve the issuing bank’s examination and response deadline. Examine the sale dispute separately.","保留開狀銀行的審單與回覆期限。買賣爭議另行處理。");
 if(caseId==="one-stack")return tr("Previously allocated memory leaves a shortage. Confirm the lot schedule before promising the full quantity.","記憶體已有其他分配，造成缺口。承諾全數交付前須確認批次排程。");
 if(current.handoff==="human-review")return tr("The selected checks support referral. Other requirements may apply. ","所選查核項目足以送審。仍須確認其他適用條件。")+advisory();
 if(current.handoff==="reassess")return tr("This is a historical record. Submit a new action with current evidence.","這是歷史紀錄。須以現行證據提出新的行動方案。");
 const ids=current.blocking.concat(current.open);
 const c=current.checks.find(k=>k.id===ids[0]);
 return c?findingTitle(c)+" "+actionFor(c):advisory();
}
function terms(r){
 const p=r.proposal;
 return `<div class="paper flow"><div class="topline"><span class="eyebrow">${tr("Proposed terms","擬議條件")}</span>${mark("r"+p.revision)}</div>
 <h3>${e(p.order)} · ${e(p.product)} × ${p.quantity}</h3>${dl([
 [tr("Requested","申請金額"),money(p.amountMinor)],[tr("Action","行動日期"),r.actionDate],
 [tr("Known by","知悉日"),r.asOf], [tr("Destination","目的地"),p.route.destination],
 ...["buyer","payer","beneficiary","consignee","owner","operator","endUser"].map(k=>[roleName(k),p.roles[k]])])}
 <div class="small">${e(p.id)} · ${e(r.policyId)}</div></div>`;
}
function evidenceDetails(c,r){
 const supporters=r.observations.filter(a=>a.link===c.id||c.refs.includes(a.id));
 return `<p>${e(actionFor(c))}</p>
 <div class="small">${e(c.owner)} · ${code(c.id)} · ${e(c.requirement.edition)}</div>
 <p lang="en">${e(c.explanation)}</p>
 ${lang==="zh"&&c.state!=="supported"?`<p class="small" lang="en">${e(c.next)}</p>`:""}
 ${c.changedTerms?.length?note(tr("Changed terms · ","異動條件 · ")+listText(c.changedTerms)):""}
 ${supporters.map(v=>`<div class="record"><div class="row"><b>${e(v.issuer)}</b>${tag(v.status)}</div><div class="small">${e(v.kind)} · ${e(v.method)} · ${e(v.id)}</div>
 <p class="small">${tr("Known","知悉")} ${e(v.recordedOn)} · ${tr("Coverage","適用期間")} ${e(v.validFrom)} – ${e(v.validThrough)}</p></div>`).join("")}
 ${c.refs.length&&!supporters.length?paragraph(tr("References · ","關聯紀錄 · ")+listText(c.refs)):""}
 ${jsonBox(tr("Condition, scope and source identifiers","條件、範圍與來源識別碼"),c)}`;
}
function checks(r){
 const important=r.blocking.concat(r.open);
 const keys=state.checkGroup==="all"?r.checks:state.checkGroup==="retained"?r.checks.filter(x=>x.state==="supported"):
    important.length?important.map(k=>r.checks.find(c=>c.id===k)):r.checks.filter(x=>x.state==="supported");
 return `<div class="flow">${shortcuts("checkGroup",[["priority",tr("First to review","優先覆核")],["retained",tr("Supported","有佐證")],["all",tr("All checks","所有項目")]])}
 <div>${keys.map((c,i)=>expandable(findingTitle(c),evidenceDetails(c,r),tag(c.state),i===0&&important.length&&state.checkGroup==="priority")).join("")||note(tr("No checks in this selection.","此分類沒有項目。"))}</div></div>`;
}
function changes(v){
 if(!v.previous)return "";
 const before=v.previous.proposal, after=v.current.proposal;
 const paths={amountMinor:tr("Amount","金額"), ...Object.fromEntries(Object.keys(after.roles).map(k=>["roles."+k,roleName(k)])),
  use:tr("Use","用途"),site:tr("Site","廠址"),account:tr("Account","帳戶"),quantity:tr("Units","數量"),"route.destination":tr("Destination","目的地")};
 const rows=Object.entries(paths).filter(([k])=>at(before,k)!==at(after,k)).map(([k,label])=>{
    const format=k==="amountMinor"?money:v=>v??"—";
    return [label,format(at(before,k))+" → "+format(at(after,k))];
 });
 return `<div class="paper flow">
 <div class="row"><h3>${tr("Since the earlier review","相對前次覆核")}</h3>${tag(v.previous.handoff)}</div>
 ${rows.length?dl(rows):paragraph(tr("See the changed record, dates or evidence below.","請查閱下方異動紀錄、時間或證據。"))}
 ${v.unresolvedHistory.length?note(tr("Earlier issues still open · ","先前待解事項 · ")+listText(v.unresolvedHistory),true):""}
 <div class="metrics"><div class="metric"><strong>${v.retainedSupport.length}</strong>${tr("Still supported","仍有佐證")}</div>
 <div class="metric"><strong>${v.reconsidered.length}</strong>${tr("Reconsidered","須重審")}</div></div>
 ${expandable(tr("Which conclusions changed?","哪些結論改變？"),
    v.reconsidered.map(c=>`<div class="record"><strong>${e(c.id)}</strong> · ${e(status(c.before))} → ${e(status(c.after))}
    <div class="small">${e(listText(c.changedTerms))} · ${c.scopeChanged?tr("Different scope","範圍有變"):c.basisChanged?tr("Different basis","佐證有變"):tr("Time or state changed","時間或狀態有變")}</div></div>`).join("")+
    paragraph(tr("Retained · ","仍有效 · ")+listText(v.retainedSupport))+paragraph(tr("Added · ","新增 · ")+listText(v.added))+paragraph(tr("Removed · ","移除 · ")+listText(v.removed)))}</div>`;
}
function memory(v){
 if(!v?.unresolvedHistory.length)return "";
 const prev=v.previous.calculations, cur=v.current.calculations;
 const rows=[];
 for(const [k,label] of [["unpaid",tr("Unpaid balance","未付餘額")],["reserve",tr("Cash limit","現金限額")]]){
  const a=prev.ceilingComponents?.[k], b=cur.ceilingComponents?.[k];
  if(a!=null&&a!==b)rows.push([label,money(a)+" → "+(b==null?tr("Unknown","待查"):money(b))]);
 }
 return `<div class="paper flow"><h3>${tr("Why the earlier file matters","為何須比對前次紀錄")}</h3>
 ${note(tr("Unresolved · ","尚未解決 · ")+listText(v.unresolvedHistory),true)}
 ${rows.length?paragraph(tr("Earlier review → submitted file only","前次覆核 → 單看本次資料"))+dl(rows):""}
 <div class="row"><strong>${tr("This file on its own","單看本次資料")}</strong>${tag(v.current.handoff)}</div>
 <div class="row"><strong>${tr("After comparison","比對後結論")}</strong>${tag(v.handoff)}</div></div>
 <h3>${tr("Current file in isolation","僅就本次資料試算")}</h3>`;
}
function ceiling(r){
 const f=r.calculations;
 if(!Object.keys(f.ceilingComponents||{}).length && !f.bank)return "";
 return `<div class="paper flow"><h3>${tr("How much can fit?","金額上限是多少？")}</h3>
 <div class="metrics">
 ${metric(tr("Requested","申請金額"),money(f.requestMinor))}
 ${metric(tr("Cash test","現金測試"),money(f.reserveCeilingMinor))}
 ${metric(tr("Numeric ceiling","金額限制"),money(f.maximumMinor))}
 ${f.uncoveredDays!=null?metric(tr("Days uncovered","供應空窗天數"),f.uncoveredDays):""}</div>
 <p class="small">${tr("A ceiling addresses the modeled amounts. A missing right or independent stop still prevents referral.","此上限僅計入模型內金額。權利不明或另有禁止理由時，仍不得送請決定。")}</p>
 ${jsonBox(tr("Limits, exposure and stress calculations","限額、曝險與壓力測試"),f)}</div>`;
}
function reviewBody(v){
 const change=v.current?v:null, r=v.current||v;
 return `<div class="aside reverse"><div class="stack">${outcome(v.handoff,actionName(r.action)+" · "+r.asOf,headline(r,change,user.review?"":state.case))}
 ${memory(change)}${ceiling(r)}
 <div class="metrics">${metric(tr("Stops and conflicts","停止或矛盾"),r.blocking.length)}${metric(tr("Evidence gaps","待補項目"),r.open.length)}
 ${metric(tr("Supported","有佐證"),r.checks.filter(c=>c.state==="supported").length)}</div>
 ${checks(r)}</div><aside class="stack">${terms(r)}${changes(v)}
 ${note(advisory())}
 ${go(tr("View the party map","查看角色與流程"),"roles")}</aside></div>`;
}
const at=(obj,key)=>key.split(".").reduce((v,k)=>v?.[k],obj);
function pathsFor(packet){
 const fields=[
  ["proposal.amountMinor",tr("Amount in US cents","金額（美分）"),"integer"],
  ["proposal.quantity",tr("Quantity","數量"),"integer"],
  ["proposal.roles.beneficiary",tr("Payee ID","收款人代號")],
  ["proposal.account",tr("Account ID","帳戶代號")],
  ["proposal.roles.seller",tr("Seller ID","賣方代號")],
  ["asOf",tr("Knowledge date","知悉日"),"date"],["actionDate",tr("Action date","行動日"),"date"]
 ];
 const extra=packet.action==="export"?[
   ["proposal.roles.endUser",tr("End user ID","最終使用者代號")],["proposal.route.destination",tr("Destination code","目的地代碼")],
   ["proposal.use",tr("Use","用途")],["proposal.roles.operator",tr("Operator ID","營運人代號")],
   ["regulatory.licenseThrough",tr("License through","許可有效至"),"date"]
 ]:[["terms.paidMinor",tr("Already paid, cents","已付（美分）"),"integer"],
    ["finance.stressMinor",tr("Extra cash stress, cents","壓力支出（美分）"),"integer"],
    ["finance.restoreDays",tr("Recovery days","復原天數"),"integer"],["finance.outstandingMinor",tr("Existing exposure, cents","既有曝險（美分）"),"integer"]];
 return [...fields,...extra].filter(([key])=>at(packet,key)!=null);
}
function editor(packet){
 if(!isLocal)return "";

 const source=user.raw??JSON.stringify(user.packet??packet,null,2);
 const saved=user.form||{};
 const fixed=pathsFor(packet).map(([k,label,kind])=>
    `<label>${e(label)}<input name="${e(k)}" type="${kind==="date"?"date":"text"}" value="${e(saved[k]??at(packet,k))}" ${kind==="integer"?'inputmode="numeric" pattern="[0-9]{1,13}"':""} required></label>`).join("");
 return `<div class="stack">
 ${note(tr("Make one alternative to the selected example. All existing evidence stays attached to its original scope. Editing a term does not create proof.","以所選範例提出一個替代方案。原證據保留原來範圍，變更條件不能產生佐證。"))}
 <form id="edit-form" class="paper flow"><h2>${tr("Change proposed terms","調整提案條件")}</h2>
 <p>${tr("Use integer US cents. Example · 3,500,001 cents is US$35,000.01. Keep the identifiers in the supplied file.","金額使用整數美分。3,500,001 美分即 35,000.01 美元。請使用檔案中的識別碼。")}</p>
 <div class="inputs">${fixed}</div>
 <div class="tools"><button type="submit" class="btn">${tr("Compare with the example","與範例比較")}</button>
 ${btn("resetFile",tr("Reset","重設"),"textlink")}</div></form>
 <form id="json-form" class="flow"><h3>${tr("Review a structured transaction","覆核結構化交易")}</h3>
 <p class="small">${tr("Synthetic UTF-8 JSON only. Submitting a single file evaluates it in isolation. Include the earlier file to check unresolved history.","僅使用虛構 UTF-8 JSON。單一檔案只能獨立評估，另附舊檔才能追溯先前疑慮。")}</p>
 <label>${tr("Current request","本次提案")}<textarea id="raw" spellcheck="false" rows="10" required>${e(source)}</textarea></label>
 <label>${tr("Earlier request for comparison, optional","舊版提案（選填）")}<textarea id="earlier" spellcheck="false" rows="3">${e(user.prior??"")}</textarea></label>
 <button type="submit" class="btn">${tr("Review JSON","覆核 JSON")}</button></form>
 <div class="notice" role="status" id="edit-state">${tr("A new review does not carry forward any prior authority.","新審查不沿用既有授權。")}</div>
 </div>`;
}
function draftPanel(){
 if(!isLocal)return "";
 const d=user.draft;
 let confirmation="";
 if(d){
  const rows=d.observed.map(a=>`<div class="record"><div class="meta">${tr("Source","來源")} ${a.source+1} · ${a.start}–${a.end}</div>
  <b>${e(roleName(a.field))}</b> · ${e(a.excerpt)} → ${e(a.field==="amountMinor"?money(a.value):a.value)}</div>`).join("");
  const choices=Object.keys(d.current).map(k=>{
    const opts=[["",tr("Choose explicitly","請確認")],...[...new Set([d.current[k],...d.options[k]])].map(v=>[v,k==="amountMinor"?money(v):v])];
    return `<label>${e(roleName(k))}<select required name="${e(k)}">${fields(opts,"")}</select></label>`;
  }).join("");
  confirmation=`<div class="paper flow"><h3>${tr("Interpreted terms · unverified","解析結果｜未查驗")}</h3>${rows}
  ${jsonBox(tr("Source passages and offsets","原文與位置"),d)}
  ${d.concerns.length?note(tr("Ambiguous wording. Restate the proposal and check the original.","語意不明。請重新敘明提案，並核對原文。"),true):
    `<form id="confirmation" class="flow"><div class="inputs">${choices}</div>
    <label>${tr("Reason for this revision","本次修訂理由")}<input type="text" name="reason" minlength="8" maxlength="400" required></label>
    <label class="confirm"><input type="checkbox" name="checked" required>${tr(catalog.confirmation,"我已核對原文，只確認擬議條件。")}</label>
    <button class="btn" type="submit">${tr("Submit terms for comparison","送出條件並比較")}</button></form>`}
  </div>`;
 }
 return `<div class="stack"><form id="source-text" class="paper flow">
 <h3>${tr("What is the request?","提案內容為何？")}</h3>
 ${paragraph(tr("Read one passage per line. The parser proposes an amount, payee or account. Compare the text to the original before choosing. No evidence is added.","每行一段。解析器提出金額、收款人或帳戶。選擇之前先逐一核對原文。本步驟不會新增證據。"))}
 <label>${tr("Synthetic excerpts","虛構原文")}<textarea id="texts" required rows="4">${e(user.texts.join("\n"))}</textarea></label>
 <button class="btn" type="submit">${tr("Find proposed terms","擷取擬議條件")}</button></form>
 <div id="draft-area">${confirmation}</div>
 ${note(tr("A synthetic voice said fourteen thousand. Speech recognition returned forty thousand and appeared to agree with a different document. Agreement alone cannot confirm intent.","合成語音說一萬四千，辨識卻得到四萬，恰與另一文件相符。兩份結果一致仍不能確認原意。"))}</div>`;
}
async function fileReview(){
 const name=state.case,item=catalog.cases.find(c=>c.id===name), packets=catalog.cases.filter(c=>c.action===item.action);
 const pick=`<div class="picker"><div class="formgrid">
 ${select("caseGroup",tr("Action","交易類型"),[...new Set(catalog.cases.map(c=>c.action))].map(k=>[k,actionName(k)]))}
 ${select("case",tr("Example","案例"),options(packets))}</div>
 <div class="tools">${shortcuts("case",[["export",tr("Original order","原始訂單")],["changed-user",tr("New user","更換使用者")],
 ["denied",tr("Refused","許可遭拒")],["stress",tr("Cash stress","現金壓力")],["advance",tr("At limit","恰好達限")],
 ["cent",tr("+1 cent","多一美分")],["delay",tr("+1 day","多一天")],["older-invoice",tr("Older invoice","舊版發票")],
 ["reduced-draw",tr("Reduce by 1¢","少付一美分")],["reconciled-draw",tr("Verify correction","核實更正")]])}</div></div>`;
 const v=user.review||await api(item.previous?"pair":"demo",{name}), r=v.current||v;
 const packet=await api("example",{name});
 const allowEditor=isLocal;
 const title=user.review?tr("Your submitted file","本次送審檔案"):headingFor(r,name);
 const sections=[["review",tr("Findings","評估結果")],["records",tr("Inputs & output","輸入與輸出")],
    ...(allowEditor?[["edit",tr("Edit terms","編輯條件")]]:[]),
    ...(allowEditor&&item.action==="advance"?[["draft",tr("From text","文字擷取")]]:[])];
 if(!sections.some(x=>x[0]===state.fileTab))state.fileTab="review";
 let body;
 if(state.fileTab==="records"){
   const entries=r.questions.map((q,i)=>expandable((i+1)+" · "+fileQuestions()[i],`<pre>${e(JSON.stringify(q.answer,null,2))}</pre>`,mark(q.kind))).join("");
   const source=user.packet??packet;
   const previous=user.review?user.compared:item.previous?await api("example",{name:item.previous}):null;
   body=`<div class="stack"><div class="paper flow"><h3>${tr("Internal review only","限內部覆核")}</h3>
    <p>${tr("The full report contains terms and evidence references. Do not send it to a counterparty. A digest requires a trusted reference retained separately.","完整報告含交易條件與證據索引，不應直接傳給交易對手。摘要須與另存的可信紀錄核對。")}</p>
    <div class="stamp">SHA-256 · ${e(v.digest)}</div>
    <div class="tools">${previous?download("previous",previous,tr("Previous input","前版輸入")):""}
    ${download("request",source,previous?tr("Current input","本次輸入"):tr("Input JSON","輸入 JSON"))}
    ${download("assessment",v,tr("Output JSON","輸出 JSON"))}
    ${user.adjusted?download("confirmation",user.adjusted,tr("Confirmation record","確認紀錄")):""}</div></div>
    <div>${previous?jsonBox(tr("Previous request","前版輸入檔"),previous):""}${jsonBox(tr("Request","輸入檔"),source)}${jsonBox(tr("Full structured output","完整結構化輸出"),v)}</div>
    <h2>${tr("Twelve decision questions","十二個決策問題")}</h2><div>${entries}</div></div>`;
 }else if(state.fileTab==="edit")body=editor(packet);
 else if(state.fileTab==="draft")body=draftPanel();
 else body=reviewBody(v);
 return head(tr("Fictional transaction","虛構交易"),title,
   isLocal?tr("Compare two versions, edit the proposed terms or inspect the full JSON. Synthetic records only.","比較兩個版本、編輯提案條件，或查閱完整 JSON。僅供虛構紀錄使用。"):
   tr("Switch cases to compare saved results. A new end user can reopen several checks while the physical record stays valid.","切換案例比較既有結果。更換使用者可能重啟多項審查，實物流向紀錄仍可有效。"))+
   pick+(user.dirty&&!["edit","draft"].includes(state.fileTab)?note(tr("Showing the last evaluated version. Unsubmitted changes are excluded.","目前顯示上次評估，未送出變更不列入。"),true):"")+
   (user.review?`<div class="tools">${mark(tr("Submitted assessment","自訂評估"))}${btn("resetFile",tr("Restore example","恢復範例"),"textlink")}</div>`:"")+
   tabs("fileTab",sections)+`<div id="file-result">${body}</div>`;
}
