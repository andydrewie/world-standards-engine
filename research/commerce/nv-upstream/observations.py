"""Project the upstream events for the common dated evidence map."""
from __future__ import annotations

from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
NV = "NVIDIA"
TS = "TSMC"
SK = "SK hynix"
SS = "Samsung Electronics"


def make(sources, series):
    rows = []

    def event(key, source, target, relation, en, zh, limit, limit_zh, *, status="documented"):
        record = sources[key]
        rows.append({
            "from": source, "to": target, "relationship": relation, "status": status,
            "en": en, "zh": zh, "limit": limit, "limitZh": limit_zh, "source": key,
            **{k: record[k] for k in ("known", "period", "issuer", "url", "locator", "sha256", "root")},
        })

    for f in series["manufacturing"]:
        key = f["source"]
        fy = f["year"]
        for company in (TS, SS):
            event(key, NV, company, "foundry",
                  f"NVIDIA FY{fy} names {company} as a foundry used for semiconductor wafers.",
                  f"NVIDIA 在 {fy} 財年列出晶圓代工供應商 {company}。",
                  "The filing does not allocate a chip design, fab, order or wafer lot to this supplier.",
                  "此處無法判定特定晶片、晶圓廠、訂單或晶圓批次。")
        for company in ("Micron", SK, f["samsungMemory"]):
            event(key, NV, company, "memory", f"NVIDIA FY{fy} names {company} among memory sources.",
                  f"NVIDIA 在 {fy} 財年列出記憶體供應商 {company}。",
                  "Memory class, exact device, volume and eventual customer are unresolved.",
                  "無法確認記憶體種類、產品、數量或最終客戶。")
        if "cowos" in f["reportedInManufacturing"]:
            event(key, NV, NV, "packaging", f"NVIDIA FY{fy} reports using CoWoS technology for packaging.",
                  f"NVIDIA 在 {fy} 財年披露採用 CoWoS 封裝技術。",
                  "The statement does not allocate a CoWoS variant, site or customer-specific capacity.",
                  "無法確認特定封裝版本、作業地點或專屬產能。")
    for name in ("Amkor", "SPIL", "King Yuan Electronics"):
        event("nv23", NV, name, "packaging",
              f"NVIDIA includes {name} among firms engaged collectively for assembly, testing and packaging.",
              f"NVIDIA 披露參與組裝、測試及封裝的業者包括 {name}。",
              "The list does not assign every step or product to each firm. Later abbreviated lists cannot date an exit.",
              "名單無法逐一分配工序與產品，後來的簡表亦無法確定合作終止日。")
    for name in ("Ibiden", "Kinsus Interconnect Technology", "Unimicron Technology"):
        event("nv23", NV, name, "substrates", f"NVIDIA states that it purchases substrates from {name}.",
              f"NVIDIA 披露向 {name} 採購基板。", "No model, order, quantity or ongoing exclusivity established.",
              "無法確定型號、訂單、數量或獨家供應關係。")
    for name in ("Advantest America", "Chroma ATE"):
        event("nv23", NV, name, "test equipment",
              f"NVIDIA names {name} as a source of equipment for incoming quality assurance and configuration.",
              f"NVIDIA 披露進貨品保與設定所用測試設備供應商包括 {name}。",
              "Equipment supply does not identify a tested chip or a test result.",
              "設備供應關係無法判斷受測晶片或測試結果。")
    event("nv22", NV, NV, "procurement", "NVIDIA reports some manufacturing lead times of twelve months or longer and non-cancellable inventory orders.",
          "NVIDIA 披露部分生產前置時間達十二個月以上，並已下達不可撤銷的庫存訂單。",
          "The lead time and cancellation terms for a particular order remain unknown.", "無法確定某一筆訂單的前置時間或取消條款。")
    event("nv23", NV, NV, "consignment", "NVIDIA reports often consigning key components, including GPUs and memory, to contract manufacturers.",
          "NVIDIA 說明經常將 GPU、記憶體等重要零組件交由代工廠加工。",
          "A physical handoff alone cannot establish sale, final delivery, title transfer or end use.", "實物移交本身不足以證明買賣、最終交付、所有權移轉或用途。")
    event("nv25", NV, NV, "procurement", "NVIDIA describes extended lead times, premiums, deposits and long-term capacity commitments.",
          "NVIDIA 披露長交期、溢價、訂金與長期產能承諾。",
          "No H20-specific purchase ledger, deadline or unavoidable amount is disclosed in this passage.", "該段未提供 H20 專屬採購明細、截止日或不可避免的金額。")

    for f in series["wafer"]:
        key = f["source"]
        y = f["year"]
        if f["namedInParagraph"]:
            event(key, TS, NV, "customer", f"TSMC lists NVIDIA among customers in its {y} Form 20-F.",
                  f"台積公司在 {y} 年度 20-F 將 NVIDIA 列為客戶之一。",
                  "No sales share, buyer subsidiary, allocation or individual contract is identified.",
                  "未指明銷售占比、簽約子公司、產能分配或個別合約。")
        else:
            event(key, TS, TS, "customer disclosure",
                  "The comparable FY2025 customer paragraph describes customer types without naming NVIDIA.",
                  "2025 年度同一段落說明客戶類型，未列 NVIDIA 名稱。",
                  "No termination or decline follows from a shorter list. Scope is this paragraph only.",
                  "僅限該段，名單較短不能證明合作終止或減少。", status="unknown")
        qual = "over" if f["capacityRelation"] == "above" else "about"
        qzh = "超過" if qual == "over" else "約"
        capacity = f["capacityK"] // 1000
        shipped = f["shippedK"]
        capex = f["capexNtdM"]
        event(key, TS, TS, "capacity",
              f"{y} annual capacity {qual} {capacity} million 12-inch equivalent wafers. Shipments {shipped:,} thousand. Capex NT$ {capex:,} million.",
              f"{y} 年十二吋約當晶圓年產能{qzh} {capacity*100} 萬片，出貨 {shipped:,} 千片，資本支出新臺幣 {capex:,} 百萬元。",
              "Company totals. Shipments divided by a rounded capacity figure cannot establish utilization or any customer's share.",
              "公司整體資料。以出貨量除以概略產能，不能確定稼動率或任何客戶的占比。")
    for f in series["minerals"]:
        y, n, c = f["year"], f["upTo"], f["compliant"]
        event(f["source"], NV, NV, "minerals diligence",
              f"CY{y} report names up to {n} processing facilities, of which {c} were RMAP compliant as of {f['asOf']}.",
              f"{y} 年度報告說明加工設施最多 {n} 家，至 {f['asOf']} 有 {c} 家經 RMAP 驗證合規。",
              "The report cannot determine all necessary mineral origins. Audit status does not trace finished accelerators.",
              "無法確定所有相關礦物來源，稽核狀態亦無法追蹤成品加速器。")
    for key, record in sources.items():
        if record["kind"] != "report":
            continue
        label = "FY" + record["period"][-2:]
        rate, two = record["reviewedInYear"], record["reviewedInTwo"]
        event(key, NV, NV, "supplier auditing",
              f"NVIDIA reports VAP audit review of {rate}% of strategic suppliers in {label}, with {two}% coverage over two years.",
              f"NVIDIA 表示 {label} 已檢視 {rate}% 策略供應商的 VAP 稽核，兩年涵蓋率為 {two}%。",
              "First issue date unresolved. Observation date used. Supplier coverage provides no end-use assurance.",
              "初次發布日期未確認，採查閱日期。供應商稽核不證明終端用途。")
    for record in series["drivers"][:3]:
        code = record["version"]
        if record["subdeviceIds"]:
            event(record["source"], NV, NV, "driver support",
                  f"NVIDIA’s {code} driver appendix names H20 twice. The vendor package contains the identical appendix.",
                  f"NVIDIA 的 {code} 版驅動程式附錄兩度列出 H20，封裝檔內附錄與網頁位元組一致。",
                  "Reconstructed release date. Evidence of a technical name only. No launch, shipment, customer or license finding.",
                  "依版本紀錄重建日期。技術名稱無法證明上市、出貨、客戶或許可狀態。")
        else:
            event(record["source"], NV, NV, "driver support",
                  f"The sampled {code} driver appendix has no exact H20 token.", f"抽查的 {code} 版驅動程式附錄未見完整的 H20 名稱。",
                  "This file alone cannot date the product or prove lack of support elsewhere.", "僅限該檔案，無法確定產品日期或排除其他版本支援。", status="unknown")

    event("ss-gddr", SS, NV, "memory", "Samsung reports 16 Gb GDDR6 in NVIDIA Turing-based Quadro RTX GPUs.",
          "三星披露其 16 Gb GDDR6 用於 NVIDIA Turing 架構 Quadro RTX GPU。", "Specific graphics family. No inference to Hopper, HBM or H20.", "限定該繪圖系列，無法推及 Hopper、HBM 或 H20。")
    event("nv-h100", NV, TS, "architecture", "NVIDIA describes H100 as using a TSMC 4N process and HBM3.",
          "NVIDIA 說明 H100 採用台積公司 4N 製程與 HBM3。", "No HBM vendor or H20 configuration is established.", "無法確認記憶體供應商或 H20 配置。")
    event("nv-cu", NV, "ASML", "lithography", "NVIDIA reports work with ASML on GPU acceleration and cuLitho.",
          "NVIDIA 表示正與 ASML 合作開發 GPU 加速與 cuLitho 技術。", "Collaboration alone gives no evidence of a tool sale to NVIDIA.", "合作關係本身無法證明向 NVIDIA 銷售設備。")
    event("sk-3esamp", SK, NV, "memory development", "SK hynix reports HBM3E development and quotes NVIDIA on continued collaboration.",
          "SK 海力士公布 HBM3E 開發成果並引述 NVIDIA 對持續合作的看法。", "A development statement cannot identify the recipient of a particular sample or order.", "開發聲明無法確認特定樣品或訂單的收受人。")
    event("nv-h200", NV, NV, "architecture", "NVIDIA announces the H200 with 141 GB of memory and HBM3e.",
          "NVIDIA 發表配備 141 GB 記憶體及 HBM3e 的 H200。", "H200 and H20 have distinct designations. The statement establishes no H20 bill of materials.",
          "H200 與 H20 名稱不同，無法據此建立 H20 物料清單。")
    event("mu-hbm2", "Micron", NV, "memory", "Micron reports HBM3E volume production and says 24 GB 8H HBM3E will be part of H200 GPUs.",
          "美光宣布量產 HBM3E，表示 24 GB 八層 HBM3E 將用於 H200 GPU。",
          "Forward-looking integration statement for H200. No proof of a specific shipment, exclusivity or any H20 order.", "指向未來的 H200 整合，無法證明特定出貨、獨家供應或任何 H20 訂單。")
    event("ss-hbm", SS, SS, "memory development", "Samsung reports development of a 36 GB 12-layer HBM3E product.",
          "三星宣布開發 36 GB 十二層 HBM3E 產品。", "No NVIDIA purchase established by this announcement.", "這篇公告無法證明 NVIDIA 採購。")
    event("nv-b", NV, TS, "architecture", "NVIDIA describes Blackwell GPUs built on a custom TSMC 4NP process with two GPU dies.",
          "NVIDIA 說明 Blackwell GPU 採用台積公司客製 4NP 製程與兩顆 GPU 裸晶。", "Architecture alone gives no yield, package allocation, site or shipping route.", "架構資訊不提供良率、封裝分配、廠址或出貨路線。")
    event("nv-cu2", TS, NV, "lithography", "NVIDIA reports TSMC moving its cuLitho platform into production.",
          "NVIDIA 表示台積公司開始將 cuLitho 平台導入生產。", "A software adoption claim cannot trace a particular NVIDIA wafer.", "軟體導入資訊無法追蹤特定 NVIDIA 晶圓。")
    event("sk-gtc", SK, SK, "memory development", "SK hynix describes HBM3E mass production and its display of 12-layer HBM3E at GTC.",
          "SK 海力士說明 HBM3E 量產進展，並在 GTC 展出十二層 HBM3E。",
          "An exhibit at NVIDIA’s conference proves neither a purchase nor mass production of the displayed variant.", "參展無法證明採購或該展示版本已量產。")
    event("sk-ts24", SK, TS, "memory and packaging", "SK hynix announces an MOU with TSMC on HBM4 development, including the base die and advanced packaging.",
          "SK 海力士宣布與台積公司簽署 HBM4 開發合作備忘錄，範圍包含基底晶片與先進封裝。",
          "No named NVIDIA order. Shared manufacturing dependencies require separate proof by generation.", "未指明 NVIDIA 訂單，應逐代確認共同製造依賴。")
    event("ts-call24q2", TS, TS, "packaging capacity", "TSMC management explains that CoWoS growth spans several variants with some shared and some different tools.",
          "台積公司管理層說明 CoWoS 產能成長包含多種版本，部分設備共用，部分有別。",
          "Aggregate growth cannot establish substitute capacity for a specific package.", "整體擴產無法證明特定封裝可獲替代產能。")
    event("ts-call24q4", TS, TS, "packaging capacity", "TSMC management describes tight CoWoS capacity on the fourth-quarter call.",
          "台積公司於第四季法說會說明 CoWoS 產能緊張。",
          "An industry bottleneck gives no customer allocation or order deadline.", "產能瓶頸無法確定個別客戶配額或訂單期限。")
    event("ts-call25q1", TS, TS, "packaging capacity", "TSMC management says it is working to double CoWoS capacity in 2025.",
          "台積公司管理層表示正力求於 2025 年將 CoWoS 產能提高一倍。",
          "A target, disclosed after the April 9 notice. No realized output established.", "目標於 4 月 9 日通知後揭露，無法證明實際產量。")
    event("ts-pr", TS, NV, "customer", "TSMC names NVIDIA as a customer in its US expansion announcement.",
          "台積公司在美國擴廠公告中列出 NVIDIA 為客戶。", "No named product, order, sales share or shipment in that statement.", "該段未指明產品、訂單、銷售占比或出貨。")
    event("mu24", "Micron", "Micron", "memory", "Micron reports HBM3E 8-high 24 GB volume production and shipments of 12-high units for qualification.",
          "美光披露八層 24 GB HBM3E 量產，另有十二層產品出貨供驗證。", "Qualification shipments cannot be counted as customer production acceptance.", "送驗數量不能當作客戶量產驗收量。")
    event("mu25", "Micron", "Micron", "capacity", "Micron reports HBM needs more wafers and cleanroom space per bit than conventional DRAM at the same node.",
          "美光指出相同製程節點下，每位元 HBM 所需晶圓與無塵室空間高於傳統 DRAM。", "No universal conversion ratio or allocation to NVIDIA established.", "未提供通用換算比例或 NVIDIA 配額。")
    event("mu26", "Micron", "Micron", "memory", "Micron says 12-high HBM3E dominated FY26 HBM shipments and HBM4 36 GB 12-high entered volume production.",
          "美光表示 2026 財年 HBM 出貨以十二層 HBM3E 為主，十二層 36 GB HBM4 亦已量產。", "The cited report does not allocate those shipments to a named buyer.", "該段未將出貨分配給特定買方。")
    event("am24", "Amkor", "Amkor", "facility", "Amkor reports buying Arizona land and expecting construction to start in the second half of 2025.",
          "艾克爾披露取得亞利桑那州土地，預期 2025 年下半年動工。", "Land acquisition does not establish a qualified operating facility.", "取得土地不等於已具備合格運轉廠房。")
    event("nv-az", NV, TS, "foundry", "NVIDIA says Blackwell production has started at TSMC plants in Phoenix.",
          "NVIDIA 表示台積公司鳳凰城廠已開始生產 Blackwell。", "Production start does not establish volume, package location or H20 production.", "開始生產無法證明產量、封裝地點或 H20 生產。")
    for name in ("Amkor", "SPIL"):
        event("nv-az", NV, name, "packaging", f"NVIDIA names {name} as a partner for packaging and testing operations in Arizona.",
              f"NVIDIA 列出 {name} 為亞利桑那州封裝與測試合作夥伴。",
              "An announced partnership cannot date commercial operation or locate a 2025 unit.", "宣布合作無法確定商轉日期或某顆 2025 年晶片的所在地。")
    event("nv-az2", NV, TS, "foundry", "NVIDIA describes its first US Blackwell wafer celebration and reports reaching volume production.",
          "NVIDIA 說明美國首片 Blackwell 晶圓慶祝活動，並表示已達量產階段。",
          "The October 2025 article was revised in June 2026. No specific unit or downstream route is established.",
          "原文日期為 2025 年 10 月，於 2026 年 6 月修訂。無法辨識個別產品或下游路線。")
    event("am25", "Amkor", "Amkor", "facility", "Amkor reports construction of Arizona phase one began in 2025 and expects manufacturing in the first half of 2028.",
          "艾克爾表示亞利桑那州第一期工程於 2025 年動工，預期 2028 年上半年開始生產。",
          "Forecast for this site only. No customer allocation or proof of operation.", "僅為該廠預測，無法證明已投產或供應特定客戶。")
    event("ase25", "ASE Technology Holding", "SPIL", "ownership", "ASE Technology Holding reports SPIL became wholly owned in the 2018 share exchange.",
          "日月光投控披露矽品於 2018 年股份轉換後成為全資子公司。", "Ownership cannot assign the subsidiary’s role to its parent or locate an individual order.", "持股無法將子公司職責移轉給母公司，亦無法定位個別訂單。")

    event("nv-ss", NV, SS, "memory", "NVIDIA describes an HBM3E and HBM4 supply collaboration with Samsung.",
          "NVIDIA 描述與三星就 HBM3E 和 HBM4 的供應合作。",
          "This later announcement gives no earlier H20 allocation or quantities.", "事後公告無法證明先前 H20 的配額或數量。")
    event("ss-nv", SS, NV, "memory development", "Samsung describes joint HBM4 work with NVIDIA.",
          "三星說明與 NVIDIA 的 HBM4 合作。",
          "Same announcement family as NVIDIA’s statement, with no order-level confirmation.", "與 NVIDIA 聲明出於同一次合作公告，無法確認個別訂單。")
    event("ss-gtc", SS, NV, "memory", "Samsung describes its HBM4 in mass production and designed for NVIDIA Vera Rubin.",
          "三星表示已量產為 NVIDIA Vera Rubin 設計的 HBM4。", "Design target alone cannot verify integration or a delivered unit.", "設計目標無法證明已完成整合或交付。")
    event("nv-ts", TS, NV, "fab software", "NVIDIA describes TSMC applying H200 GPU computing in production planning.",
          "NVIDIA 說明台積公司將 H200 GPU 運算應用於生產規劃。",
          "The role here is user of computing technology. H200 is distinct from H20.", "此處為運算技術使用者角色，H200 與 H20 有別。")
    event("nv-sk", NV, SK, "memory development", "NVIDIA describes multiyear memory co-development and supply collaboration with SK hynix.",
          "NVIDIA 宣布與 SK 海力士展開多年記憶體共同開發與供應合作。",
          "Forward plans do not reveal quantities, delivery dates or prices by generation.", "前瞻計畫未提供各代產品的數量、交貨日或價格。")
    event("sk-my", SK, NV, "memory development", "SK hynix publishes the multiyear memory partnership with NVIDIA.",
          "SK 海力士公布與 NVIDIA 的多年記憶體合作。",
          "Same announcement, later Seoul dateline used. No second independent order confirmation.", "同一合作公告，採較晚的首爾日期，未提供第二份獨立訂單佐證。")
    event("sk-26", SK, NV, "memory development", "SK hynix reports plans for HBM4 in a Vera Rubin deployment and letters of intent at group level.",
          "SK 海力士說明 Vera Rubin 部署採用 HBM4 的計畫及集團層級意向書。",
          "Planned infrastructure and memory supply are different scopes. No booked amount attributed to the supplier.",
          "規劃中的基礎建設與記憶體供應範圍不同，無法將特定金額列為供應商已接訂單。")
    event("asml25", "ASML", TS, "supplier award", "ASML reports TSMC recognition for green manufacturing in November 2025.",
          "ASML 披露於 2025 年 11 月獲台積公司綠色製造獎項。",
          "Recognition cannot link a particular machine to a wafer lot or GPU.", "獲獎無法將特定設備連結到某批晶圓或 GPU。")
    for name in ("ASML", "Applied Materials"):
        event("ts-award", TS, name, "supplier award", f"TSMC lists {name} for technology and production support in its 2026 awards.",
              f"台積公司 2026 年供應商獎項列出 {name} 的技術及生產支援。",
              "No named machine, production line or ultimate customer is established.", "未確定特定設備、產線或最終客戶。")
    event("sk-first", SK, SK, "memory development",
          "SK hynix reports exhibiting HBM3 at NVIDIA GTC in March 2022.",
          "SK 海力士表示於 2022 年 3 月的 NVIDIA GTC 展出 HBM3。",
          "Exhibiting a product does not identify a buyer, qualification decision or production order.",
          "展出產品無法確認買方、驗證結果或量產訂單。")
    event("sk-h100", SK, NV, "memory",
          "SK hynix reports NVIDIA completed HBM3 sample evaluation and describes plans to supply HBM3 for H100.",
          "SK 海力士表示 NVIDIA 已完成 HBM3 樣品評估，並說明供應 H100 所需 HBM3 的計畫。",
          "NVIDIA systems were expected to ship from Q3 2022. No specific shipment, quantity or H20 allocation established.",
          "當時預期 NVIDIA 系統自 2022 年第三季起出貨。無法確認個別出貨、數量或 H20 配額。")
    # Use original datelines only to allocate stable identifiers.
    rows.sort(key=lambda x: (sources[x["source"]].get("dateline", x["known"]),
                             x["source"], x["to"], x["relationship"]))
    # Stable identifiers for the original extract. Insert later research by date,
    # without renumbering the previous observations.
    extra = {"sk-first":100, "sk-h100":101, "nv-r21":102, "nv-r22":103, "nv-r23":104, "nv-r24":105}
    ids = iter(range(1,100))
    numbered = []
    for row in rows:
        key = row["source"]
        number = extra[key] if key in extra else next(ids)
        numbered.append({"id": f"UP-{number:03d}", **row})
    return sorted(numbered, key=lambda x: (x["known"], x["source"], x["to"], x["relationship"]))


if __name__ == "__main__":
    docs = json.loads((HERE / "sources.json").read_bytes())["sources"]
    numbers = json.loads((HERE / "series.json").read_bytes())
    print(json.dumps(make(docs, numbers), indent=2, ensure_ascii=False))
