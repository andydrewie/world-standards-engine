"""Evidence checks for one fictional buyer's advance. See docs/TREASURY-PARTY.md.

Inputs are declarations. No registry, bank, list or payment system is queried.
The five records returned here carry no recommendation or execution authority.
"""

import re
from datetime import date

from .atlas import input_names
from .atlas_advance import validate_history
from .records import canonical, digest


POLICY = "buyer-party/1"
START, END = "2026-12-14", "2026-12-31"
# Canonical advance snapshots in research/atlas. Changing a local example
# file must never produce fresh synthetic evidence for the edited terms.
_PRESETS = {
    "c3cd8ce199a844d0b1a8aed18f58984e9d65e52c55337cbbe803cae05955ade9",  # direct
    "3138a416114d70d78cad294f6f07f58ef5a0d5fec63111263c86f5f1be62778e",  # affiliate
    "a00175e6d0feb5a2028a378bd0dec47446f9e37449ced2f47f992692a0239c8c",  # increase
}
# Fixed reference data for order 42. Evidence cannot shrink the population.
_OWNERS = {
    "buyer-42": {"owner-01"},
    "vendor-17": {"owner-17", "owner-18"},
    "affiliate-39": {"owner-17"},
    "provider-03": {"owner-03"},
    "guarantor-08": {"owner-08"},
}
_ROUTES = {"trade-route-1": ("market-a", "market-b")}
_GUARANTORS = {"undertaking-g1": "guarantor-08"}
_EXCEPTION_USD_MINOR = 2_500_000
_SCOPE = ("supplierId", "beneficiaryId", "providerId", "marketsRef")
_TERMS = (*_SCOPE, "accountToken", "contractRef", "instructionRef")
_UNKNOWN = ("unknown", "conflict")

# Closed record shapes. A missing item is an empty stream or an explicit
# unknown field. An invalid or accidentally renamed field is a data error.
_FIELDS = {
    "ownership": dict(partyId="id", ownershipRef="id", ownerIds="owners",
                      status=("traced", "rejected", *_UNKNOWN)),
    "restrictions": dict(subjectId="id", marketId="id",
                         status=("clear", "restricted", *_UNKNOWN)),
    "contacts": dict(supplierId="id", contactId="id", status=("listed", "revoked", *_UNKNOWN)),
    "accounts": dict(terms="terms", holderId="optional", requesterId="optional",
                     verifierId="optional", contactId="optional",
                     channel=("callback", "request", *_UNKNOWN),
                     status=("confirmed", "denied", *_UNKNOWN)),
    "contracts": dict(terms="terms", collection=("direct", "agent", "forbidden", *_UNKNOWN),
                      discharge=("full", "none", *_UNKNOWN),
                      secondDemand=("barred", "retained", *_UNKNOWN), signerId="optional"),
    "mandates": dict(terms="terms", signerId="optional", limitMinor="limit",
                     status=("signed", "revoked", *_UNKNOWN)),
    "providers": dict(**dict.fromkeys(_SCOPE, "id"), marketId="id", currency="currency",
                      service="id", status=("permitted", "exception", "denied", *_UNKNOWN)),
    "exceptions": dict(terms="terms", providerRef="id", marketId="id", limitMinor="limit",
                       status=("granted", "denied", *_UNKNOWN)),
}
_STAMP = ("ref", "recordedOn", "validFrom", "validThrough", "withdrawnOn")


def _require(ok):
    if not ok:
        raise ValueError("Invalid buyer-party evidence")


def _date(value):
    try:
        _require(isinstance(value, str) and date.fromisoformat(value).isoformat() == value)
    except ValueError:
        raise ValueError("Expected a calendar date in YYYY-MM-DD") from None
    return value


def _id(value):
    input_names({"id": value}, ("id",))
    _require(isinstance(value, str) and len(value) <= 64 and re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", value)
             and value != "na")


def _minor(value):
    _require(type(value) is int and 0 <= value < 2**53)


