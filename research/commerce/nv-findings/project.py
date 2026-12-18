"""Reproduce supplementary dated claims from the later source review."""
from __future__ import annotations
from pathlib import Path
from urllib.parse import urljoin
import json,sys

HERE=Path(__file__).resolve().parent
AUDIT=HERE.parent/"replay-audit"

# Never use the earlier date printed on a later-published letter.
def material():
    sources={}
    for f in ("fleet","senate"):
        for r in json.loads((AUDIT/(f+".json")).read_bytes())["sources"]:
            for name,entry in ((r["id"],r),(r["id"]+"-letter",r.get("pdf"))):
                if entry:
                    sources[name]={k:entry[k] for k in ("url","sha256")}
                    sources[name].update(url=urljoin(r["url"],entry["url"]),issuer=r["issuer"],known=r["known"])
    for r in json.loads((HERE.parent/"precursor"/"sources.json").read_bytes())["sources"]:
        if r["id"] in ("PR-ALLEN","PR-EPOCH"):
            sources[r["id"]]={k:r[k] for k in ("url","sha256","issuer","known")}
    edgar = json.loads((HERE.parent/"edgar-clock"/"sources.json").read_bytes())["source"]
    for name,ref,issuer in (("EC-IN","staff","SEC staff"),("EC-OUT","c192","NVIDIA"),
                            ("EC-END","close","SEC staff"),("EC-DAY","idx13","SEC")):
        sources[name]=dict(known="2026-01-13",issuer=issuer,
                           **{k:edgar[ref][k] for k in ("url","sha256")})
    sources["EC-CASH"]=dict(issuer="NVIDIA",known="2025-03-07",
        url="https://www.sec.gov/Archives/edgar/data/1045810/000104581025000039/nvda-20250303.htm",
        sha256="1d49df677e8dcf94dc7ad3448f0bbcb9ad3743a6997d3f8d70b1ab6e949a048c")
    proxy = next(e for e in json.loads((HERE.parent/"nv-environment"/"ecosystem.json").read_bytes())
                 if e["id"]=="EN-008")
    sources["EC-PROXY"]=dict(issuer="NVIDIA",**{k:proxy[k] for k in ("known","url","sha256")})
    preexisting=json.loads((HERE.parent/"desk-counterevidence"/"sources.json").read_bytes())
    stamps={
        "nvgpu":"2022-08-21",
        "nvsm24":"2024-08-23",
        "nvdgxcloud":"2025-10-30",
        "nvaieguide":"2026-03-24",
        "dgxterms":"2026-12-09",
        "termss":"2026-12-14",
    }
    for r in preexisting["receipts"]:
        if r["key"] not in stamps:
            continue
        known=stamps[r["key"]]
        # Use the distribution date of the surviving copy where the printed
        # issue date is earlier. No date claims that somebody received it.
        if r["key"]!="nvgpu":
            assert known==r["httpLastModified"][:10]
        else:
            assert known in r["editionEvidence"]
        sources["DS-"+r["key"]]=dict(issuer="NVIDIA",known=known,
                                     **{k:r[k] for k in ("url","sha256")})
    return sources


