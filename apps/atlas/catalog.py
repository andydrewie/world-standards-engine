"""One reading order and one set of claims for GitHub and the website."""
from dataclasses import dataclass

GROUPS = [
    ("Implemented", "已實作", "Working reviews and their limits", "可執行的審查及其限制"),
    ("Experimental", "實驗模型", "Controlled comparisons and illustrative cases", "控制變因比較與示例"),
    ("Research hypothesis", "研究假說", "Proposals that still need evidence", "仍須驗證的構想"),
]


@dataclass(frozen=True)
class Plate:
    key: str
    section: int
    stem: str
    evidence: str
    title: tuple[str, str]
    caption: tuple[str, str]

    def path(self, code, small=False):
        suffix = "-small" if small else ""
        if self.stem:
            folder = self.stem.split("/")[0]
            outlined = folder in {"chain", "decision-flow", "decision-path", "decision-io", "treasury-flow"}
            return f"docs/media/{self.stem}-{code}{suffix}{'-print' if outlined else ''}.svg"
        return f"docs/atlas/{self.key}-{code}{suffix}.svg"

    def mermaid(self, code):
        if self.stem.startswith(("decision-flow/", "treasury-flow/")):
            return f"docs/media/{self.stem}-{code}.mmd"
        return f"docs/atlas/{'sources/' if self.stem else ''}{self.key}-{code}.mmd"


