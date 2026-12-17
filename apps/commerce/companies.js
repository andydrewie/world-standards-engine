// The selected date limits even the relationship labels and source counts.
 // Never infer a physical or financial flow between named entities.
function marketLane(row){
 if(row.status!=="documented"||row.from===row.to)return "";
 const apex=row.from==="NVIDIA"||row.to==="NVIDIA";
 if(row.lane==="upstream")return apex?"silicon":"partners";
 if(row.lane!=="downstream")return "";
 if(["device evidence terms","amended credit terms","security interest terms","borrowing evidence"].includes(row.relationship))return "credit";
 if(!apex)return [row.from,row.to].includes("CoreWeave")?"contracts":"partners";
 if(/distribution/.test(row.relationship))return "channels";
 if(/cloud|managed|capacity|access|GPU |safeguards|equity/i.test(row.relationship))return "compute";
 return "systems";
}
function commercialGraph(g){
 const lanes=[
 ["silicon",tr("Manufacturing","製造與零件")],
 ["systems",tr("Systems","伺服器與整合")],
 ["channels",tr("Distribution","經銷")],
 ["compute",tr("Compute","算力供應")],
 ["contracts",tr("Cloud relationships","雲端商務關係")],
 ["credit",tr("Financing","融資條款")],
 ["partners",tr("Other links","其他關係")]
 ];
 const m=new Map();
 for(const row of g.links){
   const k=marketLane(row);
   if(!k)continue;
   if(!m.has(k))m.set(k,new Map());
   const names=[row.from,row.to].sort();
   const key=names.join(" | ");
   const seen=m.get(k);
   if(!seen.has(key))seen.set(key,{names,rows:[]});
   seen.get(key).rows.push(row);
 }
 if(!m.size)return note(tr("No named commercial links in this selection by that date.","截至當日，這批資料尚未記載具名商務關係。"));
 const choices=lanes.filter(([k])=>m.has(k));
 const k=m.has(state.sector)?state.sector:choices[0][0];
 const center=["credit","partners"].includes(k)?"":k==="contracts"?"CoreWeave":"NVIDIA";
 const pairs=[...m.get(k).values()].map(({names,rows})=>{
   const label=names.filter(v=>v!==center).join(" · ");
   return {label,rows,id:rows[0].id};
 }).sort((a,b)=>b.rows.length-a.rows.length||a.label.localeCompare(b.label,"en"));
 const active=pairs.find(p=>p.id===state.pair)||pairs[0];
 const focus=active.rows.find(row=>row.id===state.claim)||active.rows[0];
 const box=tr("Named commercial relationships","具名商務關係");
 const prompt=tr("Choose a pair to inspect the public record. Each line joins two names in one claim. A plan or announcement cannot establish a shipment.","選擇一組關係查看來源。每條線只表示一項陳述中的兩方。規劃或公告不足以證實出貨。");
 const group=k==="credit"?tr("Separate borrowers and institutions","不同借款主體與金融機構"):
                           tr("Other named pairs","其他具名關係");
 const picker=(key,label,value,chosen,cls)=>btn("channel",label,cls,key+"!"+value,
                         'id="map-'+key+"-"+value+'" aria-pressed="'+(chosen===value)+'"');
 return `<section class="marquee" id="companies" aria-label="${e(box)}">
 <div class="row"><h2>${box}</h2><span class="meta">${e(g.asOf)}</span></div>
 <p>${prompt}</p>
 <div class="segments">${choices.map(([v,title])=>picker("sector",title,v,k,"segment")).join("")}</div>
 <div class="relationship">
 <div class="paths"><div class="hub">${e(center||group)}</div>
 <div class="runs">${pairs.map(p=>picker("pair",p.label,p.id,active.id,"route")).join("")}</div></div>
 <div id="market-card" tabindex="-1" class="flow">
 <div class="meta">${tr("Records","紀錄")} ${active.rows.length} · ${tr("Source groups","來源組")} ${new Set(active.rows.map(r=>r.overlap)).size}</div>
 ${edgeRecord(focus)}
 ${active.rows.length>1?`<p class="small">${tr("Select a record by publication date","依公開日期選取紀錄")}</p><div class="chips">${active.rows.map(r=>picker("claim",r.known+" · "+r.id,r.id,focus.id,"itemlink")).join("")}</div>`:""}
 <div class="tools">${[focus.from,focus.to].map(n=>btn("directory",tr("All records","所有紀錄")+" · "+n,"textlink",n)).join("")}</div>
 </div></div></section>`;
}
