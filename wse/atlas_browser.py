"""Build the offline WSE source picker. The CLI alone evaluates reviews."""

import argparse
import json
from pathlib import Path

from .atlas import KINDS, SNAPSHOT, bilingual, catalog, identifier, require
from .atlas_docs import KINDS as ZH_KINDS, ZH
from .records import ROOT, load


# Editorial starting points for discovery only. Only the selected source IDs enter a packet.
TASKS = {
    "intent": {
        "label": ["Set the decision mandate", "界定決策目的與權限"],
        "question": ["What are we trying to achieve, whose interests are at stake and who can approve it?",
                     "這次決策要達成什麼？會影響誰？誰有權核准？"],
        "ids": ["iso-37000", "iso-31000-2018", "iso-37301-2021", "wse-budget-authority",
                "wse-mandatory-conditions", "wse-whole-life-cost", "wse-buyer-trust",
                "wse-electricity-and-emissions", "wse-distribution-of-harm", "wse-reversibility"],
    },
    "acquisition": {
        "label": ["Review a share acquisition", "審查股權收購案"],
        "question": ["Can the bid assume unchanged sales if a major customer can leave on a change of control?",
                     "若主要客戶能因控制權變更而終止合約，出價時還能假設營收不變嗎？"],
        "ids": ["wse-acquisition", "fatf-legal-persons", "ifrs-15", "ias-2", "ifrs-3",
                "oecd-transfer-pricing-guidelines", "digital-tw-pdpa", "iso-22301-2019",
                "us-ear-732", "us-merger-guidelines"],
    },
    "high-yield": {
        "label": ["Review a high-yield bond", "審查非投資等級債券"],
        "question": ["Can the issuer cover the next maturity if a promised credit line cannot be drawn?",
                     "若承諾的融資額度無法動用，發行人還能清償下一筆到期債務嗎？"],
        "ids": ["wse-high-yield", "gleif-level-1", "sec-reg-g", "sec-sk-303", "sec-sk-105",
                "sec-sk-601", "us-asc-470", "us-asc-460"],
    },
    "dependencies": {
        "label": ["Compare two suppliers", "比對兩家供應商"],
        "question": ["If one upstream site stops, could both suppliers miss the same order?",
                     "如果一處上游據點停工，兩家供應商會不會同時無法交貨？"],
        "ids": ["nist-sp-1326", "digital-nist-800-161", "iso-iec-27036-3-2023", "iso-iec-27036-4-2016",
                "iso-22301-2019", "wse-recovery-resilience", "wse-utility-capacity", "wse-evidence-changes"],
    },
    "hardware": {
        "label": ["Accept a hardware delivery", "驗收硬體"],
        "question": ["Do the component records, platform certificate and firmware evidence match this unit?",
                     "零件紀錄、平台憑證及韌體佐證都對應到這台設備嗎？"],
        "ids": ["nist-sp-1800-34", "tcg-platform-certificate", "ietf-rfc-9334", "nist-sp-800-193",
                "ipc-1782", "digital-gs1-epcis", "wse-evidence-changes"],
    },
    "counterparty": {
        "label": ["Check an overseas counterparty", "查核境外交易對手"],
        "question": ["Which entity is signing, who owns or controls it, and who may act on its behalf?",
                     "簽約的是哪個法人？誰持有或控制它？誰有權代表它？"],
        "ids": ["gleif-level-1", "gleif-level-2", "fatf-legal-persons", "fatf-legal-arrangements",
                "uk-companies-act-43", "uk-mlr-27", "uk-mlr-28", "ofac-match-review",
                "fatf-pep-guidance", "world-bank-debarment", "wolfsberg-negative-news",
                "us-doj-third-parties", "uk-supplier-standing", "fsb-third-party-toolkit",
                "ofac-50-percent",
                "ofac-indirect-ownership", "ofac-sanctions-lists", "unsc-consolidated"],
    },
    "advance": {
        "label": ["Decide on a supplier advance", "審查供應商預付款"],
        "question": ["If the supplier fails tomorrow, who owes us the money and how much is exposed?",
                     "如果供應商明天無法履約，誰應負責還款？有多少款項面臨風險？"],
        "ids": ["wse-advance", "uk-supplier-standing", "uk-guarantee-writing", "fbi-bec",
                "wse-budget-authority", "wse-funding-availability"],
    },
    "credit": {
        "label": ["Check financial capacity and recovery", "評估財力與追償"],
        "question": ["Can this entity perform, and could we enforce a guarantee or replace the order if it fails?",
                     "交易法人能履約嗎？若無法履約，能否執行保證或向其他供應商採購？"],
        "ids": ["uk-supplier-standing", "uk-guarantee-writing", "bcbs-counterparty-risk",
                "occ-concentration", "wa-ucc-assurance", "wa-ucc-cover", "gleif-level-2"],
    },
    "conduct": {
        "label": ["Investigate a possible match", "調查疑似命中紀錄"],
        "question": ["Is it the same person or firm, how reliable is the report and what action is justified?",
                     "是同一個人或公司嗎？消息可信嗎？依據足以採取哪些行動？"],
        "ids": ["ofac-match-review", "world-bank-debarment", "fatf-pep-guidance",
                "wolfsberg-negative-news", "us-doj-third-parties", "uk-bribery-associates"],
    },
    "outsourcing": {
        "label": ["Review critical third parties", "審查關鍵第三方"],
        "question": ["What happens to our operations, people and data if a subcontractor stops performing?",
                     "若分包商無法履約，營運、人員及資料會受到哪些影響？"],
        "ids": ["us-bank-third-party-guide", "fsb-third-party-toolkit", "edpb-processor-guidelines",
                "occ-provider-incident", "ilo-fair-recruitment", "nist-sp-1326", "iso-22301-2019"],
    },
    "trade": {
        "label": ["Review a cross-border shipment", "審查跨境出貨"],
        "question": ["Which countries, parties, goods, end uses and transit points does the shipment involve?",
                     "這批貨涉及哪些國家、當事人、品項、最終用途及轉運點？"],
        "ids": ["icc-incoterms", "wco-hs-2022", "wto-rules-of-origin", "wto-customs-valuation",
                "eu-customs", "wto-tfa", "us-ear-732", "eu-dual-use", "ofac-framework",
                "ofac-sanctions-lists", "ofac-50-percent", "unsc-consolidated", "digital-gs1-epcis"],
    },
    "payments": {
        "label": ["Verify a cross-border payment", "核對跨境付款"],
        "question": ["Who receives the funds? Is the provider permitted to offer this service in each market?",
                     "款項由誰收取？服務商有權在相關市場提供這項服務嗎？"],
        "ids": ["fbi-bec", "uk-psr-payment-services", "uk-fca-register", "eu-psd2-permissions",
                "eu-eba-payment-register", "fincen-money-transmitter", "fincen-msb-registration",
                "eu-transfer-funds", "fatf-r16", "wse-budget-authority", "wse-funding-availability"],
    },
    "material": {
        "label": ["Change a material", "更換材料"],
        "question": ["Which tests and buyer approvals cover the revised material?",
                     "哪些測試與買方同意書涵蓋變更後的材料？"],
        "ids": ["wse-supplier-substitution", "wse-buyer-consent", "apple-rss-n",
                "eu-reach", "eu-rohs", "iec-63000-2016", "iso-9001-2015", "iso-9001-2026"],
    },
    "certificate": {
        "label": ["Check a supplier certificate", "核對供應商證書"],
        "question": ["Does the certificate cover this site and service on the date of the order?",
                     "訂單日當天，證書是否有效並涵蓋這個場址與服務？"],
        "ids": ["iaf-certsearch-scope", "iaf-certsearch-status", "digital-iso-iec-27001",
                "uk-ukas-certcheck", "uk-cyber-essentials", "uk-cyber-essentials-plus", "iatf-16949"],
    },
    "software": {
        "label": ["Review a software change", "審查軟體變更"],
        "question": ["Which test results and certificates still cover the new build?",
                     "哪些測試結果和證書仍涵蓋新版軟體？"],
        "ids": ["digital-nist-800-53", "digital-nist-800-218", "digital-cyclonedx",
                "eu-eucc-certificate", "nist-cmvp", "eu-cra", "wse-evidence-changes",
                "digital-nist-csf", "digital-ntia-sbom", "digital-slsa-provenance"],
    },
    "tender": {
        "label": ["Bid for a UK public contract", "投標英國政府採購案"],
        "question": ["Can the supplier qualify, and which terms reach subcontractors?",
                     "供應商符合投標資格嗎？哪些條款也適用於分包商？"],
        "ids": ["uk-procurement-57", "uk-procurement-58", "uk-ppn-014", "uk-ncsc-supply-control",
                "uk-procurement-52", "uk-procurement-71", "uk-procurement-68", "uk-procurement-73"],
    },
    "minerals": {
        "label": ["Trace EU mineral imports", "追溯歐盟進口礦產"],
        "question": ["Can the importer trace the shipment back to a smelter or refiner?",
                     "進口商能將這批貨物追溯到冶煉廠或精煉廠嗎？"],
        "ids": ["eu-minerals-thresholds", "eu-conflict-minerals", "eu-customs",
                "oecd-minerals", "rmi-cmrt", "digital-gs1-epcis"],
    },
    "reporting": {
        "label": ["Compare reporting boundaries", "比對報導邊界"],
        "question": ["Which entities and periods do the accounts, emissions inventory and assurance cover?",
                     "財務報表、溫室氣體盤查及確信報告各涵蓋哪些個體與期間？"],
        "ids": ["ifrs-10", "ifrs-s1", "ifrs-s2", "gri-2", "ghg-corporate",
                "iso-14064-3-2019", "issa-5000", "eu-esrs-2", "ias-16"],
    },
    "agent": {
        "label": ["Give an AI agent data access", "授予 AI 代理資料存取權"],
        "question": ["Which records can the agent use, for what purpose and under whose authority?",
                     "AI 代理可以使用哪些紀錄？用途為何？由誰授權？"],
        "ids": ["wse-agent-access", "eu-gdpr", "eu-ai-act", "digital-nist-ai-rmf", "digital-nist-800-207",
                "iso-iec-42001-2023"],
    },
    "factory": {
        "label": ["Connect a fab tool", "連接晶圓廠機台"],
        "question": ["Who maintains this tool after installation, and which site and software build were tested?",
                     "裝機後誰維護機台？測試涵蓋哪個廠區及軟體版本？"],
        "ids": ["semi-e187", "digital-isa-62443-2-1", "digital-isa-62443-2-3", "digital-isa-62443-2-4",
                "digital-isa-62443-3-2", "digital-isa-62443-3-3", "digital-isa-62443-4-1",
                "digital-isa-62443-4-2", "wse-change-readiness"],
    },
    "process": {
        "label": ["Change an industrial process", "變更工業製程"],
        "question": ["Does the proposed process change require a safety review and training before restart?",
                     "擬議的製程變更是否須在復工前完成安全審查與訓練？"],
        "ids": ["process-safety-change", "iso-31000-2018", "wse-shift-coverage", "wse-change-readiness"],
    },
    "maritime": {
        "label": ["Review a shipboard change", "審查船上系統變更"],
        "question": ["How will a shipboard system change affect safe operation and cyber risk at sea?",
                     "船上系統變更如何影響航行安全與資安風險？"],
        "ids": ["imo-ism-code", "imo-maritime-cyber", "digital-nist-800-161", "iso-22301-2019"],
    },
    "aviation": {
        "label": ["Change an aviation service", "變更航空服務"],
        "question": ["Who reviews the hazards and accepts the remaining risk before the service changes?",
                     "航空服務變更前，誰負責審查危害並決定是否接受剩餘風險？"],
        "ids": ["aviation-sms", "iso-31000-2018", "wse-shift-coverage", "wse-evidence-changes"],
    },
    "telecom": {
        "label": ["Buy network equipment", "採購電信網路設備"],
        "question": ["Does the security assessment cover the product and release the operator plans to deploy?",
                     "資安評估是否涵蓋電信業者準備部署的產品與版本？"],
        "ids": ["telecom-nesas", "iso-iec-27036-3-2023", "nist-sp-1326", "wse-evidence-changes"],
    },
    "banking": {
        "label": ["Outsource a banking service", "委外辦理銀行業務"],
        "question": ["Can the bank keep critical operations running if the provider or its subcontractor fails?",
                     "供應商或分包商中斷服務時，銀行能否維持關鍵業務？"],
        "ids": ["bcbs-operational-resilience", "iso-22301-2019", "iso-iec-27036-4-2016",
                "wse-recovery-resilience", "wse-reversibility"],
    },
    "food": {
        "label": ["Change a food ingredient", "更換食品原料"],
        "question": ["Which hazards, controls and traceability records change with a new ingredient?",
                     "更換原料後，哪些危害、管制措施和追溯紀錄需要重審？"],
        "ids": ["codex-cxc-1-haccp", "iso-22000-2018", "digital-gs1-epcis", "wse-supplier-substitution"],
    },
}