def _value(kind, value):
    if kind == "terms":
        _require(isinstance(value, dict) and value.keys() ==
                 {*_TERMS, "snapshotOn", "advanceMinor", "currency"})
        for key in _TERMS:
            _id(value[key])
        _date(value["snapshotOn"])
        _minor(value["advanceMinor"])
        _require(value["advanceMinor"] > 0)
        _value("currency", value["currency"])
    elif kind == "currency":
        _require(isinstance(value, str) and re.fullmatch(r"[A-Z]{3}", value))
    elif kind == "owners":
        _require(isinstance(value, list) and len(value) <= 32)
        for owner in value:
            _id(owner)
        _require(len(value) == len(set(value)))
    elif kind == "limit":
        if value is not None:
            _minor(value)
    elif kind in ("id", "optional"):
        if kind == "id" or value is not None:
            _id(value)
    else:
        _require(value in kind)


def _validate(data):
    _require(isinstance(data, dict) and data.keys() == {"policy", *_FIELDS}
             and data["policy"] == POLICY)
    seen = set()
    for group, fields in _FIELDS.items():
        rows = data[group]
        _require(isinstance(rows, list) and len(rows) <= 128)
        for row in rows:
            _require(isinstance(row, dict) and row.keys() == {*_STAMP, *fields})
            _id(row["ref"])
            _require(row["ref"] not in seen)
            seen.add(row["ref"])
            _date(row["recordedOn"])
            _require(_date(row["validFrom"]) <= _date(row["validThrough"]))
            if row["withdrawnOn"] is not None:
                _require(_date(row["withdrawnOn"]) >= row["recordedOn"])
            for key, kind in fields.items():
                _value(kind, row[key])
            if "terms" in row:
                _require(row["terms"]["snapshotOn"] <= row["recordedOn"])


def _snapshot(snapshot, cutoff, action_date):
    _date(cutoff)
    _date(action_date)
    try:
        validate_history({"advances": [snapshot], "actionDate": action_date})
    except ValueError:
        raise ValueError("Invalid advance snapshot") from None
    _minor(snapshot["exposure"]["advanceMinor"])


def _terms(snapshot):
    return {**{key: snapshot[key] for key in _TERMS}, "snapshotOn": snapshot["recordedOn"],
            "currency": snapshot["exposure"]["currency"],
            "advanceMinor": snapshot["exposure"]["advanceMinor"]}


def _parties(snapshot):
    parties = {"buyer-42", snapshot["supplierId"], snapshot["beneficiaryId"], snapshot["providerId"]}
    guarantor = snapshot["exposure"]["guaranteeRef"]
    if guarantor in _GUARANTORS:
        parties.add(_GUARANTORS[guarantor])
    return parties


def example(snapshot, *, reviewed_on=None):
    """Create a separate training dossier only for one of the three fixed inputs."""
    deadline = "2026-12-18"
    _snapshot(snapshot, deadline, deadline)
    _require(digest(canonical(snapshot)) in _PRESETS)
    when = snapshot["recordedOn"] if reviewed_on is None else _date(reviewed_on)
    _require(snapshot["recordedOn"] <= when <= deadline)
    data = {"policy": POLICY, **{group: [] for group in _FIELDS}}

    def add(group, ref, recorded=when, **facts):
        data[group].append(dict(ref=ref + "-" + recorded, recordedOn=recorded,
                                validFrom=recorded, validThrough=END,
                                withdrawnOn=None, **facts))

    parties = _parties(snapshot)
    subjects = parties.copy()
    payee = snapshot["beneficiaryId"]
    for party in [payee, *sorted(parties - {payee})]:
        subjects.update(_OWNERS[party])
        add("ownership", "file-" + party, partyId=party, ownershipRef="owners-v1",
            ownerIds=sorted(_OWNERS[party]), status="traced")
    for subject in [payee, *sorted(subjects - {payee})]:
        for market in _ROUTES["trade-route-1"]:
            add("restrictions", f"review-{subject}-{market}", subjectId=subject,
                marketId=market, status="clear")
    terms = _terms(snapshot)
    add("contacts", "directory", "2026-12-01", supplierId="vendor-17",
        contactId="contact-07", status="listed")
    add("accounts", "callback", terms=terms.copy(), contactId="contact-07",
        holderId=terms["beneficiaryId"], requesterId="maker-02", verifierId="checker-04",
        channel="callback", status="confirmed")
    third_party = terms["beneficiaryId"] != terms["supplierId"]
    add("contracts", "agreement", terms=terms.copy(), collection="agent" if third_party else "direct",
        discharge="full", secondDemand="barred", signerId="delegate-17")
    if third_party:
        add("mandates", "collection", terms=terms.copy(), signerId="delegate-17",
            status="signed", limitMinor=5_000_000)
    for market in _ROUTES["trade-route-1"]:
        add("providers", "service-" + market, **{key: terms[key] for key in _SCOPE},
            marketId=market, currency="USD", service="supplier-advance", status="permitted")
    return data


