"""Versioned board mappings. Numeric facts are computed here. Lean combines the propositions."""
import re

from .portfolio import fact

AS_OF = "2026-12-12"
HORIZON = "2027-12-31"
BANKS = {
    "04231910": ("2882", "Cathay United Bank", "國泰世華商業銀行", "0130338"),
    "03750168": ("2881", "Taipei Fubon Commercial Bank", "台北富邦商業銀行", "0125608"),
    "03077208": ("2891", "CTBC Bank", "中國信託商業銀行", "8220244"),
}
ACTORS = {
    "labor": {"22099131":"2330", "47217677":"2303", "12868358":"3231"},
    "environment": {"86522210":"6505", "11913502":"1101", "22099131":"2330"},
    "bank": {k:v[0] for k,v in BANKS.items()},
    "treasury": {k:v[0] for k,v in BANKS.items()},
    "rights": {"22099131":"2330", "47217677":"2303"},
}
# Form metadata doubles as the allowed type list. Null always means unknown.
FIELDS = {
    "labor": {
        "ordinary": ("bool","Ordinary manufacturing shifts¹","一般製造業班別¹"),
        "day": ("int","Peak workday · minutes","單日最長工時 · 分鐘"),
        "month": ("int","Month overtime · minutes","當月加班 · 分鐘"),
        "cycle": ("int","Three-month overtime · minutes","三個月加班 · 分鐘"),
        "staff": ("int","Covered employees incl. branches","含分支機構的適用員工數"),
        "flex": ("bool","Extended limit elected","採用彈性延長工時"),
        "union": ("bool","Union present","有工會"),
        "filed": ("date","Filing date","報備日期")},
    "environment": {
        "ordinary": ("bool","Reviewed change within scope¹","變更已確認屬評估範圍¹"),
        "deadline": ("date","Binding milestone","原核定期限"),
        "revised": ("date","Requested replacement, if any","擬變更期限（選填）"),
        "completion": ("date","Planned completion","預定完成日")},
    "bank": {
        "domestic": ("bool","New domestic non-cloud processing¹","新訂境內非雲端作業¹"),
        "material": ("bool","Material under reviewed impact test","經評估屬重大性委外"),
        "subcontract": ("bool","Further delegation planned","擬再委託"),
        "policyVersion": ("text","Governing policy version","適用制度版本")},
    "treasury": {
        "previous": ("text","Prior schedule ID","前版限額表編號"),
        "candidate": ("text","Schedule relied on","擬採用限額表編號"),
        "major": ("bool","Major operating policy change","重大營運政策變更")},
    "rights": {
        "domestic": ("bool","Domestic sublicense only","僅限境內再授權"),
        "soleOwner": ("bool","Single rights holder","單一權利人"),
        "tradeSecret": ("bool","Article 2 criteria established","已確認第 2 條要件")},
}
# Keys identify distinct streams. Dependencies limit reuse after changes.
BIND = {
    "labor": {"roster":"day month cycle", "unionConsent":"union flex", "meetingConsent":"union flex",
              "announcement":"flex", "filing":"staff flex filed"},
    "environment": {"baseline":"deadline", "agency":"deadline revised", "industry":"deadline revised"},
    "bank": {k:"policyVersion" + extra for k,extra in {
        "policy":"","delegation":" material subcontract", "contract":" subcontract", "continuity":" material subcontract",
        "noticeClause":"","writtenNotice":"","drill":" material subcontract","subcontractConsent":" subcontract"}.items()},
    "treasury": {"board":"candidate","mandate":"candidate","delegate":"candidate",
                 "regulator":"candidate","filing":"previous candidate major"},
    "rights": {k:"domestic soleOwner tradeSecret" for k in ("provenance","license","ownerConsent")},
}
NAMES = {
    "labor":["Production ramp","擴產排班"], "environment":["Environmental commitment","環評承諾"],
    "bank":["Bank outsourcing","銀行委外"], "rights":["Technology transfer","技術移轉"],
    "treasury":["OBU investment limits","國際金融業務分行投資限額"]}
