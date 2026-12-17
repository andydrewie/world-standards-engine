"""Bilingual case index. These are authored experiments with fictional actors and terms."""
from __future__ import annotations

from . import components, operations, regulation
from .examples import base, document, observation
from .wire import need

# name, action, reference scenario, English, Traditional Chinese. A comparison evaluates
# the reference again. None of the saved cases hard-codes an outcome in its input.
INDEX = (
    ("export", "export", None, "Release 800 accelerators", "放行 800 件加速器"),
    ("changed-user", "export", "export", "A different company will use the chips", "最終使用者改為另一家公司"),
    ("declaration", "export", "export", "Only the distributor’s statement remains", "只剩經銷商的聲明"),
    ("opposed", "export", "export", "The site review contradicts the declaration", "現場查核與聲明不符"),
    ("restricted", "export", "export", "The reviewer cannot inspect the end-use file", "覆核人無權查閱用途文件"),
    ("expired", "export", "export", "The stated license ended yesterday", "許可昨日到期"),
    ("denied", "export", "export", "The application was refused", "申請遭駁回"),
    ("late-correction", "export", "export", "A refusal is learned on the following day", "隔天才得知否定紀錄"),
    ("new-use", "export", "export", "The customer proposes compute rental", "客戶擬改供算力出租"),
    ("cloud", "export", "new-use", "A new access review arrives", "收到新的存取審查紀錄"),
    ("new-destination", "export", "export", "The consignee asks for another destination", "收貨人要求改送他國"),
    ("seal", "export", "export", "The receiving seal differs", "收貨時封條不符"),
    ("partial", "export", "export", "A receipt is genuine but lacks a dispatch", "收貨紀錄屬實，卻缺出貨紀錄"),
    ("reexport", "export", None, "Review a reexport from Taiwan", "審查自臺灣再出口的貨物"),
    ("domestic-transfer", "export", None, "Review a transfer within Singapore", "審查新加坡境內移轉"),
    ("rule-before", "export", None, "18 November · the earlier record", "11 月 18 日｜先前的紀錄"),
    ("rule-after", "export", "rule-before", "19 November · the rule changes", "11 月 19 日｜規則改變"),
    ("stake-49", "export", None, "Blocked owners hold 49.99% together", "受封鎖股東合計持股 49.99%"),
    ("stake-50", "export", "stake-49", "One more basis point changes the review", "多一個基點，判斷隨之改變"),
    ("single", "export", None, "An exporter reviews its own file", "出口商先檢查自有檔案"),
    ("bilateral", "export", "single", "A consignee shares selected records", "收貨人提供部分紀錄"),
    ("network", "export", "bilateral", "A qualified third party confirms end use", "獨立第三方核實最終用途"),
    ("meter", "export", None, "A plant claims 800 units but supports at most 799", "工廠申報 800 件，紀錄最多支持 799 件"),
    ("meter-correction", "export", "meter", "A corrected reading changes the bound", "更正讀數後，產量上限改變"),
    ("copied", "export", None, "Two reports share a meter", "兩份報告使用同一筆電表資料"),
    ("materials", "export", None, "Two lots support the assembly plan", "兩批零件足以支應組裝計畫"),
    ("one-stack", "export", "materials", "One more memory stack is already committed", "另有一組記憶體已承諾供貨"),
    ("other-site", "export", "materials", "A valid certificate names the wrong plant", "證書有效，廠址卻不符"),
    ("advance", "advance", None, "Test the $35,000 reserve boundary", "檢查 35,000 美元的準備金界線"),
    ("payee", "advance", "advance", "The supplier requests payment to an affiliate", "供應商要求改付關係企業"),
    ("payee-mandate", "advance", "payee", "Collection rights arrive before the callback", "已收到代收授權，仍待回撥確認"),
    ("payee-verified", "advance", "payee-mandate", "A known contact confirms the account", "透過既有管道確認帳戶"),
    ("ordinary", "advance", None, "Before the extra $20,000 stress", "尚未增加 20,000 美元壓力支出"),
    ("stress", "advance", "ordinary", "Keep the $40,000 request under stress", "壓力情境下仍申請 40,000 美元"),
    ("cent", "advance", "advance", "One cent above the limit", "高於上限一美分"),
    ("delay", "advance", "advance", "One more day without supply", "供應中斷再多一天"),
    ("part-paid", "advance", None, "The buyer asks for $25,000 after an earlier draw", "已有部分清償，買方再申請 25,000 美元"),
    ("older-invoice", "advance", "part-paid", "A higher request carries an older invoice", "加大付款金額，卻附上舊版發票"),
    ("reduced-draw", "advance", "part-paid", "Use the recorded balance and trim one cent", "依最新餘額少付一美分"),
    ("reconciled-draw", "advance", "part-paid", "Independent reviewers correct the paid amount", "經獨立查核後更正已付金額"),
    ("rent", "advance", None, "Protect a $7,000 rent payment due tomorrow", "保留明日應付租金 7,000 美元"),
    ("past-due", "advance", "rent", "Rent fell due. Has the cash balance caught up?", "租金已到期，帳上可用資金已更新嗎？"),
    ("trough", "advance", "advance", "Cash arrives after a payment falls due", "款項到期後才有現金流入"),
    ("watch", "advance", "advance", "Credit quality deteriorates", "信用狀況惡化"),
    ("insolvency", "advance", "watch", "An insolvency review begins", "進入破產審查"),
    ("directives", "advance", "advance", "Two mandatory instructions collide", "兩項強制指示互相矛盾"),
    ("reserve", "reserve", None, "Reserve wafer capacity with escrow", "以託管款預訂晶圓產能"),
    ("unsecured", "reserve", "reserve", "The deposit loses escrow protection", "預付款失去託管保障"),
    ("factor", "factor", None, "Finance one receivable", "承作一筆應收帳款融資"),
    ("duplicate", "factor", "factor", "A second financier claims the same invoice", "另一家金融機構也主張同一債權"),
    ("shortfall", "factor", "factor", "A senior claim leaves one cent too little", "先順位債權讓擔保短少一美分"),
    ("inventory", "inventory", None, "Lend against a warehouse receipt", "以倉單辦理融資"),
    ("warehouse-claim", "inventory", "inventory", "Another facility names this lot", "另一筆融資也列出此批貨物"),
    ("po", "po", None, "Finance production before delivery", "交貨前提供生產融資"),
    ("cancel", "po", "po", "The customer can cancel", "買方有權撤單"),
    ("credit", "credit", None, "Examine a documentary credit", "審查跟單信用狀"),
    ("dispute", "credit", "credit", "The underlying sale is disputed", "基礎買賣發生爭議"),
    ("drawn", "credit", "credit", "An earlier drawing used part of the credit", "信用狀額度已有部分動用"),
    ("deadline", "credit", "credit", "The examination deadline has passed", "審單回覆期限已過"),
    ("injunction", "credit", "dispute", "The bank receives a court order", "銀行收到法院命令"),
    ("guarantee", "guarantee", None, "Review an independent demand guarantee", "審查獨立見索即付保函"),
    ("late-demand", "guarantee", "guarantee", "Presentation follows expiry", "提示已超過效期"),
    ("acquire", "acquire", None, "Buy a component supplier", "收購零組件供應商"),
    ("consent", "acquire", "acquire", "A key customer withheld change-of-control consent", "主要客戶拒絕控制權變動"),
    ("integration", "acquire", "acquire", "Add the integration cost", "計入整併成本"),
)
CATALOG = {row[0]: dict(zip(("id", "action", "previous", "en", "zh"), row, strict=True)) for row in INDEX}
need(len(CATALOG) == len(INDEX), "duplicate example name")