_OPEN = ("A required fact is unknown.", "必要事實尚待確認。")
_CONFLICT = ("Records disagree. Reconcile the sources.", "紀錄有衝突，須核對來源。")
_EXPIRED = ("Evidence does not cover the review and payment dates.", "佐證效期未涵蓋審查日與付款日。")
_WITHDRAWN = ("The matching record was withdrawn.", "符合的紀錄已撤回。")
_MISSING = ("No matching record was available at the cutoff.", "截至審查日，沒有符合的紀錄。")
_NEED = {
    "ownership": ("Ownership file", "所有權資料"),
    "restrictions": ("Market review", "市場查核"),
    "contacts": ("Prior contact", "既有聯絡人"),
    "accounts": ("Account check", "帳戶查核"),
    "contracts": ("Contract", "合約"),
    "mandates": ("Collection mandate", "代收授權"),
    "providers": ("Service record", "支付服務紀錄"),
    "exceptions": ("Exception", "例外文件"),
}


class _Check:
    """Evaluate all live records in each required scope. A denial survives a conflict."""

    def __init__(self, data, cutoff, action_date):
        self.data, self.cutoff, self.action = data, cutoff, action_date
        self.refs = set()
        self.gaps = []
        self.blocks = []
        self.missing = set()

    def gap(self, reason=_OPEN):
        if reason not in self.gaps:
            self.gaps.append(reason)

    def block(self, en, zh):
        if (en, zh) not in self.blocks:
            self.blocks.append((en, zh))

    def select(self, group, **scope):
        visible = [r for r in self.data[group] if r["recordedOn"] <= self.cutoff]
        exact = [r for r in visible if all(r[k] == v for k, v in scope.items())]
        live = [r for r in exact if r["withdrawnOn"] is None or r["withdrawnOn"] > self.cutoff]
        active = [r for r in live if r["validFrom"] <= self.action <= r["validThrough"]]
        self.refs.update(r["ref"] for r in (active or exact))

        def gap(reason):
            if group == "ownership" and scope["partyId"] in _OWNERS:
                self.missing.add(scope["partyId"])
            if group == "restrictions":
                # Use roster labels only. Other native identity strings need
                # review and must not become free text in the explanation.
                subject = scope["subjectId"]
                if subject in _OWNERS or any(subject in ids for ids in _OWNERS.values()):
                    self.missing.add(subject + " / " + scope["marketId"])
            if group == "providers":
                self.missing.add(scope["marketId"])
            self.gap(tuple(f"{label} · {message}" for label, message in zip(_NEED[group], reason)))

        if not exact:
            if group in ("accounts", "contracts", "mandates", "providers", "exceptions") and visible:
                self.refs.update(r["ref"] for r in visible)
                gap(("Available records cover different terms or a different route.",
                     "現有紀錄適用的付款條件或路徑不同。"))
            else:
                gap(_MISSING)
        elif not live:
            gap(_WITHDRAWN)
        elif not any(r["validFrom"] <= self.cutoff <= r["validThrough"] for r in active):
            # Still inspect known adverse records effective on the action date.
            gap(_EXPIRED)
        for key, kind in _FIELDS[group].items():
            if isinstance(kind, tuple):
                values = {r[key] for r in active}
                if "conflict" in values or len(values - {"unknown"}) > 1:
                    gap(_CONFLICT)
                if "unknown" in values:
                    gap(_OPEN)
        return sorted(active, key=lambda r: r["ref"])

    def result(self, slug, clause, title, owner, next_step, supported):
        state = "block" if self.blocks else "open" if self.gaps else "supported"
        issues = self.blocks + self.gaps
        if self.missing:
            first = min(self.missing)
            issues.append((f"Review {first} first ({len(self.missing)} affected).",
                           f"請先核對 {first}（共 {len(self.missing)} 項待查）。"))
        reason = [" ".join(issue[i] for issue in issues) for i in (0, 1)] if issues else list(supported)
        return dict(id="party-" + slug, state=state, clause=POLICY + " " + clause,
                    title=list(title), owner=list(owner), refs=sorted(self.refs), reason=reason,
                    nextStep=list(next_step) if issues else
                    ["Keep this evidence with the dated review.", "將佐證連同本次審查日期留存。"])


