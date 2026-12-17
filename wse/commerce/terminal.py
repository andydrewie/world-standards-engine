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
        for group, cmd in (("cases","demo"),("balances","batch"),("queues","queue"),("wires","wire"),("principals","principal"),("services","service"),("continuations","continuation"),("objections","objection"),("borrowings","borrowing"),("draws","draw"),("valuations","values"),("sequences","sequence"),("roles","roles"),("joint","joint"),("scenes","trial"),("notice","notice")):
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
    elif op in ("values","value-review"):
        yield line(tr("Combined","合併覆核"),route(x["handoff"])+"  ·  "+x["handoff"])
        yield line(tr("Ledger only","單看登錄簿"), route(x["booking"]["handoff"]))
        yield line(tr("Cutoff","資料截止"), x["at"]+"  ·  "+x["stage"])
        for r in x["comparison"]["amounts"]:
            yield line(r["ref"],tr("Delivered ","交貨價 ")+dollars(r["invoiceCents"])+
                       tr("  ·  Port ","  ·  出口地價值 ")+dollars(100*r["portDollars"])+
                       tr("  ·  Draw ","  ·  動用額度 ")+dollars(r["drawCents"]))
        for r in x["matches"]:
            yield line(r["move"], tr("Ledger ","登錄簿 ")+dollars(r["ledgerCents"])+
                       tr("  ·  Source ","  ·  原始資料 ")+dollars(r["sourceCents"]))
        yield line(tr("Stops","停止原因"),ids(x["blocking"]))
        yield line(tr("Unresolved","待釐清"),ids(x["open"]))
        yield tr("Internal comparison. No filing or reservation. Verify actual terms and clocks.",
                 "限內部比對，尚未申報或預留額度。應另查實際條款與時間。")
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
        disputed=[s for s,row in x["slots"].items()
                  if any(q["code"]=="separate-party-review" for q in row["blocking"])]
        if disputed:
            yield line(tr("Sanctions counsel","制裁法務另查"),ids(disputed))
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
    elif op == "mentions":
        yield tr("Selected public lists through ","選錄公開名單，截至 ")+x["asOf"]
        for r in x["lists"]:
            yield r["available"]+"  ·  "+r["id"]+"  ·  "+r["member"]+"  "+local(r)
            yield "  "+", ".join(r["names"])
            yield "  "+r["locator"]+"  "+r["url"]
        yield tr("Partial coverage. A name on a list establishes no shipment or current contract.",
                 "僅收錄部分名單。出現名稱無法證明曾出貨或合約仍然有效。")
    elif op == "option":
        yield tr("Hypothetical response times  ","假設回應時間  ")+x["baseline"]+" → "+x["candidate"]
        yield line(tr("Last request","申請截止"),str(x["optionThrough"] or "—"))
        yield line(tr("Extra cost","新增費用"),dollars(x["comparison"].get("incrementalCostMinor")))
        yield tr("Equal delay in both desks · Net change if effective / if ineffective",
                 "兩邊延遲相同天數｜方案有效或無效的淨差額")
        for r in x["matchedLagSensitivity"]:
            yield line(str(r["reviewDays"])+tr(" days"," 天"),
                       dollars(r.get("netIfEffectiveMinor"))+" / "+dollars(r.get("netIfNoRemedyMinor")))
        yield tr("No right to amend or measured benefit is established.","尚無法證實變更權利或實際效益。")
    elif op == "map":
        for row in x["links"]:
            yield f"{row['known']}  {row['id']}  {row['from']} → {row['to']}  {row['status']}  {local(row)}"
        yield tr("Public context only. A lot requires its own records.","僅供查考。特定批次仍需獨立證據。")
    elif op == "trial":
        yield tr("Fictional study","虛構情境") + "  ·  " + x["asOf"] + "  ·  " + x["actor"]
        for k,option in x["options"].items():
            r=option["report"]
            yield line(k, route(r["handoff"])+"  ·  "+ids(r["blocking"]+r["open"]))
    elif op=="queue":
        yield tr("Two fictional pending reviews","兩筆虛構待審申請")
        yield line(tr("In isolation","各自檢核")," / ".join(route(v) for v in x["stale"]["isolated"]))
        for l in x["stale"]["limits"]:
            yield line(tr("Excess","超出額度"),str(l["excess"]["units"])+" · "+dollars(l["excess"]["cents"]))
        for run in x["serial"]:
            yield line(" → ".join(run["order"])," / ".join(route(r["handoff"]) for r in run["entries"]))
            yield line(tr("Pending units","待審台數"),run["pending"]["units"])
        for s in x["sensitivity"]:
            premise=tr("Routine","例行需求") if s["assumption"]=="routine" else tr("Outage","停機")
            yield line(premise+" · "+tr("A first minus B first","A 優先減 B 優先"),
                       dollars(s["byOrderMinor"]["AB"]-s["byOrderMinor"]["BA"]))
        yield tr("No priority or right assigned. The two payoffs are hypothetical.",
                 "並未決定優先順序或授予權利。兩種效益均為假設。")
    elif op=="inspection":
        yield line(tr("Observation · UTC","查核時間 · UTC"),x["observedBy"]["utc"])
        for r in reversed(x["filings"]):
            yield line(r["number"],r["filed"]["eastern"]+" · "+r["filed"]["taipei"])
            yield "  "+r["title"]
            if "question" in r:
                yield "  "+local(r["question"])
            yield "  "+r["url"]
        yield tr("Filing may prompt review. Verify actual access and legal effect independently.",
                 "送交公開檢閱可提示先行覆核。實際取得時間與法律效力仍須另查。")
    elif op in ("wire","wire-review"):
        yield x["date"]+" "+x["at"]+" (New York) · "+route(x["handoff"])
        yield line(tr("Lender to agent","貸方匯予代理行"),x["toAgentBy"])
        yield line(tr("Minutes to deadline","距時限分鐘數"),x["minutesToDeadline"])
        yield line(tr("Register balance","獨立紀錄餘額"),dollars(x["remainingByRegisterMinor"]))
        yield line(tr("Wire reported","已獲報匯款"),x["settlement"]["wire"] if x["settlementKnown"] else tr("Unknown","尚未確認"))
        yield line(tr("Contrary","不符"),ids(x["blocking"]))
        yield line(tr("Open","待確認"),ids(x["open"]))
        yield tr("An earlier wire is possible. Confirm actual obligations with counsel.",
                 "可能已提前匯款，須由法務確認實際義務。")
    elif op in ("objection","objection-review"):
        lines={"unavailable":("History unavailable","無法依據歷史紀錄"),
               "defective":("Reconcile the register","核對有誤的登記紀錄"),
               "outstanding":("An objection remains open","仍有未決異議"),
               "clear":("No open objection in the register","登記簿中無未決異議")}
        yield tr("Can this order return to review?","這筆訂單能否重新送審？")
        yield x["asOf"]+"  ·  "+x["order"]+"  ·  "+route(x["handoff"])+"  ·  "+x["handoff"]
        yield line(tr("Current file","本次資料"),route(x["currentHandoff"]))
        yield line(tr("Register","異議登記簿"),tr(*lines[x["history"]["state"]]))
        yield tr("Internal status only. The report grants no authority.",
                 "只供內部查核，本紀錄不授予任何權限。")
    elif op in ("continuation","continuation-review"):
        yield tr("Did outside service actually end?","對其他帳戶的服務是否確實終止？")
        yield tr("Stopping new launches alone cannot answer this.","單憑停止新啟動，無法得知答案。")
        result=x["review"]
        yield result["asOf"]+"  ·  "+result["order"]+"  ·  "+route(x["handoff"])+"  ·  "+x["handoff"]
        yield line(tr("Face value","訂單面額"),dollars(result["orderFaceMinor"]))
        if not result["aligned"]:
            yield line(tr("Check scope","核對範圍"),ids(result["alignmentIssues"]))
        short={"launches":"新啟動","attachments":"既有執行個體轉入","opening":"期初狀態",
               "closing":"期末狀態","other":"其他分配途徑"}
        why={"mandate-mismatch":"不適用於此提案","current":"有效","unknown":"待查","exception":"有反面證據","expired":"已過期",
             "check-interest":"利益關係待查","different-scope":"範圍不符","unconfirmed-issuer":"出具者待查",
             "outside-period":"期間不符","premature-opinion":"觀察期未結束","inconclusive":"佐證不足"}
        for row in x["observations"]:
            word={"confirmed":"有佐證","unknown":"待查","exception":"有例外"}[row["finding"]]
            yield line(row["id"],tr(row["finding"],word)+" · "+tr(row["admission"],why.get(row["admission"],row["admission"])))
            if row["outsideReported"]:
                yield line(tr("Outside allocation","其他帳戶獲分配"),ids([tr(k,short[k]) for k in row["outsideReported"]]))
            if row["inconsistent"]:
                yield tr("Resolve the inconsistent closing statement.","先釐清期末紀錄的矛盾。")
            if row["missing"]:
                yield line(tr("Ask about","須補查"),ids([tr(k,short[k]) for k in row["missing"]]))
        if result["operatorRoleDisputes"]:
            yield line(tr("Confirm issuer role","核對出具者身分"),ids(result["operatorRoleDisputes"]))
        if result["knownAfterExpiry"]:
            yield line(tr("Learned after expiry","逾期才得知"),ids(result["knownAfterExpiry"]))
        for item in result["topics"].values():
            yield line(local(item),tr(item["state"],{"open":"待查","conflict":"有衝突","block":"須暫停",
                                                   "supported":"有佐證"}[item["state"]]))
        yield line(tr("Order review","訂單覆核"),route(result["prior"]["handoff"]))
        yield tr("Earlier provision only. No estimate of loss.","僅覆核先前的容量分配。無損失估計。")
    elif op in ("service","service-review"):
        yield x["asOf"]+"  ·  "+x["order"]+"  ·  "+route(x["handoff"])+"  ·  "+x["handoff"]
        yield line(tr("Order review","訂單覆核"),route(x["prior"]["handoff"]))
        yield line(tr("Face value","訂單面額"),dollars(x["orderFaceMinor"]))
        m=x["mandate"]
        yield line(tr("Earlier pool","先前容量"),m["pool"]+" · "+m["start"]+" / "+m["end"])
        if not x["aligned"]:
            yield line(tr("Check scope","核對範圍"),ids(x["alignmentIssues"]))
        if x["operatorRoleDisputes"]:
            yield line(tr("Confirm issuer role","核對出具者身分"),ids(x["operatorRoleDisputes"]))
        if x["knownAfterExpiry"]:
            yield line(tr("Learned after expiry","逾期才得知"),ids(x["knownAfterExpiry"]))
        for row in x["topics"].values():
            tag={"open":"待查","conflict":"有衝突","block":"須暫停","supported":"有佐證"}[row["state"]]
            yield line(local(row),tr(row["state"],tag))
            for v in row["exceptions"]:
                yield line(tr("Exception within","異議涵蓋期間"),v["from"]+" / "+v["through"])
            if row["missingDays"]:
                yield line(tr("Without support","缺佐證天數"),len(row["missingDays"]))
        yield tr("An unused right can matter. Equipment activity settles neither claim. No loss estimate.",
                 "未行使的權利仍可能影響結果。設備活動無法判定兩項主張。無損失估計。")
    elif op in ("principal","principal-review"):
        yield x["asOf"]+"  ·  "+route(x["handoff"])
        yield line(tr("Role check","身分覆核"),route(x["roleHandoff"]))
        if x["earlierIssues"]["separateParties"]:
            yield line(tr("Sanctions counsel","制裁法務另查"),ids([i["slot"] for i in x["earlierIssues"]["separateParties"]]))
        yield line(tr("Aggregate TPP","彙總 TPP"),x["aggregateTPP"])
        pct=x["allocation"]["shareBps"]
        yield line(tr("Center share","機房算力占比"),f"{pct//100}.{pct%100:02d}%" if pct is not None else "—")
        for c in x["checks"]:
            label={"conflict":"意見衝突","block":"須暫停","open":"待釐清","supported":"有佐證"}[c["state"]]
            yield line(local(c),tr(c["state"],label))
        yield tr("Counsel supplies the assessment. Neither figure alone settles the question.",
                 "須由出口法務判定，兩項數值均無法單獨決定結果。")
    elif op in ("borrowing","borrowing-review"):
        a=x["reconstructed"]
        yield tr("Fictional loan · selected conditions","虛構貸款 · 僅覆核指定條件")
        yield line(tr("June 4 review","6 月 4 日覆核"), route(x["original"]["handoff"]))
        yield line(x["asOf"], route(a["handoff"]))
        yield line(tr("Request","擬借金額"),dollars(a["requestedMinor"]))
        yield line(tr("Ordinary minimum","一般最低申請金額"),dollars(a["minimumMinor"]))
        yield line(tr("Supported ceiling","有佐證的上限"),dollars(a["supportedUpperMinor"]))
        yield line(tr("Optimistic ceiling","最佳情況下的上限"),dollars(a["possibleUpperMinor"]))
        if a["ordinaryPossible"] is False:
            yield tr("No ordinary amount fits. Check the specific exception.","無符合一般條件的金額。另查特定例外。")
        if a["specificAgreement"] is True:
            yield tr("Smaller request separately agreed in this example.","本例已另行同意較小金額。")
        yield line(tr("Latest filing (NY)","最晚送件（紐約）"), a["requestByNewYork"])
        yield line(tr("Stop / open","暫停 / 待查"),ids(a["blocking"])+" / "+ids(a["open"]))
        for f in x["screen"]["filings"]:
            state = dict(timely="按期",late="逾期送達",due="今日到期",overdue="過期待查",pending="未到期",conflict="資料衝突")
            yield line(f["id"],f["dueOn"]+"  "+tr(f["state"],state[f["state"]]))
        yield local(x["limits"])
    elif op in ("draw", "draw-review"):
        yield tr("Illustrative loan · selected checks only","虛構貸款 · 僅覆核指定條件")
        yield line(tr("Request","擬借金額"),dollars(x["terms"]["amountMinor"]))
        for name,key in [(tr("Event day","當日判斷"),"original"),(tr("As known later","按所選日重查"),"reconstructed")]:
            r = x[key]
            yield line(name, r["knownBy"]+"  "+route(r["handoff"]))
            yield line(tr("Price bounds","按採購價試算"),dollars(r["supportedMinor"])+" – "+dollars(r["possibleMinor"]))
            yield line(tr("Hold / open","暫停 / 待查"),ids(r["blocking"])+" / "+ids(r["open"]))
        for v in x["filings"]:
            state = dict(timely="按期",late="逾期送達",due="今日到期",overdue="過期待查",pending="未到期",conflict="資料衝突")
            yield line(v["id"],v["dueOn"]+"  "+tr(v["state"],state[v["state"]]))
        yield local(x["limits"])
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
