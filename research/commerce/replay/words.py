"""Read-only audit of date boundaries and human-readable payloads. Run from any cwd."""
from collections import defaultdict
from pathlib import Path
from datetime import date, timedelta
import argparse, json, re, sys
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(BASE))
from wse.commerce import history as h, ecosystem as graph


cli=argparse.ArgumentParser()
cli.add_argument("--details",action="store_true")
args=cli.parse_args()

events,sources,original=h._data()
rows=original
mat=(events,sources,rows)
findings=[]
def check(test,description):
    if not test:findings.append(description)
def text(x):return json.dumps(x,ensure_ascii=False)
def prev(on):return (date.fromisoformat(on)-timedelta(days=1)).isoformat()
def view(day,a="observer",c="B"):
    return h.view(day,a,c,_material=mat)
def index(day):
    return graph.index(day,rows=rows)
def test_scope(day,id,pattern,where="index"):
    records=view(day)["context"] if where=="view" else index(day)["links"]
    r=next((r for r in records if r['id']==id),{})
    for f,t in r.items():
        if not isinstance(t,str):continue
        m=re.search(pattern,t,re.I)
        if m:findings.append([day,where,id,f,m[0]])
# Challenged phrases carry another fact or prematurely disclose what to look for.
for id in ["UP-001","UP-013","UP-101","UP-036","UP-037"]:
    test_scope("2024-02-21",id,r"H20(?!0)|2329|\bHopper\b" if id=="UP-001" else r"H20(?!0)|2329")
for id,day,pattern in (
    ("UP-018","2023-02-28","later abbreviated|後來的簡表"),
    ("UP-021","2023-02-28","later abbreviated|後來的簡表"),
    ("UP-026","2023-02-28","later abbreviated|後來的簡表"),
    ("DN-106","2023-03-21","later publication|中繼資料日期較晚"),
    ("DN-100","2024-05-29","later FY2025|後來披露"),
    ("DN-102","2024-11-20","appeared later|較晚才公布"),
    ("CT-037","2025-01-30","April 9|4 月 9|69 days|69 天"),
    ("CR-018","2025-02-26","later H20|後來的 H20|phased ERP"),
    ("DN-031","2025-04-14","Fort Worth|沃斯堡"),
    ("CT-016","2026-11-06","California|加州")):
    test_scope(day,id,pattern)
test_scope("2025-01-30","CT-037","April 9|4 月 9|69 days|69 天","view")
# Chinese/English rendering dates are not inferred from event keys.
for ix in ("h20-application",):
    item=next(x for x in view("2025-07-14")["public"] if x["id"]==ix)
    check("口頭" not in item["question"]["zh"],"h20-application zh asserts oral medium")
    task=view("2025-07-14")["evaluation"]["priorities"]["options"]["latest"]
    check("口頭" not in task["task"]["zh"],"desk.STEPS h20-application zh asserts oral medium")
# Track dates embedded in public text, markers and links. Future targets were public.
# Never parse …/2026/12/2026.12.10-… as 20 December. Support dotted
# document dates and compact timestamps as well as ordinary ISO days.
datesp=r"20(2[0-9])([./-]?)(0[1-9]|1[012])\2(0[1-9]|[12][0-9]|3[01])(?=(?:[0-9]{6})?(?:\D|$))"
check([m.group(0) for m in re.finditer(datesp,"/2026/12/2026.12.10-Letter")]==["2026.12.10"],"path-date boundaries")
check(len(re.findall(datesp,"20261222120304 2026-12-22 2026/12/22 20261222"))==4,"time marker detection")
for r in [*rows,*events]:
    when=r.get('known',r.get("publicOn"))
    for k,v in r.items():
        if k in {'sha256','targetDate','effectiveOn'}:continue
        for m in re.finditer(datesp,text(v)):
            hit='20'+m[1]+'-'+m[3]+'-'+m[4]
            if hit<=when:continue
            if r['id'] in {'CR-015','CR-021'} and k=='period':continue
            findings.append([when,"unexpected embedded date",r["id"],k,hit])
# Tagged release, product article, rollout announcement and published interviews differ.
fleet={"CT-039":"2026-03-12","FD-007":"2026-05-22","FD-008":"2026-06-04","CT-015":"2026-08-14","CT-021":"2026-11-30","CT-026":"2026-12-04","CT-029":"2026-12-07"}
for key,start in fleet.items():
    for date_cut in (prev(start),start):
        seen=set(view(date_cut)["fleetRecords"])
        check(seen=={k for k,d in fleet.items() if d<=date_cut},[date_cut,"Fleet timeline"])