def _population(snapshot, ownership, restrictions):
    parties = _parties(snapshot)
    subjects = parties.copy()
    guarantee = snapshot["exposure"]["guaranteeRef"]
    incomplete = (guarantee is not None and guarantee not in _GUARANTORS
                  or snapshot["ownershipRef"] != "owners-v1" or not parties <= _OWNERS.keys())
    if (snapshot["supplierId"] != "vendor-17" or snapshot["providerId"] != "provider-03" or
            snapshot["beneficiaryId"] not in {"vendor-17", "affiliate-39"}):
        # Roster membership in one role cannot establish a different role.
        # Still check every named party below, including adverse evidence.
        for check in (ownership, restrictions):
            check.gap(("The roster does not cover this supplier, payee or provider role.",
                       "名冊未涵蓋本次供應商、收款人或支付服務商的角色。"))
    for party in sorted(parties):
        expected = _OWNERS.get(party, set())
        subjects.update(expected)
        for row in ownership.select("ownership", partyId=party, ownershipRef=snapshot["ownershipRef"]):
            subjects.update(row["ownerIds"])
            if set(row["ownerIds"]) != expected:
                ownership.gap(("Reported owners differ from the roster.", "申報的控制者與名冊不符。"))
                incomplete = True
            if row["status"] == "rejected":
                ownership.block("The buyer rejected an ownership file.", "買方已駁回一份所有權資料。")
    if incomplete:
        for check in (ownership, restrictions):
            check.gap(("The full party and owner list is unresolved.", "交易各方與控制者名單尚未釐清。"))
    markets = _ROUTES.get(snapshot["marketsRef"], ())
    if not markets:
        restrictions.gap(("This route has no market roster.", "此路徑缺少市場清單。"))
    for subject in sorted(subjects):
        for market in markets:
            for row in restrictions.select("restrictions", subjectId=subject, marketId=market):
                if row["status"] == "restricted":
                    restrictions.block(f"The buyer restricts {subject} in {market}.",
                                       f"買方限制在 {market} 與 {subject} 交易。")
    return [
        ownership.result("ownership", "P1", ("Ownership files", "所有權資料"),
                         ("Supplier diligence lead", "供應商審查主管"),
                         ("Reconcile every party and controller with the ownership roster.",
                          "逐一比對交易各方、控制者及所有權名冊。"),
                         ("Each party’s file matches the declared controllers.", "各方資料均符合申報的控制者名單。")),
        restrictions.result("restrictions", "P2", ("Restrictions by market", "各市場限制"),
                            ("Compliance lead", "法遵主管"),
                            ("Review every party and controller in both markets. Resolve any restriction.",
                             "查核兩個市場中的各方與控制者，釐清所有限制。"),
                            (f"Reviews cover {len(subjects)} parties and controllers in both markets.",
                             f"兩個市場的查核均涵蓋共 {len(subjects)} 個當事人及控制者。")),
    ]