def project():
    sources=material()
    a=[]
    def add(key,source,start,end,rel,ref,english,zh,limit,tc,root,period=None):
        v=sources[source]
        a.append({"id":f"FD-{key:03}","period":period or v["known"],"from":start,"to":end,
                  "relationship":rel,"status":"documented","en":english,"zh":zh,
                  "limit":limit,"limitZh":tc,"source":source,"locator":ref,"root":root,**v})

    add(1,"RA-A15","U.S. Senate","Commerce","request for review","Release, heading and opening. Paired with letter dated 15 April.",
        "A Senate release displays April 14 and cites reporting on a possible pause in plans for H20 controls.",
        "參議院新聞稿標示 4 月 14 日，提及 H20 管制計畫可能暫停的媒體報導。",
        "This paired reading uses the later letter date. A policy report cannot supersede a direct instruction.",
        "合併閱讀以較晚的信函日期為準。媒體報導不能取代直接指令。","H20-public-appeal","2025-04-14 to 2025-04-15")
    add(2,"RA-A15-letter","U.S. Senate","Commerce","request for review","Letter p. 1, opening and note 1. Signature p. 3.",
        "The letter dated April 15 asked for restrictions after reports of a pause. Check the issuer filing separately.",
        "4 月 15 日的信函因暫緩管制的報導而要求限制出口。須另查公司申報。",
        "A request supplies no license and establishes no knowledge of another party's private correspondence.",
        "請求不構成許可，也無法證明發函人知悉他方未公開的往來。","H20-public-appeal")
    add(3,"RA-B3","U.S. Senate","Commerce","opposition to possible H200 sales","Release heading and first substantive paragraph.",
        "A Senate release opposed possible H200 sales to China. The policy question warranted contingency planning.",
        "參議院新聞稿反對可能開放 H200 銷中。此政策議題可列入情境分析。",
        "Discussion alone cannot support a sale, demand forecast or authorized shipment.",
        "討論不足以支持銷售、需求預測或合法出貨。","H200-request")
    add(4,"RA-B3-letter","U.S. Senate","Commerce","policy request","Letter p. 1 opening, p. 3 signature block.",
        "In a letter dated December 3, two senators opposed the possibility raised by reports about sales of H200.",
        "兩位參議員在 12 月 3 日的信函中反對報導所提 H200 銷售的可能性。",
        "This is the letter behind the release. Neither item changes the rules.",
        "這是新聞稿所附信函，兩者都沒有變更規定。","H200-request")
    add(5,"RA-SF","U.S. Senate","NVIDIA","reaction to a reported decision","Heading, visible time and opening sentence.",
        "Senators on the Foreign Relations Committee reacted to a reported decision concerning H200 exports to China.",
        "參議院外交委員會議員回應有關 H200 對中國出口決定的消息。",
        "A political announcement does not confer a particular license. No precise time of posting is established.",
        "政治宣告不代表個案獲得許可。實際發布時間未明。","H200-political-announcement")
    add(6,"RA-B8","U.S. Senate","NVIDIA","reaction to a reported decision","Release heading and first substantive paragraph.",
        "A separate Senate statement described reports of plans to grant a request involving NVIDIA H200 sales to China.",
        "另一篇參議院聲明提及將批准輝達 H200 銷中申請的報導。",
        "The statements refer to one reported policy development. Seek the operative text and transaction conditions.",
        "這些聲明談的是同一項政策消息。須取得生效條文及個案條件。","H200-political-announcement")
    for n,k,locale in ((7,"RA-KR",("Korean","韓文")),(8,"RA-CN",("Chinese","中文"))):
        add(n,k,"NVIDIA","Fleet Intelligence","vendor scope",
            "NVIDIA Technical Blog, "+locale[0]+" revision. Paragraphs 4, 20, 23.",
            "The "+locale[0]+" article describes general availability for data center owners, operators and tenants. It lists Hopper monitoring, with attestation limited to Blackwell and Vera Rubin.",
            locale[1]+"版文章說明服務已開放給資料中心 GPU 擁有者、營運者及雲端租戶。可監測 Hopper，認證範圍僅限 Blackwell 與 Vera Rubin。",
            "Use the revision date. A vendor description cannot establish enrollment, identity, continuous custody or H20 coverage.",
            "以修訂日期為準。供應商說明無法證明設備已登錄、使用者身分、持續保管或 H20 適用性。","NV-FI-GA")
    add(9,"RA-B14","U.S. Senate","Commerce","records request","Release heading, opening and linked letter.",
        "A Senate release publicized a request for records concerning advanced AI chip licensing.",
        "參議院公開索取先進 AI 晶片出口許可相關紀錄的要求。",
        "The public posting does not establish that records were produced or conditions breached.",
        "公開請求無法證明對方已提供文件，也不代表有違規情事。","senate-records")
    add(10,"RA-B14-letter","U.S. Senate","Commerce","records request","Letter pp. 1–2, due date and items 1–4.",
        "The letter dated December 10 asked by December 14 for licenses, exceptions, individual notices and selected end-use checks. Its release falls on the stated deadline.",
        "12 月 10 日的信函要求於 12 月 14 日前提供許可、例外、個別通知及部分最終用途查核文件。公開日就是所列期限。",
        "The date on a letter supplies no four-day public lead. The response and its adequacy remain unknown.",
        "信函日期沒有給公眾提前四天的資訊。無法得知答覆內容或其充分性。","senate-records","2026-12-10 to 2026-12-14")
    add(11,"PR-ALLEN","CSIS","NVIDIA","published analyst discussion",
        "Gregory C. Allen, December 2024 report, p. 12. H20 discussion and link to Epoch AI. PDF modification and versioned server stamp on December 12.",
        "A CSIS analyst discussed a possible future prohibition on H20 exports to China while describing continued sales as permissible under the rules he reviewed.",
        "戰略暨國際研究中心分析師討論日後可能禁止 H20 出口至中國，同時認為按他檢視的規定仍可銷售。",
        "The analyst attributes a recommendation to another author. Treat this as a signal to test exposure. It supplies no official proposal, authority or evidence of a specific order.",
        "分析師將建議歸於另一位作者。可據此檢視曝險，仍無法證明官方已提案、已有許可或存在特定訂單。","H20-Epoch-CSIS","2024-12-12")
    add(12,"PR-EPOCH","Epoch AI","NVIDIA","publication date sensitivity",
        "Ege Erdil, Gradient Updates, December 6, 2024. HTML paragraphs 23–24 and 28, counted from one. Revision history unknown.",
        "The newsletter dated December 6, 2024 considers continued H20 exports and a chance of later restrictions. The author declines to predict confidently.",
        "標示 2024 年 12 月 6 日的電子報同時討論 H20 可繼續出口及日後受限的可能性。作者明言難以確切預測。",
        "Revision history is unknown. Use the displayed date only for sensitivity and admit this wording on the retrieval day. No clear call for a ban was located in these passages.",
        "無法核實修訂歷程。頁面日期僅供敏感度分析，現有文字以查閱日納入。所引段落未見明確呼籲禁止出口。","H20-Epoch-CSIS","2024-12-06")
    add(13,"EC-CASH","NVIDIA","NVIDIA","cash compensation plan",
        "Form 8-K, 7 March 2025, Item 5.02, Fiscal 2026 Variable Cash Compensation Plan.",
        "The compensation committee adopted the fiscal 2026 cash plan and set performance goals on March 3.",
        "薪酬委員會於 3 月 3 日通過 2026 會計年度現金獎酬計畫並訂定績效目標。",
        "The summary identifies no product-specific condition or actual target amount.",
        "這份摘要沒有列出個別產品的附帶條件或實際目標金額。","NV-CASH-MARCH","2025-03-03")
    add(14,"EC-IN","SEC staff","NVIDIA","comment on financial reporting",
        "22 July 2025 letter, p. 1, question 1. File 000-23985.",
        "SEC staff asked about the treatment of the H20 charge in supplemental measures and the possibility of other sales or uses.",
        "美國證券交易委員會人員詢問補充性財務指標如何處理 H20 費用，以及其他銷售或用途的可能性。",
        "This question concerns financial disclosure. The letter became public on the indexed dissemination day.",
        "問題針對財務揭露。此處以公開發布索引日期納入信函。","SEC-COMMENTS-2025","2025-07-22")
    add(15,"EC-OUT","NVIDIA","U.S. government","reported notice of manufacturing plans",
        "31 July 2025 CORRESP, response to comment 1, paragraph beginning ‘The U.S. government’.",
        "NVIDIA says it notified the US government of H20 manufacturing and shipment plans in October 2023 and procured substantial material for orders received from China.",
        "NVIDIA 稱，2023 年 10 月已向美國政府告知製造及出貨 H20 的計畫，並為收到的中國客戶訂單採購大量材料。",
        "No day in October, contents, acknowledgment, approval, specific order or change right is supplied.",
        "未列 10 月確切日期、通知原文、回覆、核准、特定訂單或調整權。","SEC-COMMENTS-2025","2025-07-31")
    add(16,"EC-OUT","NVIDIA","SEC staff","statement about the addressable market",
        "31 July 2025 CORRESP, response to comment 1, discussion of Hopper and Blackwell.",
        "Responding to a question on non-GAAP measures, NVIDIA described no market outside China for H20 and minimal alternative use.",
        "回覆非一般公認會計原則指標的提問時，NVIDIA 表示 H20 在中國以外沒有市場，其他用途也極有限。",
        "Compare the later published Q2 revenue. Ask which units and which dates underlie each statement before estimating a recovery.",
        "應對照其後公布的第二季營收，先釐清各自涉及哪些產品及日期，再估算可回收價值。","SEC-COMMENTS-2025","2025-07-31")
    add(17,"EC-END","SEC staff","NVIDIA","completion of filing review",
        "10 September 2025, p. 1. Subject names the FY2025 10-K. File 000-23985.",
        "Staff closed its review and reminded the company that management remained responsible for its disclosures.",
        "審查人員通知審閱完畢，並重申管理階層仍應對公司揭露負責。",
        "The letter gives no separate conclusion on the H20 answer, export authority or individual accounting treatment.",
        "信函沒有就 H20 回覆、出口權限或個別會計處理另作結論。","SEC-COMMENTS-2025","2025-09-10")
    add(18,"EC-DAY","SEC","Public record","dissemination",
        "Daily Index of EDGAR Dissemination Feed for January 13, 2026, lines 72–74.",
        "The daily feed lists the July request and response and September closure together.",
        "當日索引一併列出 7 月詢問、回覆及 9 月結案信函。",
        "The recorded filing date is different from public dissemination. No exact first reading time is inferred.",
        "文件所載申報日與公開發布日不同。無法推定首次閱讀的確切時刻。","SEC-COMMENTS-2025")
    add(19,"EC-PROXY","NVIDIA","NVIDIA","contingent compensation targets",
        "2026 DEF 14A, pp. 40, 44, Performance Metrics and Goals. March setting and April trigger.",
        "NVIDIA says its committee specified an H20 contingency in March 2025. Controls in the first fiscal half triggered lower stretch goals for revenue and adjusted operating income.",
        "NVIDIA 表示薪酬委員會於 2025 年 3 月預設 H20 條件。上半會計年度的新管制觸發營收與調整後營業利益挑戰目標下調。",
        "Retrospective evidence of planning at committee level. It establishes neither a cancellation clause nor knowledge by every sales desk.",
        "這是事後披露的委員會規劃紀錄。無法證明可取消訂單，也不能推定各業務單位當時均已知情。","NV-PROXY-2026","2025-03 to 2025-04")
    add(20,"EC-PROXY","NVIDIA","NVIDIA","performance against original targets",
        "2026 DEF 14A, pp. 44–45, Performance Goals and Performance Achievement, and p. 48 reconciliation.",
        "FY2026 revenue of $215.9bn and proxy-defined non-GAAP operating income of $137.3bn exceeded both original and adjusted stretch levels.",
        "2026 會計年度營收 2,159 億美元，依委託書定義的非一般公認會計原則營業利益為 1,373 億美元。兩者都高於原定及調整後的挑戰目標。",
        "Hold actual results fixed. The ceilings were reached either way. Behavior, service conditions and losses avoided are separate questions.",
        "若固定實績不變，兩套目標均達獎酬上限。行為改變、服務條件與減少多少損失須分開研究。","NV-PROXY-2026","FY2026")
    add(21,"DS-nvgpu","NVIDIA","Cluster operators","allocation evidence",
        "NVIDIA technical article, section on per-pod GPU metrics. Dated 4 November 2020. Publisher revision 21 August 2022.",
        "The article describes linking a GPU device to a workload in a Kubernetes cluster by device identifier, pod and namespace.",
        "輝達說明，Kubernetes 叢集可透過裝置識別碼、Pod 與命名空間，將 GPU 連結至工作負載。",
        "An operator might have a record. This example identifies no economic beneficiary, physical site or actual deployment.",
        "營運方可能留有紀錄。範例無法認定經濟受益人、實體地點或實際部署情況。","NV-DEVICE","2020-11-04")
    add(22,"DS-nvsm24","NVIDIA","DGX operators","optional support case",
        "NVIDIA System Management User Guide 24.03, 23 August 2024, printed pp. 1, 13, 32 and 73–76.",
        "The guide describes local inventory and an optional critical alert that can create a support case with the DGX system serial.",
        "指南說明本機設備清冊及選用的重大警示功能。啟用後可用 DGX 系統序號建立支援案件。",
        "Call Home is off by default. A system identifier need not identify an individual GPU, tenant, operating site or user.",
        "Call Home 預設關閉。系統識別碼未必能識別單一 GPU、租戶、營運場址或使用者。","NV-SYSTEM")
    add(23,"DS-nvdgxcloud","NVIDIA","DGX Cloud operators","job evidence",
        "NVIDIA DGX Cloud Slurm Cluster User Guide, User Portal and job details. May 19 edition, October 30 archive stamp.",
        "The cluster guide illustrates job details visible to a portal user.",
        "叢集指南示範入口網站使用者可查看的作業明細。",
        "Neither the displayed example nor its timestamps identify a real customer. No general right of inspection follows.",
        "範例和時間戳記均不能識別真實客戶，也未賦予一般查閱權。","NV-CLOUD-JOB","2025-05-19")
    add(24,"DS-nvaieguide","NVIDIA","Administrators","subscription activation",
        "AI Enterprise Quick Start Guide 4.3, printed pp. 1–2. October 2024 issue, later archive stamp.",
        "A bundled H100 PCIe entitlement can reach an administrator through an order confirmation and requires activation.",
        "H100 PCIe 隨附的軟體使用權可經訂單確認信轉交管理員，須另行啟用。",
        "An account contact cannot identify the ultimate hardware user. The surviving archive may postdate the capability.",
        "帳號聯絡人無法確定硬體最終使用者。現存檔案日期可能晚於功能上線日。","NV-ENTITLE","2024-10")
    add(25,"DS-dgxterms","NVIDIA","DGX operators","deemed installation",
        "Services for DGX Products, section D and Note 1. 24 October 2023 terms, later archive stamp.",
        "Under the stated conditions unredeemed installation services can count as complete after six months. Replacement can precede a return.",
        "依條款所列條件，未使用的安裝服務在六個月後可視為完成。換貨也可能早於退回原設備。",
        "Check actual service and carrier records. Completion alone cannot prove installation. Two outstanding serials need reconciliation.",
        "須查實際維修與運送紀錄。服務結案無法證明已安裝，同時列有兩筆序號須查明原因。","NV-DGX-TERMS","2023-10-24")
    add(26,"DS-termss","NVIDIA","Support customers","inventory audit",
        "Enterprise Solution Support, Upgrade and True-Up Process, Trade Compliance. June 2025 release, September 2025 publisher update, later distribution stamp.",
        "Covered customers can have an initial inventory review and mandatory annual reconciliation under the service terms.",
        "適用此服務條款的客戶可進行初次清冊覆核，並須每年核對。",
        "A support audit is conditional on coverage and purpose. It identifies no particular H20 file, deployment, tenant or end use.",
        "支援服務查核受保障範圍及目的限制，不能據此確認個別 H20 案件、部署、租戶或最終用途。","NV-SUPPORT-TERMS","2025-09-03")
    return a


if __name__=="__main__":
    assert sys.argv[1:] in (["--first"],[])
    for key,data in (("sources",material()),("ecosystem",project())):
        v=json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
        p=HERE/(key+".json")
        if sys.argv[1:]:
            p.open("x").write(v)
        elif v!=p.read_text():
            raise ValueError("projection drift "+key)
    print("Dated supplements",len(project()),"source addresses",len({r["url"] for r in project()}))
