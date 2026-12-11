"""Render the recorded trial without reimplementing eligibility or recommendation."""
from html import escape
import json
from pathlib import Path

base = Path(__file__).resolve().parent
assessments = [json.loads(line)["payload"]["assessment"]["result"]
               for line in (base / "assessments.jsonl").read_text().splitlines()]
labels = {
    "review-required": ("Review required", "#914908", "#ffebc5", "?"),
    "ready-within-assessed-scope": ("Ready in scope", "#075a48", "#d8f2e6", "✓"),
    "blocked-under-assessed-rules": ("Blocked", "#8b291c", "#ffe0db", "×"),
}
events = [
    ("Initial review", "Old sheet, consent pending"),
    ("Documents arrive", "R2 sheet and consent on file"),
    ("Controller update", "Firmware digest differs"),
]
panels = ["""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="312" viewBox="0 0 1200 312"
  role="img" aria-label="ECO-17 simulation. R2 under review, then ready in scope, then blocked.">
<rect width="1200" height="312" rx="18" fill="#f2f6f1"/>
<g font-family="Arial, sans-serif" fill="#123c39">
<path stroke="#90b0a6" stroke-width="2" d="M56 66H1150"/>
<path stroke="#cad9d0" d="M400 90v192M800 90v192"/>
"""]
sample = [a for a in assessments if a["request"]["company"] == "umc"]
for index, (a, (caption, reason)) in enumerate(zip(sample, events, strict=True)):
    status, ink, pale, symbol = labels[a["status"]]
    plan = a["options"][a["recommendation"]["alternativeId"]]
    day = a["knowledgeDate"][-2:]
    choice = escape(plan["label"])
    panels.append(f"""<g transform="translate({index * 400 + 34} 0)">
  <text y="38" font-size="20" letter-spacing="2" font-weight="bold">{day} DEC 2026</text>
  <circle cx="12" cy="66" r="12" fill="{ink}"/><circle cx="12" cy="66" r="5" fill="white"/>
  <text y="117" font-size="29" font-weight="bold">{caption}</text>
  <text y="153" font-size="21" fill="#385750">{reason}</text>
  <rect y="178" width="296" height="43" rx="9" fill="{pale}"/>
  <text x="14" y="207" font-size="22" fill="{ink}" font-weight="bold">{symbol}  R2 · {status}</text>
  <text y="267" font-size="24" font-weight="bold">{choice} · NT${plan['costTwd']:,}</text>
</g>""")
panels.append("</g></svg>\n")
(base / "timeline.svg").write_text("\n".join(panels), encoding="utf-8")
