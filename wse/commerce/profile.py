"""The fictional merchant's evidence schedule. Link IDs do not come from the caller."""
from __future__ import annotations

from .wire import ACTIONS, FUNDED, POLICY, get, sha

TRADE = ("export",)
PAY = ("advance", "reserve", "factor", "inventory", "po")
ASSET = ("inventory", "factor", "po")
PHYSICAL = ("export", "inventory", "po")
CREDIT = ("credit", "guarantee")
BALANCE = FUNDED + TRADE
LIMITS = {"reserveMinor": 3_000_000, "grossCapMinor": 10_000_000, "gapDays": 2,
          "shareBps": 6_000, "delegationMinor": 5_000_000}
USERS = "roles.endUser roles.operator roles.consignee roles.buyer"
LOT = "product lot quantity site"
PATH = "route.origin route.destination route.leg"
CC = "roles.buyer roles.seller contract"
PAYMENT = CC + " roles.payer roles.beneficiary invoice account currency amountMinor"
DOSSIER = " ".join("roles." + key for key in
                   ("buyer", "seller", "payer", "beneficiary", "consignee", "owner",
                    "operator", "endUser", "controller", "financier"))


def _item(key, actions, owner, en, zh, a, relation, b, fields, method, ref, limit):
    return {"id": key, "actions": list(actions), "owner": owner, "question": en, "zh": zh,
            "left": a, "relation": relation, "right": b,
            "fields": list(dict.fromkeys([a, b] + fields.split())),
            "method": method, "reference": ref, "limitation": limit}


