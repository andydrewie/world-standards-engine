"""Build the offline WSE source picker. The CLI alone evaluates reviews."""

import argparse
import json
from pathlib import Path

from .atlas import KINDS, SNAPSHOT, bilingual, catalog, identifier, require
from .atlas_docs import KINDS as ZH_KINDS, ZH
from .records import ROOT, load


# Editorial starting points for discovery only. These lists never enter the evaluator.
TASKS = {
    "material": {
        "label": ["Change a material", "更換材料"],
        "question": ["Which tests and buyer approvals cover the revised material?",
                     "哪些測試與買方同意書涵蓋變更後的材料？"],
        "ids": ["wse-supplier-substitution", "wse-buyer-consent", "apple-rss-n",
                "eu-reach", "eu-rohs", "iec-63000-2016"],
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
                "eu-eucc-certificate", "nist-cmvp", "eu-cra", "wse-evidence-changes"],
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
                "iso-14064-3-2019", "issa-5000"],
    },
    "agent": {
        "label": ["Give an AI agent data access", "授予 AI 代理資料存取權"],
        "question": ["Which records can the agent use, for what purpose and under whose authority?",
                     "AI 代理可以使用哪些紀錄？用途為何？由誰授權？"],
        "ids": ["wse-agent-access", "eu-gdpr", "eu-ai-act", "digital-nist-ai-rmf", "digital-nist-800-207"],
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
