"""Preflight using a reviewer-built structural stub. This is no WSE example."""
from design import design, digest, canonical
import checklist
import sys


def scaffold():
    placeholder = dict(asOf="2026-12-14", actionDate="2026-12-15", proposal={"dummy":"terms"},
                       entities=[{"dummy":1}, {"dummy":2}],
                       regulatory=dict(subjectEAR=True, dataCenter=True, eccn="3A090.a", aggregateTPP=100))
    role = dict(merchant=placeholder, fields=[], reviews=[])
    for i in range(10):
        f = {"id":f"slot{i}", "site":f"point{i}", "field":"invoice.billTo" if not i else f"other{i}",
             "origin":f"docket{i}", "known":"2026-12-06", "from":"2026-12-01", "through":"2026-12-20"}
        role["fields"].append(f)
        role["reviews"].append({"binding":digest(f), "id":f"statement{i}", "origin":f"examiner{i}",
                                "target":f["id"], "result":"clear", "known":"2026-12-08",
                                "from":"2026-12-01", "through":"2026-12-20"})
    return dict(roles=role, allocation={"site":"marker"})


def key(groups):
    return {g:[{k:v for k,v in row.items() if k != "data"} for row in rows] for g,rows in groups.items()}


if __name__ == "__main__":
    jobs = design(scaffold())
    for row in jobs["valid"]:
        w = checklist.review(row["data"])
        if (w["role"], w["handoff"], w["states"]) != (row["legacy"], row["expected"], row["topics"]):
            raise ValueError(row["id"])
    sys.stdout.buffer.write(canonical(key(jobs)) + b"\n")