PLATES = [
    Plate("architecture", 0, "", "ARCHITECTURE.md",
          ("Who decides?", "誰來做決定？"),
          ("A person or an agent proposes an action. WSE checks the supplied rules and evidence. Only an authorized person can approve it, and execution happens elsewhere.",
           "人或代理程式提出行動方案。WSE 依提供的規則與佐證進行查核。只有權責人員能核准，執行另由其他系統負責。")),
    Plate("review", 0, "decision-flow/review", "docs/ROUTE.md",
          ("What does each reviewer receive?", "接手者會收到什麼？"),
          ("The same assessment feeds a readable brief and a structured result. When facts change, submit a new review and keep the earlier one.",
           "同一份評估同時產出摘要與結構化結果。事實有變時，保留原紀錄並另行送審。")),
    Plate("treasury", 0, "treasury-flow/review", "docs/TREASURY.md",
          ("When must a payment stop?", "何時必須暫緩付款？"),
          ("This fictional advance exceeds the buyer’s limit by USD 10,000. A later file can require reassessment while preserving the earlier hold.",
           "這筆模擬預付款超過買方上限一萬美元。日後即使需要重審，當時的暫緩原因仍會保留。")),
    Plate("materials", 0, "decision-path/flow", "docs/CHAIN.md",
          ("Which way do obligations travel?", "哪些要求會往上游傳遞？"),
          ("Follow goods downstream and the buyer’s contract upstream. Passing a factory test leaves a separate question about consent to a material change.",
           "貨物流向下游，買方的合約要求可能往上游傳遞。即使通過工廠測試，仍要另查買方是否同意換料。")),
    Plate("replies", 0, "decision-io/flow", "docs/DECISION-RECORD.md",
          ("One order, three buyer replies", "同一份訂單，三種買方回覆"),
          ("An old approval, an explicit refusal and written consent produce different instructions. Even written consent sends the file for human review.",
           "原核准、明確拒絕與書面同意會導向不同處置。即使有書面同意，仍須交由權責人員審查。")),
    Plate("brief", 0, "executive/summary", "docs/EXECUTIVE.md",
          ("Can a count hide a veto?", "通過項目多，還能被擋下嗎？"),
          ("Fifteen supported checks can still leave the decisive question unanswered. Ask for consent to the exact replacement before changing the order.",
           "十五項查核有佐證，仍可能漏掉決定性問題。更改訂單前，先取得針對這次替代材料的同意。")),
    Plate("assurance", 0, "scope/decision", "docs/SCOPE.md",
          ("Does the opinion cover this site?", "查證意見涵蓋這個廠區嗎？"),
          ("A public emissions opinion is tested against hypothetical changes. Matching the named sites and period leaves permission to rely on it unresolved.",
           "用假設的變動測試公開排放查證意見。即使廠區與期間相符，使用者能否據此判斷仍須另查。")),
    Plate("tools", 0, "decision/review", "docs/DECISION.md",
          ("Which findings changed?", "哪些判定改變了？"),
          ("Four of six sample equipment reviews changed as evidence arrived. A successful test for a different software build leaves the current one open.",
           "新佐證讓六項設備示例中的四項判定改變。其他軟體版本的測試通過，仍無法證明目前版本符合要求。")),
    Plate("mandates", 1, "", "research/treasury/mandates/README.md",
          ("Same facts, different limits", "事實相同，限額不同"),
          ("Two board mandates changed the reasons in all six fictional files and the next step in four. This test cannot tell the board which limits are wiser.",
           "兩套董事會限額讓六份模擬檔案的判斷依據都改變，其中四份的下一步也不同。這項測試無法決定哪套限額更好。")),
    Plate("supply", 1, "chain/route", "docs/CHAIN.md",
          ("How far can we trace a phone?", "一支手機能追溯多遠？"),
          ("From extraction through recovery, every transfer raises a question about origin and custody. This illustrative chain makes no claim about a specific supplier.",
           "從開採到回收，每次移轉都要核對來源與保管紀錄。這條供應鏈僅供說明，未指涉特定供應商。")),
    Plate("bid", 1, "decision/bid", "docs/DECISION.md",
          ("Is the bid worth the extra cost?", "投標值得多付這筆錢嗎？"),
          ("The example separates the electricity evidence gap from the economics of closing it. A break-even point tells us what would need to change.",
           "分開看電力佐證缺口與補足缺口的成本。損益兩平點說明哪些條件必須改變，投標才划算。")),
    Plate("delivery", 1, "landing/decision", "docs/media/landing/README.md",
          ("Can every date be promised?", "每個交期都能承諾嗎？"),
          ("The public 2018 timeline supports different actions on different dates. These proposed actions are hypothetical. They do not describe company decisions.",
           "依二〇一八年的公開時間軸，不同日期能支持的行動也不同。圖中的行動為模擬提案，並非公司實際決策。")),
    Plate("electricity", 1, "landing/electricity", "docs/media/landing/README.md",
          ("Do power use and emissions move together?", "用電與排放同步嗎？"),
          ("Compare changes within each reporting boundary. Power demand and market-based Scope 2 can move in different directions. The chart alone cannot explain why.",
           "在各自的報導邊界內比較變化。用電與市場基礎法的範疇二排放可能反向變動，單憑圖表無法判定原因。")),
    Plate("philosophy", 2, "", "docs/JUDGMENT.md",
          ("What is WSE trying to learn?", "WSE 想研究什麼？"),
          ("Read upward from research to an engine, an open protocol and useful applications. Follow the return arrow. A failed application can expose a question worth studying.",
           "由下往上讀，從研究、引擎、開放協定走向實務應用，再沿箭頭回到研究。即使應用失敗，也可能揭示值得研究的問題。")),
    Plate("stack", 2, "", "docs/DECISION-ROUTING.md",
          ("Where could WSE fit?", "WSE 可以在哪裡協助決策？"),
          ("Could independent systems exchange the same request and findings? Today’s treasury replay requires the matching evaluator build. Interoperability remains unproven.",
           "不同系統能否交換同一份請求與判定？目前預付款重現仍需相符的評估程式版本。跨系統互通尚待驗證。")),
    Plate("reuse", 2, "decision-flow/report", "docs/DECISION-ROUTING.md",
          ("One report, three questions", "一份報告，三個問題"),
          ("The factory needs the lot, the buyer needs the revision and the auditor needs the period. Sharing evidence by permission would still require three separate judgments.",
           "工廠看批次，買方看版本，稽核人員看期間。即使獲准共用佐證，三方仍須各自判斷。")),
    Plate("memory", 2, "", "docs/JUDGMENT.md",
          ("What should a successor inherit?", "接手的人應該知道什麼？"),
          ("Keep the evidence and assumptions as they stood before the outcome. Compare the forecast with what happened and record what a successor should reconsider.",
           "保留結果揭曉前的佐證與假設。比較預測與實際結果，再記下接手者應重新思考的問題。")),
]