LIMITS = {
    "labor":["¹ One directly employed adult on ordinary eight-hour manufacturing shifts (40-hour week) in Taiwan. Assume necessary overtime only and no new rest-day or holiday shifts. Count all relevant overtime, including rest days and cross-site time. No emergency, special authorization or Art 84-1 arrangement. Verify the agreed month and fixed three-month cycle. Pay, breaks, health and actual attendance remain separate.",
             "¹ 臺灣製造業一名直接僱用之成年勞工，每日正常工時八小時，每週四十小時。限有必要的延長工時，不新增休息日或假日班。計入既有休息日及跨廠加班。排除緊急、特殊核准及第 84-1 條情況。確認約定月份與固定三個月週期。工資、休息、健康及實際出勤另查。"],
    "environment":["¹ Existing, effective EIA commitment with a binding date. Developer and instrument reviewed. No filing-only exception, new assessment, stop order or post-completion expansion. A target date cannot establish actual completion.",
                   "¹ 已審查開發單位及有效環評文件的拘束期限。排除僅須備查、重新環評、停工及完工後擴建情形。預定日期不代表已履行。"],
    "bank":["¹ New domestic non-cloud customer information processing by a domestic bank. Excludes foreign, FX and existing contracts. Materiality requires a documented assessment of operational, information and customer impact. Check privacy and sector restrictions separately.",
            "¹ 本國銀行新訂境內非雲端客戶資料處理委外，排除境外、外匯及既有契約。重大性須評估營運、資訊與客戶影響。另查個資及業別限制。"],
    "treasury":["Taiwan OBU foreign-currency securities limits only. Check issuer exclusions, combined investment limits and individual trade authority separately. An internal publication establishes no external approval.",
                "僅評估臺灣國際金融業務分行外幣有價證券限額表。發行人限制、合計投資限額及個別交易權限另查。內部公告無法證明主管機關核准。"],
    "rights":["A licensee proposing to sublicense a reviewed, sole-owner trade secret in Taiwan. No finding of intent or absence of hidden material. Export, foreign law, patents and customer terms require separate review.",
              "僅適用已確認之單一所有人營業秘密境內再授權。無法推定意圖或排除隱匿資料。出口、外國法、專利與客戶條款另查。"],
}

def all_of(*keys):
    return {"op":"all","args":[fact(k) if isinstance(k,str) else k for k in keys]}

def any_of(*keys):
    return {**all_of(*keys),"op":"any"}

def neg(key):
    return {"op":"not","arg":fact(key) if isinstance(key,str) else key}