# "$" denotes an absolute path in the request. Other paths are relative to the proposal.
_schedule = (
    _item("identity", ACTIONS, "Compliance",
          "Are the named legal entities and their roles verified?", "各方的法人身分和交易角色是否經過核實？",
          "roles.buyer", "contracts-with", "roles.seller", DOSSIER, "registry",
          "party", "Names do not establish control or collection rights."),
    _item("ownership", ACTIONS, "Compliance",
          "Who ultimately owns or controls the counterparty?", "誰最終持有或控制交易對手？",
          "roles.controller", "controls", "roles.endUser",
          DOSSIER + " $regulatory.ownership", "ownership-review",
          "party", "Do not attribute authority to another member of the group."),
    _item("contract", ACTIONS, "Legal",
          "Which obligations survive non-delivery?", "未交貨時，哪些義務仍然存在？",
          "roles.seller", "owes-performance-under", "contract",
          CC + " order product quantity $terms.performance $terms.limitMinor", "executed-contract",
          "commercial", "A payment undertaking may survive a separate dispute."),
    _item("mandate", ACTIONS, "Board secretary",
          "Does the mandate cover this purpose and commitment?", "授權範圍是否涵蓋本次目的與承諾？",
          "roles.buyer", "proposes", "order", "intent contract currency roles.seller roles.payer roles.beneficiary $terms.limitMinor",
          "signed-mandate", "governance", "A review mandate cannot authorize payment."),
    _item("screening", ACTIONS, "Compliance",
          "Were parties, ownership and applicable restrictions checked?", "是否已核對各方、持股與適用限制？",
          "roles.payer", "screens-beneficiary", "roles.beneficiary",
          DOSSIER + " " + PATH + " $terms.restriction $regulatory.partiesScreened $regulatory.flagsResolved"
          " $regulatory.listedRestriction $regulatory.knownViolation $regulatory.kycVerified"
          " $regulatory.ofacNexus $regulatory.ofacScreened $regulatory.ofacDirect"
          " $regulatory.ofacControl $regulatory.ofacAuthorization $regulatory.ownership",
          "list-review", "party", "This is a supplied review, with no live list search."),
    _item("authority", ACTIONS, "Controller",
          "Are separate reviewers designated within their limits?", "是否已指派權限足夠且互相獨立的覆核人？",
          "roles.payer", "submits-to", "facility",
          "$terms.maker $terms.checker $terms.limitMinor currency", "roster",
          "governance", "An assigned checker has not yet approved this request."),
    _item("classification", TRADE, "Export counsel",
          "What classification and jurisdiction cover this hardware?", "該硬體適用何種分類及管轄規則？",
          "product", "specified-by", "order",
          "lot $regulatory.eccn $regulatory.subjectEAR", "technical-review",
          "trade", "Classification is a specialist input. WSE does not classify the chip."),
    _item("consignee", TRADE, "Export operations",
          "Who receives the lot on this leg?", "這批貨物在這一段由誰收貨？",
          "roles.consignee", "takes-delivery-of", "shipment",
          PATH + " roles.owner lot $regulatory.consigneeHQ $regulatory.consigneeParentHQ"
          " $regulatory.consigneeVerified", "consignee-review", "trade",
          "The consignee may differ from the buyer and the user."),
    _item("end-user", TRADE, "Export counsel",
          "Who operates the hardware and who ultimately uses it?", "誰操作這批硬體？最終使用者是誰？",
          "roles.operator", "provides-access-to", "roles.endUser",
          USERS + " roles.controller site route.destination $regulatory.userHQ $regulatory.parentHQ"
          " $regulatory.endUserVerified", "user-review", "trade",
          "The customer of record does not establish the ultimate user."),
    _item("end-use", TRADE, "Export counsel",
          "What use and access have actually been checked?", "已核實的用途與存取對象為何？",
          "roles.endUser", "uses", "product", USERS + " " + LOT + " use route.destination"
          " $regulatory.endUseVerified $regulatory.dataCenter $regulatory.aggregateTPP"
          " $regulatory.groupAccess $regulatory.noticeGiven", "use-review", "trade",
          "A declaration is one assertion. Cloud access needs separate examination."),
    _item("license", TRADE, "Export counsel",
          "Is the reported license position for this item, leg, user, use and quantity corroborated?",
          "這批貨物、運送階段、使用者、用途及數量所申報的許可狀況有佐證嗎？",
          "instrument", "covers-transfer-of", "shipment",
          LOT + " " + USERS + " " + PATH + " roles.seller roles.owner roles.controller use"
          " $actionDate $regulatory.eccn $regulatory.licenseMatches $regulatory.licenseDenied"
          " $regulatory.subjectEAR $regulatory.userHQ $regulatory.parentHQ"
          " $regulatory.consigneeHQ $regulatory.consigneeParentHQ $regulatory.dataCenter"
          " $regulatory.groupAccess $regulatory.aggregateTPP $regulatory.listedRestriction"
          " $regulatory.ownership"
          " $regulatory.licenseFrom $regulatory.licenseThrough $regulatory.licenseConditions"
          " $regulatory.exceptionClaimed $regulatory.savingsClaimed $regulatory.reportPlan"
          " $regulatory.recommenderClaimed", "authority-review", "trade",
          "Other controls, license conditions and changes in law need separate review."),
    _item("custody", PHYSICAL, "Logistics",
          "Can the identified lot be traced to its present custodian?", "能否追溯指定批次至目前保管人？",
          "shipment", "contains", "lot", LOT + " roles.owner roles.seller $custody",
          "physical-reconciliation", "trace", "A movement plan cannot prove future receipt."),
    _item("site", PHYSICAL + ("reserve", "acquire"), "Quality",
          "Is this site qualified for the specified product?", "此廠是否已取得該產品的生產資格？",
          "site", "qualified-for", "product", "roles.seller", "site-audit",
          "trace", "Group qualification does not extend to every facility."),
    _item("invoice", PAY, "Accounts payable",
          "Does this invoice match the order and unpaid balance?", "發票是否與訂單及未付餘額相符？",
          "invoice", "arises-from", "order", CC + " currency $terms.faceMinor $terms.paidMinor",
          "three-way-match", "commercial", "An invoice alone does not establish delivery."),
    _item("collection", PAY, "Legal",
          "Who can collect and discharge this obligation?", "付款給誰才能清償這筆債務？",
          "roles.beneficiary", "collects-under", "contract",
          PAYMENT + " $terms.collectionBasis", "collection-opinion",
          "assignment", "A collection mandate differs from assignment and from priority."),
    _item("account", PAY, "Treasury",
          "Did a known contact confirm the account independently?", "是否透過原有聯絡管道獨立確認收款帳戶？",
          "roles.beneficiary", "receives-at", "account", PAYMENT,
          "trusted-callback", "commercial", "Do not call a number supplied in the change request."),
    _item("liquidity", FUNDED, "Treasury",
          "Which unrestricted cash and dated commitments are verified?", "哪些可動用現金與到期支出已核實？",
          "roles.payer", "funds", "facility",
          "currency $finance.cashMinor $finance.committedMinor $finance.stressMinor $finance.ladder",
          "cash-reconciliation", "capital", "Forecast receipts remain conditional."),
    _item("recovery", FUNDED, "Operations",
          "Is the replacement source qualified and tested?", "替代來源是否合格並通過復原演練？",
          "roles.seller", "supplies", "site", "product $finance.restoreDays $finance.stockDays"
          " $finance.shareBps $finance.alternate", "recovery-test",
          "capital", "A new source may require separate qualification and consent."),
    _item("exposure", FUNDED, "Credit",
          "Is gross exposure complete before any recoveries?", "扣除任何回收款前，總曝險是否完整？",
          "roles.financier", "underwrites", "facility",
          "roles.beneficiary roles.seller currency $finance.outstandingMinor", "exposure-register",
          "capital", "A stated guarantee has no automatic value."),
    _item("solvency", BALANCE, "Credit",
          "Has the counterparty's current ability to perform been assessed?", "是否已評估交易對手目前的履約能力？",
          "roles.seller", "owes-under", "contract",
          "roles.buyer $finance.distress", "credit-review",
          "insolvency", "A warning calls for review. It does not establish insolvency."),
    _item("reservation", ("reserve",), "Procurement",
          "Which entity must deliver capacity or refund the deposit?", "哪個法人必須提供產能或返還訂金？",
          "roles.seller", "reserves-capacity-at", "site", "product quantity contract $terms.asset"
          " $terms.refund $terms.security", "reservation-review", "reservation",
          "Rights against the borrowing entity and the wafer supplier can differ."),
    _item("priority", ASSET + ("reserve",), "Secured lending",
          "Whose claim attaches, with what priority and value?", "哪些權利有效，順位與價值如何？",
          "roles.financier", "claims", "facility", "invoice lot roles.seller roles.buyer $terms.claims $terms.security"
          " $terms.collateralMinor $terms.haircutBps $terms.seniorMinor $terms.asset $terms.law",
          "priority-opinion", "assignment", "A registry hit is a lead. Search scope and local law matter."),
    _item("assignment", ("factor",), "Receivables counsel",
          "Were title, notice, defenses and set-off examined?", "是否已核對債權歸屬、通知、抗辯與抵銷？",
          "roles.seller", "assigns", "invoice",
          "roles.financier roles.payer roles.buyer contract $terms.notice $terms.dispute $terms.asset $terms.law",
          "debtor-confirmation", "assignment", "Priority and the debtor's discharge are separate questions."),
    _item("warehouse", ("inventory",), "Collateral control",
          "Does the warehouse control the specific pledged units?", "倉庫是否實際控制這批設質貨物？",
          "facility", "holds", "lot", LOT + " roles.owner $terms.asset $custody",
          "warehouse-confirmation", "trace", "A receipt number cannot rule out double pledging."),
    _item("purchase", ("po",), "Trade finance",
          "Is the order confirmed and can the supplier perform?", "訂單是否確認，供應商是否能履約？",
          "roles.buyer", "confirms", "order",
          "roles.seller product quantity $terms.cancellable $terms.performance $terms.asset",
          "order-confirmation", "commercial", "Order value is not the same as a receivable."),
    _item("undertaking", CREDIT, "Issuing bank",
          "Which independent instrument governs this presentation?", "提示應適用哪一份獨立付款承諾？",
          "roles.financier", "issues", "instrument",
          "roles.beneficiary currency $terms.instrumentType $terms.expiry $terms.law $terms.bankRole"
          " $terms.faceMinor $terms.paidMinor $terms.independent", "instrument-review", "instrument",
          "The bank's undertaking, applicant reimbursement and sale are distinct."),
    _item("presentation", CREDIT, "Document examiner",
          "Did the bank receive a timely complying presentation?", "銀行是否在期限內收到相符提示？",
          "roles.beneficiary", "presents-under", "instrument",
          "amountMinor currency roles.financier $terms.bankRole $terms.instrumentType $terms.presentedOn $terms.documents $terms.fraudConcern $terms.injunction"
          " $terms.bankDeadline", "document-check", "instrument",
          "The bank or counsel must preserve the live response deadline."),
    _item("control", ("acquire",), "Investment committee",
          "Does the proposed acquisition include the necessary rights?", "收購標的是否包含交易所需的權利？",
          "roles.buyer", "acquires-control-of", "roles.seller",
          "site contract $terms.changeConsent $terms.clearances $terms.title $terms.integrateMinor",
          "diligence", "governance", "Commercial synergies cannot supply a required consent."),
)


