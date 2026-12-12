"""Translate the line-start exercise into one namespaced set of Lean rules."""
from .board import DOMAINS, dependencies, materials
from .board_rules import BIND, all_of, plan
from .portfolio import fact

FAMILIES = {"labor":"people", "environment":"environment", "rights":"technology"}
AREAS = {
    "commercial":["Demand & timing","需求與時程"],
    "finance":["Funding","資金"],
    "people":["People & safety","人員與安全"],
    "operations":["Plant & recovery","廠務與復原"],
    "environment":["Environment","環境與社區"],
    "technology":["Process rights","製程權利"],
    "customers":["Customer consent","客戶同意"],
    "authority":["Authority & exit","權限與退出"],
}
ROUTES = {
    "manager":["Delegated manager · check appointment, mandate and limits","授權經理人 · 核對任命、委任與權限"],
    "board":["Board · check committee review and reserved matters","董事會 · 核對委員會審查及保留事項"],
    "shareholders":["Board proposal → shareholders · verify reservation and procedure","董事會提案 → 股東會 · 核對保留事項及程序"],
    "unknown":["Route open · obtain articles and delegation","核決路徑未定 · 取得章程及授權"],
}
# Exact fields on which a reviewed attestation depends, in addition to
# actor, site, start, action, option ID and label. Never rewrite old bindings.
EXTRA = {
    "demand":"objectives target",
    "funding":"priceDate low high",
    "safety":"labor days",
    "utilities":"days environment",
    "customer":"target days environment grant transfer",
    "governance":"owner route basis low high priceDate transfer grant",
}
STREAMS = [*EXTRA, *(f"{family}.{key}" for family in FAMILIES for key in BIND[family])]
TESTS = {
    "demand":("commercial","continuity-commercial-viability",
              ["Demand for the first lot","首批需求"],["Sales","業務"],
              ["Verify a dated order with volume, delivery window and cancellation terms.","核對訂單日期、數量、交期及解約條款。"]),
    "delivery":("commercial","continuity-commercial-viability",
                ["First lot by customer deadline","按期交付首批產品"],["Scheduling","生管"],
                ["Allow for water recovery testing. Resequence work or renegotiate the delivery date.","納入回收水測試時間，重排工序或協商新交期。"]),
    "funding":("finance","financial-accounting",
               ["Entity funding through the high estimate","法人資金涵蓋估計上限"],["Treasury","財務"],
               ["Confirm accessible TWD at this entity on the commitment date. Group assets cannot establish liquidity.","確認承諾日該法人可用的新臺幣資金，集團資產無法證明流動性。"]),
    "safety":("people","labor-human-rights",
              ["Shift safety review","輪班安全審查"],["Safety lead","職安主管"],
              ["Obtain the crew safety review, including fatigue and relief coverage.","取得含疲勞與替班安排的班組安全評估。"]),
    "utilities":("operations","facilities-local-operations",
                 ["Capacity and fallback","廠務供應與備援"],["Plant engineer","廠務工程師"],
                 ["Check power, water, cooling and tested recovery for the proposed load.","核對用電、用水、冷卻及負載復原測試。"]),
    "community":("environment","sustainability-environment",
                 ["Additional community impact","新增社區影響"],["Environmental lead","環安主管"],
                 ["Refer changed off-site effects for independent assessment. This model cannot determine their acceptability.","廠外影響變動須另行評估，本模型無法判定可接受性。"]),
    "customer":("customers","contracts-ip-competition",
                ["Buyer acceptance of this process and site","客戶同意製程與場址"],["Account lead","客戶經理"],
                ["Get written acceptance of this line, partner, qualification plan and schedule.","取得客戶對產線、協力廠、認證計畫及時程的書面同意。"]),
    "governance":("authority","corporate-governance",
                  ["Validated route and cancellation exposure","確認核決路徑與解約風險"],["Governance officer","公司治理主管"],
                  ["Check articles, reserved matters, committees, conflicts, signing limits and non-refundable commitments.","查核章程、保留事項、委員會、利益衝突、簽署上限及不可退還的承諾。"]),
}


def qualify(expr, family):
    if expr["op"] == "fact":
        return fact(family+"."+expr["key"])
    if expr["op"] == "not":
        return {"op":"not","arg":qualify(expr["arg"],family)}
    return {"op":expr["op"],"args":[qualify(e,family) for e in expr["args"]]}


def compile_rules():
    rules, metadata, sources = [], {}, {}

    def add(key, interpretation, domain, when, needs, effect, info):
        rules.append(dict(id=key,interpretationId=interpretation,profiles=["TW"],
                          domains=[domain],applies=when,requires=needs,effect=effect))
        metadata[key] = dict(info, streams=sorted((dependencies(when) | dependencies(needs)).intersection(STREAMS)))

    for family, area in FAMILIES.items():
        specs = plan(family)
        sources.update(materials(family,specs))
        for spec in specs:
            key = family+"."+spec["id"]
            when = qualify(spec["when"],family)
            if family == "rights":
                when = all_of("transfer",when)
            info = {k:spec[k] for k in ("title","owner","next","authority","observes")}
            add(key, "board."+key+".v1", DOMAINS[family], when, qualify(spec["needs"],family),
                spec["effect"],dict(info,area=area,family=family))

    for key, (area, domain, title, owner, action) in TESTS.items():
        when = fact("offsite" if key=="community" else "always")
        needs = {"delivery":all_of("startOnTime","lineOnTime","waterOnTime"),
                 "governance":all_of("governance","routeDeclared","priced"),
                 "funding":all_of("funding","priced")}.get(key,fact(key))
        add(key, "exercise."+key+".v1", domain, when, needs, "block" if key=="delivery" else "condition",
            dict(title=title,owner=owner,next=action,area=area,authority=[],family="exercise",observes=[]))
    return rules, metadata, sources