def _account(terms, check):
    records = check.select("accounts", terms=terms)
    if len({r["requesterId"] for r in records if r["requesterId"]}) > 1:
        check.gap(("The records name different requesters for one instruction.", "同一付款指示記載不同申請人。"))
    for row in records:
        if row["status"] == "denied":
            check.block("The supplier denied this instruction.", "供應商已否認本次指示。")
        if row["channel"] == "request":
            check.block("Verification relied on the change request itself.", "查核只依據變更申請本身。")
        if any(row[key] is None for key in ("holderId", "requesterId", "verifierId", "contactId")):
            check.gap()
        if row["holderId"] and row["holderId"] != terms["beneficiaryId"]:
            check.block("The reported account holder differs from the payee.", "紀錄中的戶名與收款人不符。")
        if row["verifierId"] and row["verifierId"] == row["requesterId"]:
            check.block("The requester verified their own instruction.", "申請人自行覆核了付款指示。")
        if row["contactId"] and row["contactId"] in (row["requesterId"], row["verifierId"]):
            check.block("The seller contact also acted for the buyer.", "賣方聯絡人也擔任買方的申請或覆核人。")
        contacts = check.select("contacts", supplierId=terms["supplierId"], contactId=row["contactId"])
        if any(c["status"] == "revoked" for c in contacts):
            check.block("The contact’s authority was revoked.", "聯絡人資格已遭撤銷。")
        # A later reaffirmation cannot establish a prior listing or undo a valid one.
        if contacts and not any(c["status"] == "listed"
                                and max(c["recordedOn"], c["validFrom"]) < terms["snapshotOn"]
                                and c["validThrough"] >= row["recordedOn"] for c in contacts):
            check.gap(("The file does not establish a trusted contact before this instruction.",
                       "資料無法證實該聯絡管道在本次指示前已建立。"))
    return check.result("account", "P3", ("Independent account check", "獨立帳戶查核"),
                        ("Treasury controller", "資金管理主管"),
                        ("Have a different reviewer verify the payee, account and instruction through a prior contact.",
                         "請另一位覆核人透過既有聯絡管道確認收款人、帳戶及指示。"),
                        ("The callback matches this instruction, a prior contact and a separate verifier.",
                         "回電紀錄符合本次指示，使用既有聯絡管道，覆核人與申請人不同。"))


def _contract(terms, check):
    third_party = terms["beneficiaryId"] != terms["supplierId"]
    contracts = check.select("contracts", terms=terms)
    for row in contracts:
        if row["collection"] == "forbidden" or third_party and row["collection"] == "direct":
            check.block("The recorded contract terms exclude this payee.", "合約紀錄排除此收款人。")
        elif not third_party and row["collection"] == "agent":
            check.gap(("The file describes collection by an agent.", "資料記載由代理人代收。"))
        if row["discharge"] == "none" or row["secondDemand"] == "retained":
            check.block("The terms leave the debt or a second demand outstanding.", "依紀錄，債務或重複求償風險仍存在。")
    if third_party:
        for mandate in check.select("mandates", terms=terms):
            if mandate["status"] == "revoked":
                check.block("The seller revoked collection authority.", "賣方已撤銷代收授權。")
            if mandate["limitMinor"] is None:
                check.gap()
            elif terms["advanceMinor"] > mandate["limitMinor"]:
                check.block("The advance exceeds the collection mandate.", "預付款超過代收授權額度。")
            for row in contracts:
                if not row["signerId"] or not mandate["signerId"]:
                    check.gap()
                elif row["signerId"] != mandate["signerId"]:
                    check.block("The mandate signer differs from the contract delegate.", "代收授權簽署人與合約指定代表不符。")
    supported = (("The seller’s mandate and contract cover collection and discharge without a second demand.",
                  "賣方代收授權及合約均涵蓋本次代收與清償，並排除重複求償。") if third_party else
                 ("The recorded terms cover direct payment and bar a second demand.",
                  "合約紀錄涵蓋直接付款與清償，並排除重複求償。"))
    return check.result("contract", "P4", ("Collection and debt discharge", "代收與債務清償"),
                        ("Contracts counsel", "合約法務主管"),
                        ("Check the current contract, any collection mandate and protection against a second demand.",
                         "核對現行合約、所需代收授權及避免重複求償的條款。"), supported)