def required(action):
    selected = {i["id"]: i for i in _schedule if action in i["actions"]}
    if action == "factor":
        # The debtor may differ from the seller of the receivable.
        entry = selected["exposure"]
        selected["exposure"] = {**entry, "fields": [*entry["fields"], "roles.buyer", "invoice", "contract"]}
    return selected


def invoice_claims(packet):
    """The invoice is at risk even when a different asset secures this advance."""
    return sorted((c for c in packet["terms"]["claims"] if c["asset"] == packet["proposal"]["invoice"]
                   and c["recordedOn"] <= packet["asOf"] and c["effective"] <= packet["actionDate"]),
                  key=lambda c: c["id"])


def subjects(packet, spec):
    """An ordinary uncontested sale and empty invoice search have the original v2 shape."""
    key = spec["id"]
    if key == "contract" and packet["action"] not in CREDIT and packet["terms"]["dispute"] is not False:
        return [*spec["fields"], "$terms.dispute"]
    if key == "collection" and invoice_claims(packet):
        return [*spec["fields"], "$invoiceClaims"]
    if packet["action"] == "export":
        # These are institutional review scopes. A change requests a new
        # interpretation; it does not itself invalidate a legal instrument.
        f = packet.get("regulatory") or {}
        additional = ""
        if key == "screening" and (f.get("ofacAuthorization") or f.get("dataCenter")
                                      or f.get("groupAccess") or f.get("aggregateTPP")):
            additional = (LOT + " use shipment contract invoice account currency amountMinor instrument"
                          " $actionDate $regulatory.dataCenter $regulatory.groupAccess $regulatory.aggregateTPP"
                          " $regulatory.eccn $regulatory.subjectEAR $regulatory.userHQ $regulatory.parentHQ"
                          " $regulatory.consigneeHQ $regulatory.consigneeParentHQ")
        if key == "end-use" and f.get("licenseMatches") is not True:
            additional = "shipment route.origin route.leg roles.seller $actionDate"
        if key == "license" and f.get("listedRestriction"):
            additional = "roles.payer roles.beneficiary roles.financier contract amountMinor currency"
        if additional:
            return list(dict.fromkeys([*spec["fields"], *additional.split()]))
    return spec["fields"]


