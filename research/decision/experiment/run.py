"""Render the supplemental advice. No outcome file is read by this adapter."""
from wse.decision import assess
from wse.records import ROOT, load

BASE = ROOT / "research/decision/experiment"


def drafts():
    for name, case in load(BASE / "design.json")["cases"].items():
        fields = {k: case[k] for k in ("profile", "date", "cutoff", "site", "object", "currency")}
        yield name, dict(**fields, entity=name, owner="Proposal lead", records=[],
                         cost=None, delayDays=None, dailyCost=None, lowBps=None, highBps=None, exposure=None)


def supplement():
    from wse.decision import select
    lines = ["Supplementary decision review. These are proposed safeguards. Each requires evidence."]
    for name, d in drafts():
        p = select(d["profile"], d["cutoff"])
        r = assess(d)
        lines.append(f'{name}. {r["status"]}. {r["available"][0]}')
        for check, result in zip(p["checks"], r["checks"], strict=True):
            lines.append(f'{check["owner"][0]} ({result["fit"]}) — {check["ask"][0]}')
    return "\n".join(lines)


if __name__ == "__main__":
    print(supplement())
