"""Offline comparison in USD millions. Python 3.9+, standard library only."""
from datetime import date
from decimal import Decimal as D
import json, pathlib

data=json.loads(pathlib.Path(__file__).with_name("sources.json").read_text())
issuers=data["issuer"]

def edges(fact):
    """Inclusive outer envelope, assuming conventional nearest-place rounding."""
    row=data["ixbrl"][fact]
    value=D(row["printed"])*D(10)**(int(row["scale"])-6)
    radius=D(10)**(-int(row["decimals"])-6)/2
    return value-radius,value+radius

def day(source,field="filingDate"):
    return date.fromisoformat(issuers[source][field])

notice=day("april","reportDate")
print("Feb filing to Apr 9 notice, days:",(notice-day("fy25")).days)
print("Apr 9 notice to public filing, days:",(day("april")-notice).days)
jan,apr,add,rev=[edges("q1.f-"+n) for n in ("584","583","607","609")]
assert jan[1]==D("81.5") and apr[1]==D("287.5")
print("Gross ceilings for separately frozen advance pools, Jan 26 / Apr 27:",jan[1],apr[1])
print("Quarter movement residual, NOT refunds:",jan[0]+add[0]-rev[1]-apr[1],
      jan[1]+add[1]-rev[0]-apr[0])
assert 1813+6493-6228==2078  # Q1 Note 8, all deferred revenue
assert D(4538)-D("0.5")>edges("q1.f-534")[1]  # CFO vs machine precision
h=edges("q1.f-579")[0]
extra=max(h,D(4538)-D("0.5")-edges("q1.f-532")[1])
print("Conditional remaining Q1 cohort floors using order line / plus CFO allocation")
# Opening and closing stocks printed in $m in each Balance Sheet Components note.
for source,stock,cost in [("q1",4310,578),("q2",3154,705),("q3",2770,703),("fy26",2739,797)]:
    closing_min=D(stock)-D("0.5")
    other_max=D("2095.5")+edges(source+".f-"+str(cost))[1]
    print(day(source),*[max(D(0),closing_min-other_max+v) for v in (h,extra)])
print("Incremental net H20 cash benefit: unidentified")