def _read(request, path):
    if path == "$invoiceClaims":
        return invoice_claims(request)
    value = get(request, path[1:]) if path.startswith("$") else get(request["proposal"], path)
    # A packet can contain observations that were not available to the reviewer.
    # A later record cannot change an earlier scope digest.
    if path in {"$finance.ladder", "$terms.claims"}:
        return sorted((row for row in value if row["recordedOn"] <= request["asOf"]),
                      key=lambda row: row["id"])
    if path == "$custody" and value:
        return {**value, "events": sorted(
            (row for row in value["events"] if row["recordedOn"] <= request["asOf"]
             and row["observedOn"] <= request["actionDate"] and row["access"] == "review"),
            key=lambda row: (row["observedOn"], row["id"]))}
    return value


def bind(request, spec):
    """Exact terms that both observations must address. No propagation by group name."""
    terms = {}
    parties = {}
    entities = {e["id"]: e for e in request["entities"]}
    for path in subjects(request, spec):
        item = _read(request, path)
        terms[path] = sha(item) if isinstance(item, (dict, list)) else item
        if path.startswith("roles."):
            parties[path.split(".")[1]] = sha(entities[item]) if item in entities else None
        related = set()
        if path == "$regulatory.ownership" and isinstance(item, dict):
            # A stable local alias may now identify a different company.
            # Bind intermediate legal persons as well as the direct roles.
            aliases = {item.get("target"), *item.get("blocked", [])}
            for edge in item.get("stakes", []):
                aliases.update((edge["entity"], edge["owner"]))
            direct = {_read(request, name) for name in spec["fields"] if name.startswith("roles.")}
            related.update(aliases - direct - {None})
        if path == "$finance.alternate" and item:
            related.add(item)
        if path == "$custody" and item:
            if item["current"]:
                related.add(item["current"])
            related.update(e[side] for e in item["events"] for side in ("source", "recipient"))
        if path in {"$terms.claims","$invoiceClaims"}:
            related.update(row["creditor"] for row in item if row["state"] != "released")
        for other in sorted(related):
            parties["related." + other] = sha(entities[other]) if other in entities else None
    return {"policy": POLICY, "case": request["proposal"]["id"], "action": request["action"],
            "order": request["proposal"]["order"], "terms": terms, "entities": parties}


def relationship(request, spec):
    relation = spec["relation"]
    if spec["id"] == "undertaking" and request["terms"]["bankRole"] != "issuer":
        relation = {"adviser": "advises-on", "confirmer": "confirms"}.get(
            request["terms"]["bankRole"], "role-under-review")
    return {"id": spec["id"], "from": _read(request, spec["left"]),
            "relation": relation, "to": _read(request, spec["right"]),
            "scope": bind(request, spec)}
