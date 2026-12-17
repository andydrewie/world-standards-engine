"""Hash a narrow set of eCFR XML paragraphs without redistributing source text."""
from __future__ import annotations

import hashlib
import re
from xml.etree import ElementTree as ET


def norm(item):
    return " ".join("".join(item.itertext()).split())


def selected(source, xml):
    root = ET.fromstring(xml)
    paragraphs = [norm(p) for p in root.iter("P")]
    if source == "ear740s1":
        return ["|".join(norm(td) for td in row.iter("TD"))
                for row in root.iter("TR") if norm(next(row.iter("TD"), ET.Element("none")))
                in {"China (PRC)", "Japan", "Singapore", "Taiwan"}]
    predicates = {
        "ear7426": r"^\(iii\)\(A\) Worldwide license|^\(iii\)\(A\) A license is required for items specified in ECCNs 3A001.z|^\(1\) Indonesia, Malaysia|^The license requirements in this paragraph \(a\)\(6\)\(iii\)\(A\)\(1\)|^\(2\) A destination in Country Groups D:1",
        "ear7402": r"^\(ii\) The item is identified in paragraph \(a\)\(9\)|^\(A\) Controlled under ECCNs 3A090",
        "ear772": r"^(Knowledge|End-user|Aggregate TPP)\.",
        "ear732": r"^\([1-6]\) (Decide whether there|If there are|Do not self-blind|Employees need to know|Reevaluate all|Refrain from the transaction)",
    }
    return [p for p in paragraphs if re.search(predicates[source], p)]


def fingerprint(source, xml):
    lines = selected(source, xml)
    if not lines:
        raise ValueError("no selected provisions")
    return {"rows": len(lines), "sha256": hashlib.sha256("\n".join(lines).encode()).hexdigest()}