def _omit(x, key, role="verifier"):
    x["evidence"].remove(observation(x, key, role))


def _prime(x, name):
    """A replacement, stated on its own facts. These are wholly synthetic records."""
    p, f, t = x["proposal"], x["finance"], x["terms"]
    if name in {"reexport", "domestic-transfer"}:
        x["regulatory"] = regulation.example("reexport" if name == "reexport" else "in-country")
        p["route"] = {k: x["regulatory"][k] for k in ("leg", "origin", "destination")}
        start = p["route"]["origin"]
        for e in x["entities"]:
            if e["id"] in ("maker", "depot"):
                e["country"] = start
    if name in {"rule-before", "rule-after"}:
        day = "2026-11-18" if name == "rule-before" else "2026-11-19"
        x.update(actionDate=day, asOf=day)
        x["regulatory"].update(licenseMatches=False, licenseFrom=None, licenseThrough=None,
                                licenseConditions=None)
    if name in {"stake-49", "stake-50"}:
        for suffix in ("a","b"):
            x["entities"].append(dict(id="flag-"+suffix,kind="organization",country="US",
                                      group="G-"+suffix.upper(),label="Test holder "+suffix.upper()))
        z = 2499 if name == "stake-49" else 2500
        x["regulatory"]["ownership"] = dict(
            target="customer", complete=True, blocked=["flag-a", "flag-b"],
            stakes=[{"owner": who, "entity": "customer", "bps": n} for who, n in (
                ("flag-a", 2500), ("flag-b", z), ("owner", 7500-z))])
    if name == "cloud":
        p["use"] = "compute-rental"
        x["regulatory"] = regulation.example("cloud")
    if name == "denied":
        x["regulatory"] = regulation.example("refused")
    if name == "expired":
        x["regulatory"]["licenseThrough"] = "2026-12-14"
    if name in {"single", "bilateral", "network"}:
        x["asOf"] = {"single": "2026-12-12", "bilateral": "2026-12-13", "network": "2026-12-14"}[name]
    if name in {"meter", "meter-correction", "copied"}:
        x["asOf"] = {"meter": "2026-12-13", "meter-correction": "2026-12-14", "copied": "2026-12-15"}[name]
        x["operations"] = operations.example("copied" if name == "copied" else "corrected")
    if name in {"materials", "one-stack", "other-site"}:
        x["components"] = components.sample({"materials": "aligned", "one-stack": "short",
                                             "other-site": "alias"}[name])
    if name in {"payee-mandate", "payee-verified"}:
        p["roles"]["beneficiary"] = "affiliate"
        p["account"] = "ACCOUNT-9"
        t["collectionBasis"] = "mandate"
    if name in {"ordinary", "stress"}:
        p["amountMinor"] = 4_000_000
    if name == "ordinary":
        f["stressMinor"] = 2_500_000
    if name == "cent":
        p["amountMinor"] += 1
    if name == "delay":
        f["restoreDays"] += 1
    if name in {"part-paid", "reduced-draw"}:
        p["amountMinor"] = 2_500_000 if name=="part-paid" else 3_499_999
        t["paidMinor"] = 1_500_001
    if name in {"older-invoice", "reduced-draw", "reconciled-draw"}:
        x["asOf"] = x["actionDate"] = "2026-12-16"
    if name in {"rent","past-due"}:
        x["actionDate"] = "2026-12-19"
        x["asOf"] = "2026-12-15" if name=="rent" else "2026-12-17"
        f["ladder"] = [dict(id="rent",on="2026-12-16",recordedOn="2026-12-14",kind="outflow",
                            basis="committed",amountMinor=700000,source="landlord")]
    if name == "trough":
        f["ladder"] = [dict(id="FLOW-" + str(n), on=d, recordedOn="2026-12-12", kind=k,
                             amountMinor=a, basis="committed", source="register-2")
                       for n, (d, k, a) in enumerate((("2026-12-17", "outflow", 250_000),
                                                        ("2026-12-18", "receipt", 300_000)), 1)]
    if name in {"watch", "insolvency"}:
        f["distress"] = "watch" if name == "watch" else "insolvent"
    if name == "directives":
        t["directives"] = [dict(id="RULE-" + d, action="advance", mode=d, source=source, owner="board",
                                recordedOn="2026-12-10", validFrom="2026-12-10",
                                validThrough="2026-12-31", withdrawnOn=None)
                           for source, d in (("order", "require"), ("cash-mandate", "forbid"))]
    if name == "unsecured":
        t.update(refund="unsecured", security="none")
    if name in {"duplicate", "warehouse-claim"}:
        t["claims"] = [dict(id="CLAIM-31", creditor="other-bank", facility="L-2", asset=t["asset"],
                            amountMinor=2_000_000, state="active", source="statement-113",
                            recordedOn="2026-12-14", effective="2026-12-12", verified=True)]
    if name == "shortfall":
        t.update(security="junior", seniorMinor=1_500_001, haircutBps=None)
    if name == "cancel":
        t["cancellable"] = True
    if name in {"dispute", "injunction"}:
        t["dispute"] = True
    if name == "drawn":
        t["paidMinor"] = 1_500_001
    if name == "deadline":
        t["bankDeadline"] = "2026-12-14"
    if name == "injunction":
        t["injunction"] = True
    if name == "late-demand":
        t["expiry"] = "2026-12-13"
    if name == "consent":
        t["changeConsent"] = False
    if name == "integration":
        t["integrateMinor"] = 250_000


