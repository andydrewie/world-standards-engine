"""What can the *published record* add to a reconstructed decision?

Only pass the already projected day-end rows. Never infer that a particular
commercial desk knew about committee deliberations or SEC correspondence.
"""
from datetime import date
from .desk import both
from .wire import need


def interval(first, last):
    result=(date.fromisoformat(last)-date.fromisoformat(first)).days
    need(result>=0,"reversed public clock")
    return result


def findings(items, mapped):
    public = {row["id"]:row for row in items}
    result = []

    def entry(key,refs,title,reading,action,figures):
        dates = [(mapped.get(k) or public.get(k))["known"] for k in refs]
        result.append(dict(id=key, sources=refs, publicBy=max(dates), title=title, reading=reading,
                           followUp=action, quantities=figures, scope="retrospective-public",
                           avoidedLossMinor=None, incrementalOutcomeKnown=False))

    issuer = ["FD-014","FD-015","FD-016","FD-017","FD-018"]
    if all(k in mapped for k in issuer) and {"fy26-q2-sale","fy26-h1-net"} <= public.keys():
        response, feed = mapped["FD-016"],mapped["FD-018"]
        sale = public["fy26-q2-sale"]
        cutoff = sale.get("markers",{}).get("periodEnd")
        need(cutoff == "2025-07-27", "unexpected reporting period")
        value = next(i for i in sale["figures"] if i["id"] == "outsideH20")
        need(value["unit"] == "USDm" and value["value"]=="650"
             and value["precision"]=="approximate","outside revenue changed")
        entry("market", ["fy26-q2-sale","fy26-h1-net",*issuer],
              both("One customer tests the market claim","一名客戶的營收，如何解讀「沒有市場」？"),
              both("NVIDIA reported about $650m of H20 revenue from one unrestricted customer outside China for the quarter ended July 27. "
                   "On July 31 it told SEC staff there was no outside market and little alternative use. "
                   "The revenue became public first. The response reached the public feed 166 days after filing.",
                   "NVIDIA 申報，截至 7 月 27 日的一季，來自中國以外一名不受限制客戶的 H20 營收約 6.5 億美元。7 月 31 日回函卻稱境外沒有市場，其他用途也極有限。"
                   "銷售資料先公開，回函到申報後 166 天才進入公開索引。"),
              both("The number of orders and the prospect of repeat demand remain unknown. Reconcile the affected stock, dates, license scope, "
                   "contribution margin and alternatives before valuing another lot. The exchange decides no export issue.",
                   "無從確認訂單筆數或需求能否延續。估算另一批貨的價值前，應對清存貨、日期、許可範圍、邊際貢獻和替代方案。"
                   "財報問答沒有裁定出口權限。"),
              dict(periodEnded=cutoff, responseDate=response["period"], filingDay=sale["known"],
                   correspondencePublicBy=feed["known"], revenueUSDmApprox=int(value["value"]),
                   daysFromCloseToLetter=interval(cutoff,response["period"]),
                   daysFromLetterToPublic=interval(response["period"],feed["known"]),
                   daysFromRevenueDisclosureToPublic=interval(sale["known"],feed["known"])))

    if {"FD-013","FD-019","FD-020"} <= mapped.keys():
        factors = []
        for measure, original, adjusted, observed in (
            ("revenue",190000,160000,215900),("proxyNonGAAPOperatingIncome",120000,96000,137300)):
            factors.append(dict(metric=measure, originalUSDm=original, revisedUSDm=adjusted,
                                observedUSDm=observed, aboveOriginalUSDm=observed-original,
                                aboveRevisedUSDm=observed-adjusted,
                                aboveBoth=observed>=max(original,adjusted)))
        entry("incentives",["FD-013","FD-019","FD-020"],
              both("The committee had planned for controls","委員會早已預設管制情境"),
              both("The May 2026 proxy says the committee planned in March 2025 for an H20 restriction during the first "
                   "fiscal half. The April trigger lowered stretch goals. Actual results exceeded both sets of thresholds.",
                   "2026 年 5 月的委託書指出，薪酬委員會在 2025 年 3 月已預設上半會計年度 H20 受限的情境。"
                   "4 月管制生效後調降挑戰目標，最終實績高於兩套門檻。"),
              both("At fixed results the caps bind either way. Ask which purchasing teams also had contingency plans "
                   "and contractual options. The target changes cannot measure losses avoided.",
                   "若實績不變，兩者均達獎酬上限。應另查哪些採購單位也有應變計畫與合約調整權。目標差額不能當作減少的損失。"),
              dict(roundedAsInProxy=True, metrics=factors, cashPayoutCapPct=200,
                   singleYearEligibleSharesCapPct={"CEO":150,"otherNamedExecutives":200},
                   capReachedInBothAtFixedResults=all(r["aboveBoth"] for r in factors),
                   mechanicalChangeAtFixedResultsPctPoints=0))
    return result[::-1]