def plan(family):
    """One expression tree per obligation. Applicability and the test are distinct."""
    rules = []
    def add(key, source, title, fix, owner, needs=None, when=None, block=False, observes=""):
        rules.append(dict(id=key, authority=source.split(), title=list(title), next=list(fix), owner=list(owner),
                          needs=needs or fact(key), when=when or fact("inScope"),
                          effect="block" if block else "condition", observes=observes.split()))
    review = ("Scope reviewer","範圍審查人")
    domain = {"labor":"labor-act","environment":"env36","bank":"bank-policy bank-offshore",
              "rights":"tw-tsa2","treasury":"bank-obu"}[family]
    add("boundary",domain,("Applicable entity, regime and date","適用主體、制度及日期"),
        ("Confirm actor, activity, jurisdiction and edition. Escalate exceptions.","確認主體、活動、管轄與版本。例外情形須另審。"),
        review,fact("inScope"),fact("always"))
    if family == "labor":
        hr = ("Workforce lead","人資主管")
        add("roster","labor-act labor-rules",("Complete work records","工時紀錄完整性"),
            ("Reconcile the worker’s schedule with all attendance and overtime records.","比對該員班表、出勤及加班紀錄。"),hr,all_of("roster","consistent"),observes="day month cycle staff")
        add("day","labor-act",("Workday ≤ 720 minutes","單日工時 ≤ 720 分鐘"),
            ("Redistribute work above twelve hours before launch.","啟動前重新分配逾十二小時的工作。"),hr,block=True,observes="day")
        add("month","labor-act",("Monthly overtime · 46 or 54 hours","每月加班 · 46 或 54 小時"),
            ("Reduce the load or establish the extended regime with its own approvals.","降低工時或確認彈性制度及其核准。"),hr,block=True,observes="month flex")
        add("cycle","labor-act labor-rules",("Fixed quarter ≤ 138 overtime hours","固定三個月加班 ≤ 138 小時"),
            ("Rebalance across the agreed cycle, including this month.","重排含本月的約定週期。"),hr,when=all_of("inScope","flex"),block=True,observes="cycle month")
        consent=("Confirm prior consent for this regime. A management memo cannot replace it.","確認此工時制度之事前同意，管理層備忘錄不足。")
        add("unionConsent","labor-act",("Union consent","工會同意"),consent,hr,when=all_of("inScope","extension","union"),observes="union flex")
        add("meetingConsent","labor-act",("Labor-management meeting consent","勞資會議同意"),consent,hr,when=all_of("inScope","extension",neg("union")),observes="union flex")
        add("announcement","labor-rules",("Immediate workplace announcement","立即公告"),
            ("Retain evidence of the required announcement following consent.","保留取得同意後立即公告之證明。"),hr,when=all_of("inScope","extension"))
        add("filing","labor-act labor-rules",("Extended hours filing · 30+ workers","彈性工時報備 · 30 人以上"),
            ("Document receipt by the competent authority no later than the day before implementation.","取得主管機關於實施前一日以前收件之證明。"),hr,
            all_of("filing","timely"),all_of("inScope","flex","large"),observes="staff filed")
    if family == "environment":
        owner=("Project director","專案主管")
        add("baseline","env17 env36",("Developer and approved obligation","開發單位與核定承諾"),
            ("Verify the current assessment, conclusion, milestone and named developer.","查核現行環評文件、結論、期限與開發單位。"),owner,observes="deadline")
        changed=all_of("agency","industry")
        # The common branch prevents irrelevant missing approval from masking a
        # schedule that works (or fails) under either possible operative date.
        test=any_of(all_of("old","new"),all_of(changed,"new"),all_of(neg(changed),"old"))
        add("deadline","env16 env17 env36",("Meet the operative commitment","遵守有效承諾期限"),
            ("Use the original date until both the environmental and industry authorities approve this amendment. Accelerate or replan.","環評與目的事業主管機關均核准本次變更前，仍按原期限加速或重排。"),owner,test,block=True,observes="completion deadline revised")
    if family == "bank":
        risk=("Bank risk lead","銀行風險主管")
        add("policy","bank-policy",("Operative board-approved policy","董事會核定之有效制度"),
            ("Verify approval of the exact outsourcing rules and their effective version.","確認董事會核准之委外規範與生效版本。"),risk,observes="policyVersion")
        add("delegation","bank-policy",("Authority for this mandate","本案核決權限"),
            ("Follow the approved authority matrix for this transaction.","依核定權責層級取得本案同意。"),risk,observes="policyVersion")
        add("contract","bank-contract",("Written safeguards","書面契約保障"),
            ("Complete the written terms, including supervisory access, customer protection and termination.","完成書面條款，含監理查核、客戶保障及終止安排。"),risk)
        add("continuity","bank-continuity",("Risk, continuity and exit","風險、應變及退場"),
            ("Document impact, emergency response and an executable exit mechanism.","記錄影響、緊急應變及可執行的退場機制。"),risk)
        add("notice","bank-notice",("Customer notice","客戶告知"),
            ("Verify the customer contract clause or written notification.","核對客戶契約告知條款或書面通知。"),risk,any_of("noticeClause","writtenNotice"))
        add("drill","bank-continuity",("Enhanced controls and exercise plan","強化控管及演練計畫"),
            ("Review materiality. For material services plan regular or ad hoc scenario tests or exercises.","複核重大性。重大業務須安排定期或不定期情境測試或演練。"),risk,
            when=all_of("inScope","material"),observes="material")
        add("subcontractConsent","bank-subcontract",("Subcontract limits and written consent","再委託限制與書面同意"),
            ("Restrict further delegation and obtain written consent under the agreement.","依契約限制再委託並取得書面同意。"),risk,when=all_of("inScope","subcontract"),observes="subcontract")
    if family == "rights":
        legal=("IP counsel","智財法務")
        add("provenance","tw-tsa10",("Acquisition and source provenance","取得方式與來源"),
            ("Quarantine disputed material and investigate provenance, access and copying.","隔離爭議資料並調查來源、存取與重製紀錄。"),legal,block=True)
        add("license","tw-tsa7",("Original license scope","原授權範圍"),
            ("Match the territory, time, content and method to the controlling grant.","核對地域、時間、內容及使用方式。"),legal,block=True)
        add("ownerConsent","tw-tsa7",("Owner consent to sublicense","所有人同意再授權"),
            ("Obtain the owner’s consent for this disclosure and recipient.","取得所有人對本次揭露及接收人之同意。"),legal)
    if family == "treasury":
        office=("OBU compliance officer","國際金融業務分行法遵主管")
        add("internal","bank-obu",("Schedule assent","限額表同意"),
            ("Obtain board assent or verify both head-office delegation and the delegate’s assent.","取得董事會同意或確認總行授權及受權人同意。"),office,
            any_of("board",all_of("mandate","delegate")),observes="candidate")
        add("regulator","bank-obu",("FSC approval of this version","金管會核准本版"),
            ("Keep the prior approved schedule until FSC approval covers this exact amendment.","本次修正獲金管會核准前，維持原核准版本。"),office,
            block=True,observes="previous candidate")
        add("filing","bank-obu",("Prior major policy report","重大政策事前申報"),
            ("Report the major change to the FSC and copy the central bank in advance.","重大變更須事前向金管會申報並副知中央銀行。"),office,
            when=all_of("inScope","amended","major"),observes="major")
    return rules


