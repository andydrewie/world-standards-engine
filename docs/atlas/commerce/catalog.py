"""Build the private commerce index from both editable Mermaid editions."""
from dataclasses import dataclass
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODES = ("en", "zh")
TAGS = {"implemented": ("Implemented", "已實作"), "experimental": ("Experimental", "實驗模型"),
        "historical": ("Historical", "歷史紀錄"), "technical": ("Technical", "技術資料")}


@dataclass(frozen=True)
class Plate:
    key: str
    status: str
    basis: tuple[str, ...]
    note: tuple[str, str]


PLATES = (
    Plate("roles", "implemented", ("cases/commerce/export.json", "wse/commerce/profile.py"), (
        "The file assigns three roles to East Pier. A separate access record names the operator and end user. "
        "Horizon Holdings controls the end user. Orchard Devices owns the goods. "
        "The recorded movements end at the U.S. depot.",
        "提案由 East Pier 兼任三個角色。營運商與最終使用者另有存取紀錄。"
        "Horizon Holdings 控制最終使用者，貨物則屬於 Orchard Devices。實際移交紀錄只到美國倉庫。")),
    Plate("flows", "implemented", ("wse/commerce/examples.py", "wse/commerce/evidence.py",
                                  "wse/commerce/obligations.py"), (
        "In the separate inventory financing example, the arrows show movement, a proposed claim and internal "
        "record access. Reconcile the lot, serials 30101–30900 and seal SEAL-8. Ask who else has a claim "
        "on the same collateral.",
        "另以存貨融資為例。箭頭分別表示實際移交、擬取得的擔保權和內部資料流向。"
        "核對批號、序號 30101 至 30900 及封條 SEAL-8，再查誰對同一批擔保品主張權利。")),
    Plate("counterparty", "implemented", ("cases/commerce/advance.json", "wse/commerce/profile.py",
                                         "wse/commerce/obligations.py"), (
        "Change only the beneficiary of the supplier advance. The payee affects the mandate, ownership review, screening, collection, account, identity and exposure records. "
        "The direct payment terms also leave the affiliate’s entitlement unresolved. "
        "Request a valid collection mandate or assignment and check whether payment discharges this debt.",
        "僅更改預付款收款人，授權、所有權、交易限制、收款權、帳戶、法人身分與曝險佐證都須重查。原來直接付給賣方的條件也不足以證明關係企業有權收款。"
        "請索取有效的代收授權或債權讓與文件，確認付款能否清償這筆債務。")),
    Plate("regulation", "implemented", ("research/commerce/regimes/sources.json", "wse/commerce/regulation.py"), (
        "This limited U.S. Export Administration Regulations (EAR) comparison assumes reviewed classification, "
        "Singapore headquarters for the consignee, user and their parents, and use outside a data center. "
        "There is no matching license, claimed exception, transition relief or reporting plan. The earlier "
        "text and the Bureau of Industry and Security’s non-enforcement instruction need legal review. Check all other controls separately.",
        "本例只比較美國《出口管理條例》（EAR）的部分規定。假設分類已核實，收貨人、使用者及各自母公司的總部均在新加坡，"
        "用途與資料中心無關。本案無適用許可，未主張例外或過渡措施，也無申報計畫。較早的條文與美國商務部工業與安全局"
        "暫不執法的指示仍須交法務判讀。其他管制另查。")),
    Plate("evidence", "implemented", ("cases/commerce/advance.json", "wse/commerce/evidence.py",
                                     "engine/Wse/Commerce.lean"), (
        "Keep the invoice claim fixed. Vary the origin or conclusion of the second record. "
        "These examples assume the method, date, access and scope are valid. A reviewer must authenticate the records.",
        "保持發票主張不變，分別更改第二份紀錄的來源或結論。假設方法、日期、存取權與範圍均符合要求。紀錄真偽須由審查人員核實。")),
    Plate("carbon", "experimental", ("research/commerce/operations/README.md", "wse/freight.py"), (
        "For one tonne, multiply kilometres by the assumed grams of CO₂e per tonne-kilometre and divide by 1,000. "
        "The mixed route adds 15, 200 and 5 kg. The road route yields 220 kg. The two hypothetical routes may have different endpoints. "
        "Distances are schematic.",
        "以一公噸計，各段公里數乘以假設的每噸公里排放克數，再除以 1,000。海陸聯運三段分別排放 15、200 和 5 公斤，"
        "全程公路也得出 220 公斤。兩條假設路線的起訖點未必相同。圖中距離未按比例繪製。")),
    Plate("disclosure", "experimental", ("research/commerce/privacy/README.md", "wse/commerce/privacy.py"), (
        "The drawing shows the disclosure a guard is designed to prevent. Assume permission, complete shared history "
        "and initial quantities 10–17. Test all possible answers before replying. After the first reply, a question "
        "about 16 would leave two possible quantities either way. Unmodeled recipient knowledge can defeat the guard.",
        "圖中示範要防範的洩漏。假設有揭露許可、掌握收件人共享的完整紀錄，而且原始存量為 10 至 17 件。"
        "回答前先檢查每種可能的答案。第一題後若改問是否至少有 16 件，兩種回答都各留下兩種可能。收件人另有資訊時，防護可能失效。")),
    Plate("exposure", "implemented", ("cases/commerce/advance.json", "wse/commerce/economics.py",
                                     "research/commerce/record/baseline.md"), (
        "Start with the $35,000 advance and raise the request to $40,000. All figures are USD. The $45,000 stress allowance includes $20,000 beyond the ordinary scenario. "
        "The buyer protects a $30,000 reserve. Keep the other terms fixed and review the recovery plan. "
        "The alternatives compare capital conditions only.",
        "把預付申請從 35,000 元提高到 40,000 元。金額均為美元。壓力情境預留 45,000 元，包含額外的 20,000 元。買方須保留 30,000 元現金。"
        "其餘條件維持不變，另查恢復供應計畫。替代方案只比較資金條件。")),
    Plate("reconsider", "experimental", ("wse/commerce/operations.py", "research/commerce/operations/README.md"), (
        "The 14 December correction replaces a withdrawn reading and includes a fresh review opinion. At least 12 kWh per start and an 80% yield cap "
        "are hypothetical. The October claim excludes outside work, old stock and work in progress carried in. "
        "Round each ceiling down to whole units. The corrected electricity range puts the upper bound between 1,001 and 1,006 starts. "
        "Materials and capacity cap that at 1,000.",
        "12 月 14 日以更正值取代撤回的電表讀數，並附上新的查證意見。每件投產至少耗電 12 度、良率上限 80% 皆為假設。"
        "10 月的廠內產量不含委外、庫存與期初在製品。各階段上限皆取整數，捨去小數。"
        "單看更正後的用電量，投產上限介於 1,001 和 1,006 件，材料與產能則限制在 1,000 件。")),
    Plate("h20", "historical", ("research/commerce/precursor/README.md",
                               "research/commerce/nv-findings/ecosystem.json",
                               "research/commerce/nv-controls/ecosystem.json",
                               "research/commerce/nvidia/timeline.json", "research/commerce/nvidia/README.md"), (
        "The 12 December 2024 CSIS report (FD-011) documents an earlier debate. Its date identifies the "
        "PDF edition. First public access and actual readership are uncertain. On 30 January 2025 a House "
        "committee published its leaders’ 29 January letter asking the National Security Advisor to consider "
        "H20 controls (CT-037). The request changed no law. The 15 April filing dates NVIDIA’s "
        "notice to 9 April and the indefinite-duration update to 14 April (B25). The requirement covered "
        "specified items and destinations, including a headquarters or ultimate-parent test. The Q1 reconciliation gives "
        "the later charge (C126). Dollars are U.S. dollars. The 69 days measure the interval from House publication "
        "to company notice. Contract deadlines, usable alternatives and any benefit from earlier review remain unknown.",
        "CSIS 報告（FD-011）記錄了更早的討論。2024 年 12 月 12 日是 PDF 版本日期，首次公開時間與實際讀者均未確定。"
        "美國眾議院一個委員會於 2025 年 1 月 30 日公布兩位委員會領袖 29 日的信函，建議國家安全顧問考慮管制 H20（CT-037）。"
        "這項請求沒有改變法規。據 4 月 15 日申報，NVIDIA 於 9 日收到許可要求，14 日獲告知期限未定（B25）。"
        "許可要求涉及指定品項和目的地，也須查總部及最終母公司所在地。首季財務調節表列出後來認列的費用（C126）。"
        "69 天是從眾院公布信函到公司接獲通知的間隔。合約期限、可行替代方案與提前審查的效益仍未知。")),
    Plate("compute", "technical", ("research/commerce/nv-controls/ecosystem.json",
                                 "research/commerce/nv-environment/SOURCES.md",
                                 "research/commerce/experiments/README.md"), (
        "The table describes NVIDIA’s 14 August revision (CT-015). An unlisted feature in that article says "
        "nothing about another service or a later release. A signed inventory report can establish the report’s "
        "origin and integrity. Verify physical custody, tenant access, permitted use and the economic beneficiary "
        "separately. In the fictional tenant test a matching serial coexists with a disputed user. "
        "That test does not simulate NVIDIA’s service.",
        "表格依據 NVIDIA 於 8 月 14 日修訂的文章（CT-015）。文中未列的功能，不能推論其他服務或日後版本也沒有。"
        "簽章清冊可供驗證報告來源及完整性。設備保管、租戶權限、允許用途與經濟受益人仍須分開核實。"
        "在虛構的租戶測試中，序號雖然相符，使用者紀錄卻有出入。這項測試未模擬 NVIDIA 的服務。")),
    Plate("receipt", "experimental", ("research/commerce/option/README.md",
                                     "research/commerce/experiments/README.md",
                                     "research/commerce/experiments/observations.json",
                                     "wse/commerce/scenarios.py", "wse/commerce/option.py"), (
        "The exporter receives the disputed record on 4 June in both C and D. The bilateral grant in C takes "
        "effect on 7 June. D adds network permission from 4 June. Add the same number of calendar days to each "
        "permitted date to find who can request an amendment through 8 June inclusive. At 0–1 days both can ask, "
        "at 2–4 only D can and at 5 neither can. An amendment still requires consent. If the local file A is "
        "also usable on 4 June, the lead disappears. With a common admission filter, the worksheet and WSE "
        "agreed on all 4,152 matched views across the wider experiment.",
        "同一出口商在 C 與 D 兩種情境均於 6 月 4 日收到有爭議的收貨紀錄。C 依雙方約定於 7 日才獲准使用，D 透過授權網路在 4 日就可使用。"
        "從各自獲准使用當天加上相同的回應天數，按日曆日計，8 日當天仍可請求改約。需 0 至 1 天時兩者都來得及，"
        "需 2 至 4 天時僅 D 趕得及，需 5 天時都來不及。改約仍須對方同意。若內部檔案 A 也在 4 日可用，時間優勢就消失。"
        "整套實驗以同一套權限條件篩選證據，檢核表與 WSE 在 4,152 個對照視角的建議全數一致。")),
    Plate("ecosystem", "historical", ("research/commerce/nv-upstream/ecosystem.json",
                                     "research/commerce/nv-downstream/ecosystem.json",
                                     "research/commerce/nv-finance/ecosystem.json",
                                     "wse/commerce/ecosystem.py"), (
        "Read each branch separately. A role belongs to the named entity. It does not extend to its group. "
        "The lower panel concerns one delayed draw term loan agreement dated 30 March 2026. "
        "Its three entries below describe the same financing. Verify any draw, security grant and access to "
        "serials independently. Dates identify the public versions used here.",
        "請分支閱讀。具名公司的角色不能推及整個集團。下方另列 2026 年 3 月 30 日簽訂的延遲動支定期貸款協議。"
        "表末三筆紀錄均指同一筆融資。實際動支、擔保權設定及序號查閱權須另查。日期表示本圖所用公開版本可取得的時間。")),
    Plate("edgar", "historical", ("research/commerce/edgar-clock/README.md",
                                  "research/commerce/edgar-clock/clock.json",
                                  "research/commerce/edgar-clock/sources.json",
                                  "research/commerce/nvidia/timeline.json"), (
        "SEC staff asked about other buyers and uses while reviewing NVIDIA’s supplemental presentation "
        "of a first-quarter charge. The reply described the market for H20 and customers’ preference for newer "
        "Blackwell products. The quarterly report describes one customer. The number of sales, their dates and "
        "the underlying orders remain unknown. The reserve release reduced expense. Do not add it to revenue.\n\n"
        "EDGAR records July filing and acceptance dates for this exchange. Its 13 January dissemination index lists "
        "these letters and a separate 10 September review completion letter. On 27 August an EDGAR reader could see "
        "the quarterly results. The correspondence became available through this channel in January. "
        "Sales to one customer could coexist with weak recurring demand. How NVIDIA defined “market” and who "
        "knew what about those sales at the time remain open questions. The records provide no basis to infer "
        "misconduct or quantify preventable loss.",
        "美國證交會人員審閱 NVIDIA 對第一季費用的補充財務說明時，詢問 H20 能否另尋買家或用途。"
        "公司回函提及 H20 的市場及客戶偏好新一代 Blackwell 產品。季報提到一家客戶，"
        "並未列出銷售筆數、日期或訂單紀錄。存貨備抵回轉會減少費用，不可加計為營收。\n\n"
        "EDGAR 記載的兩封信函申報及受理日期都在 7 月。這兩封信與 9 月 10 日的審閱完成函同列於隔年 1 月 13 日的公開發布索引。"
        "8 月 27 日已可在 EDGAR 查到季度業績，到隔年 1 月才可查到這些信函。一家客戶的交易與後續需求疲弱可能同時成立。何謂「市場」、誰在何時"
        "得知交易仍未釐清。這些紀錄不足以認定有不當行為，也無法據以計算可避免的損失。")),
    Plate("proxy", "historical", ("research/commerce/option-falsification/README.md",
                                  "research/commerce/option-falsification/index.json",
                                  "research/commerce/nvidia/timeline.json"), (
        "The proxy dates the compensation committee’s decision to March 2025. By the time EDGAR accepted "
        "the proxy on 12 May 2026 in New York, it was already 13 May in Taipei. "
        "The committee provided for an automatic reduction if additional H20 export controls arose in the first "
        "half of FY2026. NVIDIA reported the 9 April notice on 15 April. Neither the precise March day nor the "
        "committee’s knowledge of a specific future notice is established.\n\n"
        "Hold the FY2026 results fixed and compare each to its original and adjusted stretch goal. At either set "
        "the cash plan reaches 200% of target and the single-year performance stock units reach 150% for the CEO "
        "and 200% for the other named executive officers. These are maximum payout and eligibility rates. "
        "Vesting, realized compensation and any effect on behavior are separate questions. Both bars start at "
        "zero and use the same scale.",
        "股東會委託書的受理日期是紐約時間 2026 年 5 月 12 日，當時臺北已是 13 日。文件回溯說明，"
        "薪酬委員會於 2025 年 3 月訂定條件，若 2026 財年上半年新增 H20 出口管制，"
        "最高獎酬門檻就自動調降。NVIDIA 於 4 月 15 日申報 9 日收到的通知。現有資料未載明 3 月的決定日期，"
        "也無法確認委員會是否預先知道具體通知內容。\n\n"
        "以相同的 2026 財年實績分別套用兩套門檻。兩者的現金獎酬都達到目標額的 200%，單年度績效股票可歸屬股數"
        "也都達到目標股數的 150%（執行長）及 200%（其他列名高階主管）。這些是現金獎酬及可歸屬股數的比率上限。"
        "實際歸屬、最終報酬及行為是否改變須另查。兩圖皆從零起算，比例尺相同。")),
    Plate("balance", "experimental", ("research/commerce/record/balance.md", "cases/commerce/export.json",
                                     "wse/commerce/allocations.py", "wse/commerce/balance.py"), (
        "On 15 December 2026 both teams see the same balance. Request A (PO-800) would use it all. "
        "Request B (PO-801) alone would leave 799 units and US$3,995,000. Count the 2 December shipment once "
        "and check both proposals together. The batch exceeds both limits.\n\n"
        "These internal limits allow no overage in this exercise. The example sets no legal rule or tolerance. "
        "Reconcile the shared register before seeking human authorization. This check reserves nothing and gives "
        "neither team priority.",
        "2026 年 12 月 15 日，兩組看到同一筆餘額。若只執行 A（PO-800），餘額會歸零。"
        "若只執行 B（PO-801），會剩下 799 台及 3,995,000 美元。12 月 2 日的出貨只計一次，再合併檢查兩筆申請。"
        "合計數量和金額都超過上限。\n\n"
        "本例的內部條件不允許超額，無法據此推定法定規則或容許差額。提請權責人員核准前，"
        "須先核對共用台帳。此項查核不會預留額度，也未指定哪一組優先。")),
    Plate("postdraw", "experimental", ("research/commerce/record/borrowing.md",
                                      "research/commerce/nv-downstream/sources.json",
                                      "wse/commerce/draw.py", "wse/commerce/draw_examples.py",
                                      "wse/commerce/borrowing_examples.py"), (
        "The reference is CoreWeave’s 30 March 2026 credit agreement, filed 31 March (DN-CW40). "
        "The loan and records are fictional. Separately assume the agent agreed to a smaller amount under "
        "§2.03(b) and the borrower drew it on 4 June. Under the final paragraph of “DC Funding Conditions” "
        "the acceptance and testing documents stand in for clauses (b)–(d) within the covered scope. "
        "Title and separate insurance and installation requirements still need review. Some terms are redacted.\n\n"
        "Assume no extension. Under §1.05 and the example’s bank calendar, Saturday 4 July moves to Monday 6 July. "
        "The later officer certificate covers delivery, power supply and power contracts. It differs from the "
        "testing certificate. In a second version, delivery of the report on 6 July becomes known on 8 July. "
        "Both files look the same on 7 July. The 60-day list covers racks purchased with the loan. "
        "Individual GPU serials have a separate provision in §5.22(b).",
        "條款出自 CoreWeave 於 2026 年 3 月 30 日簽訂、3 月 31 日申報的貸款協議（DN-CW40）。"
        "本例貸款與文件均屬虛構。另假設代理行依第 2.03(b) 條同意較低金額，借款人於 6 月 4 日動支。"
        "依「DC Funding Conditions」定義末段，在適用範圍內，有書面驗收和測試證明可視為已符合 (b) 至 (d) 款。"
        "仍須另查所有權、保險及安裝等要求。部分條文內容未公開。\n\n"
        "假設未展延，按第 1.05 條及本例銀行營業日，7 月 4 日週六順延至 7 月 6 日週一。事後提交的主管證明涵蓋交貨、"
        "開始供電及供電合約，與動支時的測試證明有別。另一情境中，報告於 7 月 6 日送達，但到 8 日才得知。"
        "7 日檢視時，兩份檔案看來相同。60 天的期限適用於本筆貸款購置的機櫃序號。個別 GPU 序號另見第 5.22(b) 條。")),
    Plate("overlap", "experimental", ("research/commerce/net-benefit/README.md",
                                     "research/commerce/net-benefit/results.json",
                                     "research/commerce/net-benefit/study.py"), (
        "Keep every existing remedy. Of 1,000 adverse cases, 800 receive timely replies and 400 could benefit "
        "from an additional check. Only this check can still prompt a new intervention in time. Its fee displaces "
        "no other expense. The bars divide those same 400 cases two ways. Match the cases to the 250 the team "
        "already protects. The drawing uses the first row of the study, with no further limit on the pool.\n\n"
        "Each newly protected case is worth $100,000 after remedy costs. Divide by all 100,000 requests, including "
        "unanswered ones. Among 79,200 timely replies on legitimate files, assume 1% trigger a false alarm. "
        "Those 792 delays cost two days at $2,000 per day, or $31.68 per request. Add the $230 fee. "
        "A gain requires overlap of at most 138 cases. These are possible endpoints under the stated assumptions. "
        "No commercial return was measured.",
        "保留原有補救成果。1,000 件異常案件中，800 件及時取得回覆，其中 400 件可望靠新增查核補救。假設此時僅新增查核"
        "還來得及促成進一步補救，原有費用也無法省下。兩個長條把同一批 400 件分成兩種情境，須與原團隊已補救的 250 件逐案比對。"
        "圖中採研究表格第一列，未另設可補救總件數上限。\n\n"
        "每多補救一件，扣除補救成本後可保全 100,000 美元。分母為全部 100,000 筆查詢，包括未獲回覆者。"
        "79,200 件按時回覆的正常案件中，假設 1% 誤報。這 792 件各延誤兩天，每天損失 2,000 美元，"
        "平均每筆查詢損失 31.68 美元，另付 230 美元查詢費。重疊至多 138 件才有正效益。"
        "以上為假設條件下的兩個極端情境，尚未實測商業報酬。")),
    Plate("minimum", "experimental", ("research/commerce/record/minimum.md",
                                     "research/commerce/nv-downstream/sources.json",
                                     "wse/commerce/borrowing.py", "wse/commerce/borrowing_examples.py",
                                     "wse/commerce/draw.py"), (
        "This separate fictional request uses the same filed agreement as plate 17. Here the agent has not "
        "agreed to this $900,000 request. Assume a non-initial borrowing outside the top-up provision, $2 million in remaining "
        "commitments, no extra fees, premiums or expenses and no other counted costs. All amounts are USD. "
        "Cluster A alone has written acceptance. Apply the 90% purchase component only to A.\n\n"
        "The highest amount under that calculation falls $100,000 short of the ordinary request minimum. "
        "Any change to the amount needs its own timely request and evidence. A separate $900,000 remainder "
        "would fit exactly. Leave even one cent of a $900,000.01 remainder undrawn and that exception disappears. "
        "The graphic is schematic. These terms alone cannot establish actual availability or authority to borrow.",
        "本圖另設一筆虛構申請，採用第 17 圖的同一份公開協議。本例代理行未同意這筆 90 萬美元的申請。假設並非首次動支，也不適用追加動支條款。"
        "剩餘承諾額為 200 萬美元，沒有額外手續費、溢價、支出或其他計入成本。金額均為美元。"
        "只有叢集 A 取得書面驗收，故僅按 A 的採購價計算 90%。\n\n"
        "按此算法，最高金額仍比一般申請下限少 10 萬美元。更改金額須另備佐證並如期重新申請。若剩餘承諾額正好為 90 萬美元，"
        "申請全額即可符合這項例外。若剩餘 900,000.01 美元，少申請一美分就無法適用。圖中距離未按比例繪製。僅憑這些條款無法確認實際可貸額或動支權限。")),
    Plate("wiretime", "experimental", ("research/commerce/wire-test/README.md",
                                      "research/commerce/wire-test/notice.md",
                                      "research/commerce/wire-test/passages.json",
                                      "research/commerce/wire-test/lag.json",
                                      "wse/commerce/lender.py", "wse/commerce/lender_examples.py"), (
        "Read the first dial at 12:01 and the second one in hindsight. Both show one hour. "
        "The 13:10 report concerns the lender’s noon wire. Receipt by the Administrative Agent and credit "
        "to the borrower need separate evidence. The insurance objection triggers internal review. "
        "Verify the funding conditions, the authority to act and effective delivery of any written notice "
        "under the applicable terms. The lender, times and records are fictional. The clauses come from "
        "the same March 2026 CoreWeave agreement as plates 17 and 19 (DN-CW40).\n\n"
        "In a separate timing test, assume the wire is the first irreversible step. Among six precisely "
        "timed alerts, two reach the reviewer a minute before the wire. With zero whole minutes from review "
        "to effective receipt at the agent, both could arrive early. With one minute, both tie the wire "
        "and neither is strictly early. The exercise establishes no legal cutoff, successful intervention or savings.",
        "第一個錶盤顯示 12:01 當時的判斷，第二個錶盤是事後回看。兩者一圈都是 60 分鐘。13:10 的報告只涉及"
        "貸款人中午匯出的款項。行政代理行收款、借款人入帳仍須分別查證。保險反證觸發內部覆核，"
        "須核實撥款條件、行動權限，以及書面異議是否依適用條款有效送達。本例的貸款人、時點和文件均屬虛構。"
        "條款與第 17、19 圖同樣出自 CoreWeave 於 2026 年 3 月簽訂的協議（DN-CW40）。\n\n"
        "另設時間測試，假定匯款是第一個不可逆步驟。六筆有確切時間的警示中，兩筆在匯款前一分鐘送達覆核人員。"
        "若覆核、授權及有效送達代理行共耗時零個整分鐘，兩筆都可能提早送達。若耗時一分鐘，兩筆都只趕上匯款的"
        "同一分鐘，沒有一筆早於匯款。測試無法證實法律上的截止時點、成功攔阻或節省金額。")),
    Plate("userights", "experimental", ("research/commerce/record/service.md",
                                        "wse/commerce/service.py", "wse/commerce/service_examples.py",
                                        "research/commerce/device-bounds/README.md"), (
        "The 14 December review concerns a repeat order planned for 15 December. The earlier allocation "
        "is one slice of a shared pool. No observation concerns the equipment awaiting shipment. "
        "An operator and a reviewer report no outside service across the eight days. This allows idle "
        "time. The daily checks cover the reports, without requiring individual job logs.\n\n"
        "The same service evidence leaves three possible decisions. Without rights evidence, ask for "
        "the entitlement history. In A, operator and reviewer reports with separate declared sources "
        "support one customer’s exclusive rights throughout. In B, a reviewer reports an exception "
        "somewhere in the bracketed period. That challenges the promise even though the other right "
        "went unused. The bracket identifies neither a particular day nor a four-day duration. "
        "The contract owner must resolve the exception. No decision authorizes shipment.\n\n"
        "The separate device study uses a different two-day example. Even perfect identification of "
        "active users can miss an earlier unused right. An authorized custodian must verify the scope, "
        "sources and completeness of the history. The test does not measure any advantage over a "
        "reviewer with the same information.",
        "12 月 14 日覆核預計於 15 日承接的追加訂單。查核對象是先前自共用算力池分配的一份額度，"
        "不涉及尚未出貨的設備。營運商和覆核人員的報告均指出，八天內沒有向其他人提供服務。"
        "其間可能有閒置時段。逐日核對的是報告的涵蓋範圍，無須逐筆調閱運算工作紀錄。\n\n"
        "服務佐證相同，仍有三種處理方式。若欠缺權利佐證，先索取全期權利紀錄。甲案的營運商和覆核人員"
        "各自申報的來源沒有重疊，兩份佐證涵蓋八天，支持單一客戶全期專享。乙案的覆核人員指出，"
        "括號標示的期間內另有人持有使用權。這份額度即使未動用，也對專屬承諾構成疑義。"
        "括號無法表明是哪一天，也不表示權利持續四天。須由合約負責人釐清。兩案都不授權出貨。\n\n"
        "另有一項裝置研究採用不同的兩日案例。即使完全掌握實際使用者，先前未動用的權利仍可能被忽略。"
        "須由獲授權的保管人核實範圍、來源與紀錄完整性。測試未衡量相對於取得相同資訊的覆核人員有何優勢。")),
)