# Cross-study equality checks and possible discrepancies.
keys={'findings':None,'controls':None,'critique':'records','upstream':'sources','downstream':'sourceRecords','environment':None,'finance':'sources'}
dates=defaultdict(list)
for lane,field in keys.items():
    src=json.loads((BASE/f'research/commerce/nv-{lane}/sources.json').read_text())
    if field:src=src[field]
    if isinstance(src,list):src={o["id"]:o for o in src}
    for key,row in src.items():
        dates[row.get("sha256")].append((lane,key,row.get("known",row.get("publicBy"))))
    for r in original:
        if r["lane"]!=lane:continue
        d=src[r["source"]]
        check(d["sha256"]==r["sha256"] and d["url"]==r["url"] and (d.get("known",d.get("publicBy"))==r["known"] or r["id"] in {"CR-012","UP-055","UP-057","UP-070"} and r["known"]>=d.get("known",d.get("publicBy"))),["lane delta",r["id"]])
date_tensions=[v for k,v in dates.items() if k and len({x[2] for x in v})>1]
# Full structural test at every event day and prior day for public disclosure boundaries.
public_rows={x["id"]:x['publicOn'] for x in events}
public_links={x["id"]:x["known"] for x in rows}
boundaries=sorted({day for start in list(public_rows.values())+list(public_links.values())for day in (prev(start),start) if graph.FIRST<=day<=h.LAST})
for day in boundaries:
    known={k for k,on in public_links.items() if on<=day}
    g=index(day)
    check({r['id'] for r in g["links"]}==known,[day,"graph"])
    check(all(k in known for group in g["overlapGroups"].values() for k in group),[day,"overlap leaks"])
    if day<h.FIRST:continue
    public={k for k,on in public_rows.items() if on<=day}
    v=view(day)
    check(set(v['ecosystem']['ids'])==known and {x["id"]for x in v["public"]}==public,[day,"public scope"])
    check(all(i["id"]in known for i in v["context"]),[day,"context"])
    check(all(ref['known']<=day for p in v["public"]for ref in p["references"]),[day,"citations"])
    check(all(x["knownFrom"]<=day and all(z["event"] in public for z in x["inputs"])for x in v["calculations"].values()),[day,"calc"])
    check(all(x["known"]<=day and set(x["records"])<=public and (not x["matchedBy"] or x["matchedBy"] in public)for x in v["geography"]),[day,"geography"])
    check(not any(v["permissions"].values()) and not any(g["permissions"].values()),[day,"permission"])
    check(not v["evaluation"]["noticeView"],[day,"private"])
    check(all(not u["evidenceForLot"] and set(u["publicContext"])<=known|public for u in v["unknowns"]),[day,"gaps"])
    check(all(x["known"]<=day for x in v["evaluation"]["h20Milestones"]),[day,"milestone"])
    check(not(day<"2026-03-12" and v["fleetRecords"]),[day,"Fleet"])
    check(not(day<"2026-11-30" and "100,000" in text(v)),[day,"count"])
# Direct notices, including same-actor comparisons of cutoff changes.
private={"aug22-notice":"2022-08-26","oct23-accelerated":"2023-10-23","h20-notice":"2025-04-09","h20-duration":"2025-04-14"}
rolen=0
for day in sorted({d for key,sent in private.items()for d in (prev(sent),sent,prev(public_rows[key]),public_rows[key])}):
    m=h.matrix(day,_material=mat)
    for actor,conditions in m["desks"].items():
        for condition,result in conditions.items():
            rolen+=1
            v=h.view(day,actor,condition,since=prev(day),_material=mat)
            check(result==v["evaluation"],[day,actor,condition,"matrix divergence"])
            is_recipient=actor in ("exporter","regulator") and condition!="B"
            expected={k for k,sent in private.items()if sent<=day and is_recipient}
            check({n["id"]for n in result["noticeView"]}==expected,[day,actor,condition,"notice"])
            check(not any(result["permissions"].values()) and not result["shipmentDecision"] and not result["actualIntervention"],[day,"decision"])
            check(all(d["known"]<=prev(day) for d in v["change"]["previous"]["noticeView"]),[day,"previous"])
            if day<"2025-04-15":
                check(not re.search(r'h20Indication|h20-estimate|\$5\.5bn|55 億美元',text(v)),[day,actor,condition,"charge leak"])
            if day<"2025-04-15" and not is_recipient:
                check("h20-notice" not in text(v),[day,actor,condition,"notice leak"])
out={"graphRows":len(rows),"filingsEvents":len(events),"dateChecks":len(boundaries),"directComparisons":rolen,
     "issues":len(findings),"sourceDateComparisons":date_tensions,"findings":findings}
if not args.details:out["findings"]=findings[:80]
print(json.dumps(out,ensure_ascii=False))
if findings: raise SystemExit(1)
