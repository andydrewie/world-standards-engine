"""Turn dated findings into one follow-up per evidence need for this fictional order.

This is a presentation and assignment map. It never resolves a finding, adds a
requirement or changes the operational handoff. The native records remain intact.
"""

# Related check IDs can share one conversation but still need separate findings.
NEEDS = (
    ("gross", ("gross-limit",), ("Treasury reviewer", "資金調度審查者"),
     ("Reconcile the balance and gross limit. Revise an excess before resubmission.",
      "核對未結清餘額與總額上限，超限時請先調整再重新送審。")),
    ("payee", ("wse-advance.account", "party-account"), ("Treasury controller", "資金管理主管"),
     ("Confirm the payee, account and exact instruction with a known supplier contact outside the request.",
      "請透過申請以外的既有供應商聯絡管道，核對收款人、帳戶與本次指示。")),
    ("settlement", ("wse-advance.discharge", "party-contract"), ("Contracts counsel", "合約法務主管"),
     ("Confirm who may collect this amount, whether payment settles the debt and whether another demand is barred.",
      "確認誰有權代收此金額、付款能否清償，以及是否已排除重複求償。")),
    ("governance", ("wse-advance.authority", "capital-delegation", "capital-independence"),
     ("Financial controller", "財務主管"),
     ("Check the delegation for this amount. Document the requester, preparer and independent checker.",
      "確認此金額的授權，並記錄申請人、製單人及獨立覆核人。")),
    ("identity", ("wse-advance.identity", "wse-advance.ownership", "party-ownership"),
     ("Supplier diligence lead", "供應商審查主管"),
     ("Reconcile the contract, party roles, signing authority and controller records for this route.",
      "核對本路徑的合約、交易角色、簽署授權及控制者紀錄。")),
    ("restrictions", ("wse-advance.restrictions", "party-restrictions"), ("Compliance lead", "法遵主管"),
     ("Resolve every party and controller in both markets. Preserve the record of any restriction.",
      "釐清兩個市場中的各方與控制者，保留每筆限制紀錄。")),
    ("provider", ("wse-advance.provider", "party-provider"), ("Payments lead", "付款作業主管"),
     ("Check the named provider and service in each market. Record any exception and its limit.",
      "逐一查核各市場的支付服務商與服務，記錄例外及其上限。")),
    ("conduct", ("wse-advance.conduct",), ("Compliance lead", "法遵主管"),
     ("Resolve conflicts, agents and integrity concerns for this instruction.", "釐清本次指示的利益衝突、代理關係及誠信疑慮。")),
    ("exposure", ("wse-advance.exposure",), ("Treasury reviewer", "資金調度審查者"),
     ("Reconcile the group balance to a ledger on the same date, in the same units.",
      "依同一日期、相同單位的帳冊核對集團餘額。")),
    ("recourse", ("wse-advance.recourse",), ("Contracts counsel", "合約法務主管"),
     ("Verify refund and recovery rights against the named parties for these terms.",
      "依本次條件核對各方的退款責任與追償權。")),
    ("capacity", ("wse-advance.capacity",), ("Credit reviewer", "授信審查人員"),
     ("Check that the actual supplier can finance and deliver this order on the revised terms.",
      "確認實際供應商能否按修訂條件籌資並履約。")),
    ("continuity", ("wse-advance.operations", "capital-concentration", "capital-recovery"),
     ("Continuity lead", "營運持續主管"),
     ("Verify the supplier share, independent backup and drill against available stock.",
      "核對供貨占比、獨立備援及演練時間與現有庫存。")),
    ("liquidity", ("capital-liquidity", "capital-stress"), ("Treasurer", "資金主管"),
     ("Reconcile unrestricted cash, the reserve and both 30-day outflows.", "核對可動用現金、準備金與兩筆 30 天支出。")),
)


def follow_up(result):
    """List adverse matters before gaps and keep source and record IDs for every reason."""
    pending = {k: "open" for k in [*result["open"], *result["manualSources"]]}
    pending.update({k: "block" for k in result["blocking"]})
    evidence = {}
    for item in result["base"]["native"]["findings"]:
        refs = {entry["ref"] for lane in ("scopeReview", "evidenceReview") for entry in item[lane]["latest"]}
        evidence[item["ruleId"]] = dict(refs=sorted(refs), clause=item["locator"])
    extras = {item["id"]: item for item in result["checks"]}
    evidence.update({k: dict(refs=row["refs"], clause=row["clause"]) for k, row in extras.items()})
    evidence["gross-limit"] = dict(refs=[], clause="wse-advance gross", pointer="/exposure")
    items = []

    def add(need, keys, owner, follow):
        current = [k for k in keys if k in pending]
        if not current:
            return
        reasons = [dict(id=k, state=pending.pop(k), **evidence.get(k, dict(refs=[], clause=k))) for k in current]
        items.append(dict(need=need, owner=list(owner), request=list(follow), reasons=reasons))

    for need in NEEDS:
        add(*need)
    for key in list(pending):
        row = extras.get(key)
        add(key, [key], row["owner"] if row else result["owner"],
            row["nextStep"] if row else ["Review this source and its applicability separately.", "請另行審查此來源及其適用性。"])
    # Never expose a dated request as active after a subsequent change.
    return dict(historicalOnly=result["historicalOnly"],
                matters=sorted(items, key=lambda item: not any(why["state"] == "block" for why in item["reasons"])))
