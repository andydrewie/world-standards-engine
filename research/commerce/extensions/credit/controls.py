from wse.commerce import library,engine,examples

def see(k,fx=500):
    p=library.case(k)
    p["finance"]["metrics"]["fxMoveBps"]=fx
    r=engine.evaluate(p)
    c=r["calculations"]
    if "sensitivity" not in c:
        print(k,r["handoff"],r["blocking"],p["terms"]["bankDeadline"],c)
        return
    s=c["sensitivity"]
    print(k,r["handoff"],r["blocking"],"ceiling",c["reserveCeilingMinor"],"extra days",c["aboveToleranceDays"],"FX bps",fx,"combined effect",s["fxAndCommodityDeltaMinor"],"floating",s["floatingCostDeltaMinor"])
for fx in [500,-500,None]:
    see("advance",fx)
for k in ["stress","cent","delay","reserve","dispute","late-demand","deadline"]:
    see(k)
p=library.case("advance")
p["proposal"]["currency"]="EUR"
try: print('EUR',engine.evaluate(p)["handoff"])
except ValueError as e: print('EUR rejected',e)