def render_browser():
    """Embed a validated catalog in a portable HTML file without network dependencies."""
    sources = catalog()
    for key, task in TASKS.items():
        identifier(key)
        bilingual(task["label"])
        bilingual(task["question"])
        ids = task["ids"]
        require(ids and len(set(ids)) == len(ids) and set(ids) <= sources.keys(),
                f"Invalid source list for task {key}")
    data = {
        "tasks": TASKS,
        "advanceExample": load(ROOT / "research/atlas/advance-example.json"),
        "snapshot": SNAPSHOT,
        "sources": list(sources.values()),
        "domains": {d["id"]: [d["name"], ZH[d["id"]]]
                    for d in load(ROOT / "catalog/domains.json")["domains"]},
        "kinds": {k: [k.title(), ZH_KINDS[k]] for k in KINDS},
    }
    # Never allow publisher text to close the JSON data block, even inside a string.
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = ROOT / "docs/standards/browser/template.html"
    return template.read_text(encoding="utf-8").replace("@@CATALOG@@", encoded)


def write_browser(output):
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    html = render_browser()
    with path.open("x", encoding="utf-8") as stream:
        stream.write(html)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    try:
        print(write_browser(parser.parse_args().output))
    except (ValueError, OSError) as error:
        parser.error(str(error))