def truth(value):
    return "unknown" if value is None else "yes" if value else "no"


def inferred(p, opt):
    """Map typed measurements to propositions. No fallback defaults for unknown facts."""
    family, v = p["family"], opt["inputs"]
    supported = (p["jurisdiction"] == "TW" and p["entity"] in ACTORS[family]
                 and AS_OF <= p["cutoff"] <= p["date"] <= HORIZON)
    facts = {"always":"yes"}
    if family=="labor":
        supported &= v["ordinary"] is True
        flex, month, cycle = v["flex"], v["month"], v["cycle"]
        for k in ("flex","union"):
            facts[k] = truth(v[k])
        facts["day"] = truth(None if v["day"] is None else v["day"]<=720)
        facts["month"] = truth(None if month is None or flex is None else month <= (3240 if flex else 2760))
        facts["cycle"] = truth(None if cycle is None or month is None or cycle<month else cycle<=8280)
        peak = v["day"]
        # §32 consent and announcement require an extension or an elected regime.
        facts["extension"] = ("yes" if flex or month or (peak is not None and peak > 480)
                              else "no" if flex is False and peak == 480 and month == 0 else "unknown")
        impossible = (v["staff"] == 0 or (peak is not None and peak < 480)
                      or (peak is not None and month is not None and peak > month + 480)
                      or (cycle is not None and month is not None and cycle < month))
        facts["consistent"] = "unknown" if impossible else "yes"
        facts["large"] = truth(None if not v["staff"] else v["staff"]>=30)
        filed=v["filed"]
        facts["timely"] = truth(None if not filed or filed>p["cutoff"] and filed<p["date"] else filed<p["date"])
    elif family=="environment":
        supported &= v["ordinary"] is True
        for name, deadline in (("old",v["deadline"]),("new",v["revised"] or v["deadline"])):
            facts[name]=truth(v["completion"]<=deadline if v["completion"] and deadline else None)
        if not v["deadline"] or (v["completion"] and v["completion"] < p["date"]):
            facts["old"]=facts["new"]="unknown"
    elif family=="bank":
        supported &= v["domestic"] is True and bool(v["policyVersion"])
        supported &= not re.search(r"OBU|國際金融業務分行|境外金融業務分行",p["site"],re.I)
        supported &= not any(unit[3] in p["site"] for unit in BANKS.values())
        facts.update(material=truth(v["material"]),subcontract=truth(v["subcontract"]))
    elif family=="rights":
        supported &= all(v[k] is True for k in ("domestic","tradeSecret","soleOwner"))
    else:
        supported &= bool(v["previous"] and v["candidate"]) and p["entity"] in BANKS and re.findall(r"\d+",p["site"]) == [BANKS[p["entity"]][3]]
        supported &= not (v["major"] is True and v["previous"] == v["candidate"])
        facts.update(major=truth(v["major"]),amended=truth(v["previous"]!=v["candidate"]))
    facts["inScope"]="yes" if supported else "unknown"
    return facts
