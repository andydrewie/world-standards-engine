"""Concise terminal reports. The complete, stable interface is the JSON output."""
from __future__ import annotations


def dollars(n):
    if n is None:
        return "—"
    return ("−" if n < 0 else "") + f"US${abs(n)//100:,}.{abs(n)%100:02d}"


def brief(op, value, language="en"):
    zh = language == "zh"

    def tr(a,b):
        return b if zh else a

    def local(obj):
        return obj[language]

    def route(k):
        return dict(zip(("hold-proposal","seek-evidence","human-review","reassess"), (
            tr("Hold this proposal","暫停此提案"), tr("Obtain evidence","補取證據"),
            tr("Refer for a human decision","轉交人工決策"), tr("Reassess","重新評估"))))[k]

    def line(label, value):
        return f"{label:<15}  {value}"

    def ids(keys):
        return ", ".join(keys) or "—"

    x = value
    if op == "list":
        for group, cmd in (("cases","demo"),("balances","batch"),("sequences","sequence"),("roles","roles"),("joint","joint"),("scenes","trial"),("notice","notice")):
            for row in value[group]:
                yield line(f"{cmd} {row['id']}",local(row))
        return
    if op in ("demo","pair","evaluate","compare","trace"):
        if op == "trace":
            x = x["result"]
        yield route(x["handoff"]) + "  ·  " + x["handoff"]
        comparison = "current" in x
        if comparison:
            from .continuity import limit, stop_keys
            yield line(tr("Earlier","先前"),route(x["previous"]["handoff"]))
            yield line(tr("Retained","支持仍有效"),ids(x["retainedSupport"]))
            yield line(tr("Rechecked","重查"),ids(r["id"] for r in x["reconsidered"]))
            yield line(tr("History open","歷史待查"),ids(x["unresolvedHistory"]))
            stops=stop_keys(x["previous"], x["current"], x["unresolvedHistory"])
            if stops:
                yield line(tr("Carried stops","前案續停"),ids(stops))
                for key in stops:
                    cap=limit(x["previous"],key)
                    if cap is not None and x["current"]["proposal"]["amountMinor"]>cap:
                        yield line(tr("Prior limit","先前上限"),key+" · "+dollars(cap))
            if x["unresolvedHistory"]:
                yield line(tr("New file alone","僅看新資料"), route(x["current"]["handoff"]))
            x = x["current"]
        p = x["proposal"]
        yield line(tr("Action","擬議行動"),f"{x['action']}  {p['id']}  r{p['revision']}  {x['actionDate']}")
        yield line(tr("Known by","資訊截至"),x["asOf"])
        yield line(tr("Current stops","本次停止原因") if comparison else tr("Stops","停止原因"),ids(x["blocking"]))
        yield line(tr("Current gaps","本次待查") if comparison else tr("Unresolved","仍待釐清"),ids(x["open"]))
        for k, en, tc in (("requestMinor","Request","金額"),("reserveCeilingMinor","Cash test only","僅現金測試"),
                          ("maximumMinor","Numeric ceiling","數值上限")):
            if x["calculations"].get(k) is not None:
                yield line(tr(en,tc),dollars(x["calculations"][k]))
        for r in x["worklist"]:
            item = next((c for c in x["checks"] if c["id"]==r["condition"]), None)
            if item:
                yield f"• {item['id']} · {r['owner']}  " + (item["zh"] if zh else r["action"])
    elif op in ("balance","batch"):
        c=x["balance"]
        def volume(r):
            return f"{r['units']:,} " + tr("device" if abs(r["units"])==1 else "devices","台") + "  ·  " + dollars(r["cents"])
        yield line(tr("Batch","合併覆核"),route(x["handoff"])+"  ·  "+x["handoff"])
        yield line(tr("Internal register","內部登錄簿"),x["asOf"]+"  "+x["line"]["instrument"])
        for r in x["orders"]:
            yield line(r["move"],tr("Order alone","單看訂單")+"  ·  "+route(r["handoff"]))
        yield line(tr("Shipped or reserved","已出貨或預留"),volume(c["used"]))
        yield line(tr("Proposals together","本批合計"),volume(c["requested"]))
        for r in c["limits"]:
            yield line(r["key"],tr("After this batch","合併後餘額")+"  "+volume({k:r[k]["after"] for k in ("units","cents")}))
        yield line(tr("Stops","停止原因"),ids(x["blocking"]))
        yield line(tr("Unresolved","待核事項"),ids(x["open"]))
        yield tr("Conditional comparison only. Verify the live register. No capacity reserved.",
                 "僅依前提試算。仍須核實最新登錄簿，未預留任何額度。")
    elif op in ("roles","role-review"):
        yield line(tr("Combined","合併覆核"),route(x["handoff"])+"  ·  "+x["handoff"])
        yield line(tr("Order alone","單看原訂單"),route(x["merchantHandoff"]))
        yield line(tr("Order stops","訂單暫停"),ids(x["merchant"]["blocking"]))
        yield line(tr("Order open","訂單待查"),ids(x["merchant"]["open"]))
        yield line(tr("As of","資訊截至"),x["asOf"]+"  ·  "+x["merchant"]["proposal"]["order"])
        for k,row in x["slots"].items():
            issues=list(dict.fromkeys(r["code"] for r in row["blocking"]+row["open"]))
            yield line(k, local(row)+"  ·  "+route(row["handoff"]) +
                       ("  ·  "+row["owner"]+"  ·  "+ids(issues) if issues else ""))
        if x["unplacedReviews"]:
            yield line(tr("Unplaced","無法對應的覆核"),ids(x["unplacedReviews"]))
        yield tr("Check the source columns and any undisclosed participants separately.",
                 "請另查原始欄位是否完整，以及是否仍有其他參與者。")
    elif op in ("joint","facility"):
        f = x["allocation"]
        yield line(tr("Funding only","僅融資部分"),route(x["proposedFundingHandoff"])+"  ·  "+x["order"])
        yield tr("Internal file for the authorized joint reviewer.","限獲授權的合併覆核人員查閱。")
        yield line(tr("Cash requested","申請合計"),dollars(f.get("total")))
        yield line(tr("Numeric ceiling","數值上限"),dollars(f.get("maximum")))
        yield line(tr("Stops","停止原因"),ids(k for k,v in x["tests"].items() if v in ("block","conflict")))
        yield line(tr("Open","待查"),ids(k for k,v in x["tests"].items() if v=="open"))
        for item in x["jointReview"]["commonEvidence"]["issues"]:
            yield line(tr("Record to reconcile","待核對紀錄"),item["filedWith"]+" → "+item["target"]+
                       " · "+item["issue"]+" · "+ids(item["records"]))
        bank = x["independentInstrument"]
        yield line(tr("Bank review","另行審單"),str(bank.get("responseDeadline") or "—")+"  ·  "+route(bank["handoff"]))
    elif op in ("sequence","reconcile"):
        yield route(x["handoff"]) + "  ·  " + x["handoff"]
        yield line(tr("Current file","單看本次"), route(x["current"]["handoff"]))
        yield line(tr("Last pair only","僅比前次"), route(x["latestPair"]))
        yield line(tr("Full register","全部紀錄"), route(x["handoff"]))
        for c in x["comparisons"]:
            p = c["prior"]
            yield line(f'r{p["revision"]} → r{x["current"]["proposal"]["revision"]}',
                       f'{p["asOf"]}  {route(c["handoff"])}  ·  {ids(c["unresolvedHistory"])}')
            if c["disposition"]["reconciled"]:
                yield line(tr("Reconciled","其後解決"),ids(c["disposition"]["reconciled"]))
            if c["disposition"]["discrepancies"]:
                yield line(tr("Books differ","餘額不符"),ids(c["disposition"]["discrepancies"]))
            if p["unpaidMinor"] is not None:
                yield line(tr("Earlier balance","先前未付餘額"), dollars(p["unpaidMinor"]))
        yield line(tr("New request","本次申請"), dollars(x["current"]["proposal"]["amountMinor"]))
        yield line(tr("Prior stops","舊案未解限制"),ids(x["blockingHistory"]))
        yield line(tr("Prior gaps","舊案待補證據"),ids(x["openHistory"]))
        yield line(tr("Current stops","本次暫停原因"),ids(x["current"]["blocking"]))
        yield line(tr("Current gaps","本次待補證據"),ids(x["current"]["open"]))
        yield tr("Internal review only. Trust in the original register is assumed.",
                 "限內部覆核。須另行確認原始登錄資料可信。")
    elif op == "history":
        yield x["asOf"]+"  ·  "+local(x["role"]["name"])+"  ·  "+local(x["evaluation"]["label"])
        yield local(x["role"]["question"])
        for track in x["evaluation"]["priorities"].values():
            last = track["latest"]
            if last:
                yield line(local(track["name"]),f"{last['known']}  [{last['record']}] "+local(last["task"]))
        yield line(tr("Still needed","仍需取得"),local(x["role"]["missing"]))
        if x["incumbentRecords"]:
            yield tr("Records a conventional team could request, subject to lawful access","一般審查團隊可依法申請的紀錄")
            for r in x["context"]:
                if r["id"] in x["incumbentRecords"]:
                    yield f"{r['known']}  {r['id']}  {local(r)}"
                    yield r["limitZh" if zh else "limit"]
        for c in x["counterevidence"]:
            yield line(c["publicBy"],local(c["title"]))
            yield local(c["reading"])
            yield local(c["followUp"])
            yield line(tr("Records","紀錄"),ids(c["sources"]))
        yield tr("No actual order or savings established.","無法證實特定訂單或可節省金額。")
    elif op == "map":
        for row in x["links"]:
            yield f"{row['known']}  {row['id']}  {row['from']} → {row['to']}  {row['status']}  {local(row)}"
        yield tr("Public context only. A lot requires its own records.","僅供查考。特定批次仍需獨立證據。")
    elif op == "trial":
        yield tr("Fictional study","虛構情境") + "  ·  " + x["asOf"] + "  ·  " + x["actor"]
        for k,option in x["options"].items():
            r=option["report"]
            yield line(k, route(r["handoff"])+"  ·  "+ids(r["blocking"]+r["open"]))
    elif op == "lease":
        from research.commerce.lease import model
        yield model.render(x,zh=zh)
    elif op == "notice":
        yield x["asOf"]+"  ·  "+x["actor"]+"  ·  "+route(x["handoff"])
        for c in x["agreementSteps"]:
            yield line(c["id"],c["state"]+"  ·  "+local(c))
    else:
        raise ValueError("omit --brief for this structured record")
    if op in ("demo","pair","evaluate","compare","trace","notice","roles","role-review","joint","facility","trial"):
        yield tr("Internal only. Digests can distinguish alternative input files.","限內部使用。摘要雜湊值可用於比對不同輸入檔。")
    if "digest" in value:
        yield "SHA-256  "+value["digest"]
    yield tr("Advisory only. No approval or execution authority.","僅供覆核。無核准或執行權限。")
