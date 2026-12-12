"""Small and wide versions of the evaluated buyer example."""
import argparse
from html import escape
from pathlib import Path

from research.decision.offer import history
from wse.decision import assess

HERE = Path(__file__).parent


def chart(d, r, zh, mobile):
    t = lambda en,tw: tw if zh else en
    width,height,margin = (360,420,18) if mobile else (980,368,34)
    title=t("Can we back the claim?", "這項承諾有多少佐證？")
    green="#103b34"
    light="#f9faf5"
    accent="#f5bc8d"
    gap=r["energy"]["gapKwh"]
    covered, qualified = (d["energy"][k] for k in ("coveredKwh","qualifiedKwh"))
    assert qualified+gap==covered and gap>0 and r["status"]=="blocked-under-assessed-rules"
    premium=float(r["bid"]["requiredPremium"])
    odds=float(r["bid"]["requiredWinPct"])
    assert d["bid"]["baseBps"]==d["bid"]["offerBps"]==4000
    elements=[
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">',
        f'<title>{title}</title>',f'<rect width="{width}" height="{height}" fill="{green}" rx="14"/>',
        '<g font-family="Arial, Noto Sans TC, Microsoft JhengHei, sans-serif">']
    def text(x,y,msg,size,color=light,bold=400,spacing=0,anchor="start"):
        elements.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{bold}" fill="{color}" letter-spacing="{spacing}">{escape(msg)}</text>')
    def box(x,y,w,h,color):
        elements.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
    text(margin,30 if mobile else 40,t("CUSTOMER BID    /    ILLUSTRATION","客戶報價    /    模擬試算"),11 if mobile else 15,"#b2d7c3",700,1.4)
    text(margin,67 if mobile else 92,title,26 if mobile else 44,light,700,-0.8)
    end=width-margin
    y=109 if mobile else 149
    text(margin,y,t("Total demand","用電需求"),15 if mobile else 21)
    text(end,y,f'{covered:,} kWh',16 if mobile else 23,light,700,anchor="end")
    size=width-margin*2
    w=round(size*qualified/covered)
    box(margin,y+13,w-2,16 if mobile else 24,"#85dbb2")
    box(margin+w+2,y+13,size-w-2,16 if mobile else 24,accent)
    y+=57 if mobile else 73
    text(margin,y,t("Documented","有佐證"),14 if mobile else 19,"#b2d7c3")
    text(end,y,t("Gap","缺口"),14 if mobile else 19,accent,anchor="end")
    text(margin,y+(25 if mobile else 33),f"{qualified:,} kWh",17 if mobile else 26,light,700)
    text(end,y+(25 if mobile else 33),f"{gap:,} kWh",17 if mobile else 26,accent,700,anchor="end")
    y=218 if mobile else 280
    elements.append(f'<path fill="#f5f5ed" d="M0 {y}H{width}V{height-14}q0 14-14 14H14Q0 {height} 0 {height-14}Z"/>')
    if mobile:
        text(margin,248,t("What would cover the cost?","如何回收額外成本？"),20,green,700,-.35)
        text(margin,281,t("At the same price","原價不變"),15,green)
        text(margin,306,t(f"Win chance from 40% to {odds:g}%",f"接單機率從 40% 升至 {odds:g}%"),19,green,700)
        box(margin,327,size,1,"#cad5ca")
        text(margin,356,t("Or at the same 40% chance","或維持 40% 接單機率"),15,green)
        text(margin,384,t(f"US${premium:.2f} more per unit",f"每件加價 {premium:.2f} 美元"),20,green,700)
    else:
        text(margin,314,t("BREAK-EVEN","損益平衡"),15,green,700,1)
        text(margin,344,t("One change at a time","分別試算兩種情境"),18,green)
        text(310,314,t("At the same price","原價不變"),17,green)
        text(310,345,t(f"Win chance 40% → {odds:g}%",f"接單機率 40% → {odds:g}%"),24,green,700)
        box(629,299,1,49,"#cad5ca")
        text(670,314,t("Or at the same 40% chance","或維持 40% 接單機率"),17,green)
        text(670,345,t(f"US${premium:.2f} more per unit",f"每件加價 {premium:.2f} 美元"),24,green,700)
    elements.extend(["</g>",f'<rect x=".5" y=".5" rx="14" width="{width-1}" height="{height-1}" fill="none" stroke="#c9d2c9"/>',"</svg>"])
    return "\n".join(elements)+"\n"


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--check",action="store_true")
    check=cli.parse_args().check
    d=next(history())
    result=assess(d)
    for lang in ("en","zh"):
        for small in (True,False):
            path=HERE/("bid-"+lang+("-small" if small else "")+".svg")
            output=chart(d,result,lang=="zh",small)
            if check:
                if output!=path.read_text():
                    raise SystemExit(f"Changed graphic: {path}")
            else:
                path.write_text(output)