class Graph:
    """Live labels and mobile line breaks come from the corresponding Mermaid file."""
    def __init__(self, plate, code):
        self.plate, self.code = plate, code
        self.lang = CODES.index(code)
        self.slug = f"{plate.key}-{code}"
        self.source = (HERE / f"{self.slug}.mmd").read_text(encoding="utf-8")
        self.title = re.search(r"^ +accTitle: (.+)$", self.source, re.M)[1]
        self.summary = re.search(r"^ +accDescr: (.+)$", self.source, re.M)[1]
        self.nodes = {key: value.split("<br/>") for key, value in
                      re.findall(r'^ +(\w+)\["(.+)"\]$', self.source, re.M)}
        self.meta = {key: value.split("<br/>") for key, value in
                     re.findall(r"^ +%% (\w+): (.+)$", self.source, re.M)}
        self.edges = [re.sub(r"\|[^|]+\|", "", line.strip()) for line in self.source.splitlines()
                      if "-->" in line or "---" in line or ".->" in line]
        self.join = ("" if self.lang else " ").join
        title = self.join(self.meta["title"])
        if self.lang:
            title = re.sub(r"(?<=[一-鿿])(?=\d)", " ", title)
        if title != self.title:
            raise ValueError(f"Check the two title layouts in {self.slug}")


def catalog():
    result = []
    for plate in PLATES:
        en, zh = (Graph(plate, code) for code in CODES)
        if (en.edges != zh.edges or en.nodes.keys() != zh.nodes.keys() or en.meta.keys() != zh.meta.keys()):
            raise ValueError(f"Check the paired sources for {plate.key}")
        for path in plate.basis:
            if not (ROOT / path).is_file():
                raise ValueError(f"Missing source {path}")
        result.append({"id": plate.key, "status": plate.status, "basis": list(plate.basis),
                       **{g.code: {"title": g.title, "summary": g.summary} for g in (en, zh)}})
    return json.dumps(result, ensure_ascii=False, indent=2) + "\n"