def _provider(terms, check):
    markets = _ROUTES.get(terms["marketsRef"], ())
    if not markets:
        check.gap(("This route has no market roster.", "此路徑缺少市場清單。"))
    scope = {key: terms[key] for key in _SCOPE}
    for market in markets:
        for row in check.select("providers", **scope, marketId=market, currency=terms["currency"],
                                service="supplier-advance"):
            if row["status"] == "denied":
                check.block("The provider review excludes this service on the route.", "支付服務商審查排除此路徑上的服務。")
            elif row["status"] == "exception":
                if terms["currency"] != "USD" or terms["advanceMinor"] > _EXCEPTION_USD_MINOR:
                    check.block("The buyer limits exceptions to advances of USD 25,000 or less.",
                                "買方只接受不超過 25,000 美元的預付款例外。")
                for waiver in check.select("exceptions", providerRef=row["ref"], marketId=market, terms=terms):
                    if waiver["status"] == "denied":
                        check.block("The buyer declined the route exception.", "買方已拒絕此路徑例外。")
                    if waiver["limitMinor"] is None:
                        check.gap()
                    elif terms["advanceMinor"] > waiver["limitMinor"]:
                        check.block("The advance exceeds the documented exception.", "預付款超過例外核准額度。")
    return check.result("provider", "P5", ("Provider and route", "支付服務商與路徑"),
                        ("Payments lead", "付款作業主管"),
                        ("Verify the provider’s service in each market and any dated exception limits.",
                         "逐一核對各市場的支付服務及有期限的例外額度。"),
                        ("Both markets have matching service records within the buyer’s conditions.",
                         "兩個市場的服務紀錄都符合買方條件。"))


def conflicting_roles(snapshot, data, cutoff, action_date, delegation):
    """References that question independence in the buyer's shared staff directory."""
    live = _Check(data, cutoff, action_date).select("accounts", terms=_terms(snapshot))
    assigned = {delegation["maker"], delegation["checker"]} - {None}
    return [item["ref"] for item in live if item["contactId"] in assigned or
            (item["requesterId"] and item["requesterId"] == delegation["checker"])]


def findings(snapshot, data, cutoff, action_date):
    """Check one visible snapshot, leaving the native assessment and all inputs intact."""
    _snapshot(snapshot, cutoff, action_date)
    _validate(data)
    terms = _terms(snapshot)

    def check():
        return _Check(data, cutoff, action_date)

    result = [*_population(snapshot, check(), check()), _account(terms, check()),
              _contract(terms, check()), _provider(terms, check())]
    if cutoff < START or not START <= action_date <= END or snapshot["recordedOn"] > cutoff:
        for row in result:
            row.update(state="open", refs=[],
                       reason=["The policy or proposal is outside the review dates.",
                               "政策或提案不在本次審查日期範圍內。"],
                       nextStep=["Check the dates and use a policy that covers this proposal.",
                                 "請核對日期，採用涵蓋本提案的政策。"])
    return result


def controls(data):
    """Describe edits to actual evidence. Missing rows never acquire defaults."""
    _validate(data)
    edits = [
        ("ownership", "status", ["Ownership file", "所有權資料"],
         [["traced", "Traced", "已追溯"], ["rejected", "Rejected", "已駁回"]]),
        ("restrictions", "status", ["Market review", "市場查核"],
         [["clear", "No restriction reported", "未報告限制"], ["restricted", "Restricted", "有限制"]]),
        ("accounts", "channel", ["Verification channel", "查核管道"],
         [["callback", "Callback", "回電"], ["request", "Change request only", "僅依據變更申請"]]),
        ("accounts", "status", ["Supplier response", "供應商回覆"],
         [["confirmed", "Confirmed", "已確認"], ["denied", "Denied", "已否認"]]),
        ("contracts", "discharge", ["Debt after payment", "付款後的債務"],
         [["full", "Discharged", "全數清償"], ["none", "Still due", "仍未清償"]]),
        ("providers", "status", ["Provider service", "支付服務"],
         [["permitted", "Covered", "已涵蓋"], ["exception", "Exception needed", "需例外核准"],
          ["denied", "Refused", "已拒絕"]]),
    ]
    result = []
    for group, key, label, options in edits:
        if data[group]:
            ref = data[group][0]["ref"]
            result.append(dict(path=[group, 0, key], label=[f"{s} · {ref}" for s in label],
                               options=options + [["unknown", "Unknown", "未知"], ["conflict", "Disputed", "有爭議"]]))
    return result