def case(name):
    need(type(name) is str and name in CATALOG, "unknown commerce example")
    sample = CATALOG[name]
    x = base(sample["action"])
    p = x["proposal"]
    _prime(x, name)
    source = sample["previous"]
    while source:
        p["revision"] += 1
        source = CATALOG[source]["previous"]
    # In a paired case, keep every unchanged original observation. Author records
    # only on a genuinely new basis. Incomplete changes below never reissue evidence.
    original = case(sample["previous"]) if sample["previous"] else None
    if original is None:
        document(x, issue="2026-12-14" if name in {"credit", "guarantee", "duplicate", "warehouse-claim", "trough", "rent","part-paid"} else "2026-11-14")
    else:
        from .profile import required, relationship
        before = {e["id"]:e for e in original["links"]}
        x["links"], x["evidence"] = original["links"], original["evidence"]
        changed = [k for k, rule in required(x["action"]).items()
                   if before[k] != relationship(x, rule)]
        if changed:
            document(x, changed, issue=x["asOf"])
    if name == "older-invoice":
        # This packet, considered alone, does not reveal the intervening draw.
        document(x, ["invoice"], issue="2026-12-12")
    if name == "late-correction":
        x["asOf"] = "2026-12-16"
        original_check = observation(x, "end-user")
        x["evidence"].append(dict(original_check, id="second-opinion", value=False,
                                  issuer="independent-review-2", origin="field-visit-2",
                                  source="review-61", recordedOn="2026-12-16"))
    elif name == "changed-user":
        x["entities"].append(dict(id="second-user", kind="organization", country="SG",
                                  group="G-Y", label="Meadow Analytics"))
        p["roles"]["endUser"] = "second-user"
    elif name in {"declaration", "opposed", "restricted"}:
        if name == "declaration":
            _omit(x, "end-user")
        elif name == "opposed":
            observation(x, "end-use")["value"] = False
        else:
            observation(x, "end-use")["access"] = "private"
    elif name in {"new-use", "new-destination"}:
        if name == "new-use":
            p["use"] = "compute-rental"
        else:
            p["route"]["destination"] = "JP"
    elif name in {"seal", "partial"}:
        if name == "seal":
            x["custody"]["events"][-1]["seal"] = "SEAL-9"
        else:
            x["custody"]["events"].pop(1)
    elif name in {"rule-before", "rule-after", "expired", "denied", "cloud"}:
        # No record in this file attests to a usable permission. A known refusal is
        # tested independently of the lack of an eligible permission.
        if name == "expired":
            for role in ("claimant", "verifier"):
                observation(x, "license", role)["validThrough"] = "2026-12-14"
        else:
            x["evidence"] = [r for r in x["evidence"] if r["link"] != "license"]
    elif name in {"single", "bilateral", "network"}:
        for k in ("consignee", "custody", "end-user", "end-use"):
            observation(x, k)["recordedOn"] = "2026-12-13" if k in {"consignee", "custody"} else "2026-12-14"
    elif name == "payee":
        p["roles"]["beneficiary"] = "affiliate"
        p["account"] = "ACCOUNT-9"
    elif name == "payee-mandate":
        _omit(x, "account")
    elif name == "payee-verified":
        document(x, ["account"], issue=x["asOf"])
    return x


def sample_pair(name):
    need(name in CATALOG, "unknown commerce comparison")
    source = CATALOG[name]["previous"]
    need(source, "this case has no predecessor")
    return case(source), case(name)
