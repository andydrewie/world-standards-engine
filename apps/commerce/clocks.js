function clockCards(x){
 const stamps=x.sourceClocks;
 const accepted=stamps.filter(r=>r.clock==="acceptance");
 const later=accepted.filter(r=>r.dayOffset>0),earlier=accepted.filter(r=>r.dayOffset<0);
 const map={
  "acceptance":tr("SEC acceptance","美國證管會收件"),
  "publication":tr("Publication metadata","網頁發布資料"),
  "agent-release":tr("Software release","軟體版本發布"),
  "revision":tr("Revised publication","網頁修訂時間"),
  "covered-entry":tr("When covered entries become subject","適用進口貨品起算時刻")
 };
 const fmt=d=>d.slice(0,10)+" · "+d.slice(11,19);
 const items=stamps.slice().reverse().map(row=>{
  const doc=x.public.find(t=>t.references.some(r=>r.id===row.record));
  const label=doc?.id||row.record;
  return `<section class="record"><div class="row"><b>${e(row.key)} · ${e(row.relation==="related-release"?tr("Related news release","相關新聞稿"):map[row.clock])}</b>${evidenceLink(label)}</div>
   <div class="metrics clocks">${metric(tr("New York","紐約"),fmt(row.eastern))}${metric(tr("Taipei & Singapore","臺北與新加坡"),fmt(row.taipei))}</div>
   ${row.relation==="related-release"?paragraph(tr("This timestamp is for the accompanying release. The letter’s first download time is unknown.","此時刻屬於相關新聞稿。無從得知誰何時首次下載信件。")):""}
   ${row.clock==="acceptance"?`<p class="small">${tr("US filing date","美國申報日")} · ${row.referenceDay}</p>`:""}
   ${row.clock==="covered-entry"?paragraph(tr("This is the announced start for covered entries, subject to exceptions.","此為公告列明的適用起算時間，仍有例外。")):""}</section>`;
 });
 const examples=[
  ["B25",tr("The H20 filing","H20 申報"),tr("The SEC accepted this form at 17:22:59 in New York. In Taipei it was already 05:22:59 the following morning. A 15 April Taipei decision needs its own timely source.","美國證管會在紐約時間 17:22:59 收件。當時臺北已是翌日 05:22:59。臺北 4 月 15 日的決策仍須有當時已取得的資料。")],
  ["JAN26",tr("A short import window","進口決策時間極短"),tr("The proclamation’s publication timestamp and the announced start of the duty are 7 hours, 22 minutes and 45 seconds apart. Check coverage and the actual entry. No response time is established.","公告發布時間與適用起點只差 7 小時 22 分 45 秒。須核對適用範圍與實際報關時間。無法由此推算實際應變時間。")],
  ["Q223",tr("When the date runs backwards","申報日期反而較晚"),tr("One form was accepted on Friday in New York and filed on Monday. The replay retains the filing date. Acceptance alone cannot establish public access on Friday.","有一份表格在紐約週五收件，申報日期是週一。回放採用申報日，收件時間不足以證明週五已可公開取得。")]
 ];
 return subhead(tr("Could this record have arrived in time?","這份資料來得及嗎？"),
   tr("A filing date, publication, system acceptance and receipt by a person are different events. This view converts selected timestamps. The main replay follows source dates and cannot settle an intraday choice.","申報日期、資料公開、系統收件與人員收悉各有不同。本頁換算部分時間戳記，主回放採來源日，無法直接判定日內決策。"))+
   (accepted.length?`<div class="metrics">${metric(tr("Filing clocks","申報時間資料"),accepted.length)}
   ${metric(tr("Later date in Taipei","臺北日期較晚"),later.length)}
   ${metric(tr("Earlier date in Taipei","臺北日期較早"),earlier.length)}</div>`:"")+
   examples.filter(([k])=>stamps.some(r=>r.key===k)).map(([,name,body])=>expandable(name,paragraph(body),"",true)).join("")+
   `<div class="section-head rule"><h3>${tr("Selected timestamps","選取的時間戳記")}</h3></div>${items.join("")||note(tr("No selected timestamp by this cutoff.","截至此日沒有選取的時間戳記。"))}`;
}
