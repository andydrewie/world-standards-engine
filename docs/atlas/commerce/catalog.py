"""Build the private commerce index from both editable Mermaid editions."""
from dataclasses import dataclass
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODES = ("en", "zh")
TAGS = {"implemented": ("Implemented", "已實作"), "experimental": ("Experimental", "實驗模型")}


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
