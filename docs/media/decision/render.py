"""Render both landing pages directly from the evaluated rollout."""
from html import escape
from pathlib import Path
import argparse

from wse.rollout import compare
from wse.records import ROOT, load

HERE = Path(__file__).parent


def art(data, zh, small):
    w, h = (360, 515) if small else (980, 496)
    p = 18 if small else 31
    t = lambda a,b: b if zh else a
    ink, cream, grey, line = "#12352f", "#fffef9", "#516963", "#d4dcd7"
    colors = {"ready":"#126447","review":"#915106","blocked":"#a2311d"}
    labels = {"ready":t("Ready","可送審"),"review":t("Review","待釐清"),"blocked":t("Blocked","未通過")}
    title = t("Six tools. Four results changed.", "六台設備，四項判斷改變。")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
             f'<title>{title}</title>',
             f'<rect width="{w}" height="{h}" rx="14" fill="{cream}"/>',
             f'<path d="M0 14Q0 0 14 0H{w-14}Q{w} 0 {w} 14V104H0Z" fill="#102f2a"/>',
             '<g font-family="Arial, Noto Sans TC, Microsoft JhengHei, sans-serif">']

    def text(x,y,label,size,fill=ink,weight=400,spacing=0):
        parts.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}">{escape(label)}</text>')

    def rule(y):
        parts.append(f'<path d="M{p} {y}H{w-p}" stroke="{line}"/>')

    def arrow(x,y):
        parts.append(f'<path d="M{x} {y}h18m-6 -5 6 5-6 5" fill="none" stroke="#7a9288" stroke-width="1.6"/>')

    rows = data["summary"]
    switched = [k for k,(a,b,_) in rows.items() if a!=b]
    assert set(switched)=={"ProbeLog-3","TrayCount-16","WaferMap-21","BinSort-7"} and len(rows)==6
    text(p,30,t("PRODUCTION   /   SAMPLE REVIEW","生產設備   /   模擬審查"),11 if small else 14,"#b8dccc",700,1.35)
    if small:
        text(p,63,t("Six tools.","六台設備。"),25,cream,700,-0.6)
        text(p,89,t("Four results changed.","四項判斷改變。"),25,cream,700,-0.6)
    else:
        text(p,78,title,38,cream,700,-1.2)
        for i,k in enumerate(("ProbeLog-3","TrayCount-16","WaferMap-21","ReelTrack-8","BinSort-7","EtchQueue-34")):
            x = 782+i*28
            parts.append(f'<rect x="{x}" y="40" width="19" height="32" rx="4" fill="{("#f0b789" if k in switched else "#466e65")}"/>')

    profiles = [
        ("ProbeLog-3",t("Isolation test failed","隔離測試未通過"),"isolate","no","matched","R42"),
        ("TrayCount-16",t("Recovery test covers another build","復原測試的版本不符"),"recovery","unknown","wrong-scope","R62"),
        ("WaferMap-21",t("Integrity and recovery confirmed","完整性與復原皆已確認"),"recovery","yes","matched","R67"),
        ("BinSort-7",t("Integrity passed. Isolation still open.","完整性通過，隔離測試仍待確認"),"integrity","yes","matched","R37")]
    for x,label in zip((p,122,243) if small else (p,240,414,581),
                       (t("TOOL","設備"),t("WED","週三"),t("FRI","週五"),t("DECISIVE EVIDENCE","關鍵證據"))):
        text(x,133,label,12 if small else 14,grey,700,1.1)
    rule(145)
    for i,(name,why,key,state,fit,ref) in enumerate(profiles):
        a,b,_=rows[name]
        hit=next(c for c in data["reviews"][name][1]["checks"] if c["id"]==key)
        assert (hit["state"],hit["fit"],hit["refs"]) == (state,fit,[ref])
        y=(171+i*74) if small else (188+i*66)
        text(p,y,name,14 if small else 20,ink,700)
        text(122 if small else 240,y,labels[a],14 if small else 20,grey,400)
        arrow(195 if small else 346,y-5)
        text(243 if small else 414,y,labels[b],15 if small else 20,colors[b],700)
        text(p if small else 581,y+26 if small else y,f"{ref}  ·  {why}",14 if small else 18,grey)
        rule((216+i*74) if small else (211+i*66))
    footer=t("Two others kept their status.","其餘兩台設備的結論維持不變。")
    if small:
        text(p,467,footer,15,ink,700)
        text(p,491,t("Ready means ready for human review.","「可送審」仍需由負責人決定。"),14,grey)
    else:
        text(p,459,footer,19,ink,700)
        text(405,459,t("Ready means ready for human review.","「可送審」仍需由負責人決定。"),18,grey)
    parts.extend(['</g>',f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="{line}"/>','</svg>'])
    return "\n".join(parts)+"\n"


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--check",action="store_true")
    args=cli.parse_args()
    data=compare(load(ROOT/"research/decision/revision/ledger.json"))
    for lang in ("en","zh"):
        for small in (True,False):
            path=HERE/("review-"+lang+("-small" if small else "")+".svg")
            value=art(data,lang=="zh",small)
            if args.check:
                if path.read_text()!=value:
                    raise SystemExit(f"Out of date: {path}")
            else:
                path.write_text(value)
