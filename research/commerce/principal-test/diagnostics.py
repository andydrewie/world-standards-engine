"""Additional probes after the first score, before any change to its policy."""
from copy import deepcopy
from design import DAY, alternate, fingerprint, legacy_notice, set_all, vary


def build(jobs):
    q = {x["id"]: x["data"] for group in jobs.values() for x in group}
    cases = []

    def add(description, parameter):
        cases.append(dict(id=f"A{len(cases)+1:02d}", prompt=description, data=deepcopy(parameter)))

    def shift(on):
        d = deepcopy(q["K01"])
        d["roles"]["merchant"]["asOf"] = on
        return set_all(d, on)

    add("No 19 Nov citation in an 18 Nov report", q["E01"])
    add("Earlier submitted observations, outside the date boundary", shift("2026-11-18"))
    add("First publication day with no visible role fields", shift("2026-11-19"))
    add("Do not import 1 Dec interpretation into 30 Nov", shift("2026-11-30"))
    add("First interpretive day before legacy confirmations", shift("2026-12-01"))
    add("Action beyond the supported dates", q["E02"])
    add("Outside commercial use with an adverse opinion", vary(q["E04"], "other", finding="covered"))
    add("Action allocation already lapsed", q["K18"])
    d = deepcopy(q["K18"])
    legacy_notice(d, "stop")
    add("Role stop survives absent principal jurisdiction", d)
    d = deepcopy(q["K01"])
    d["allocation"]["site"] = "UNRELATED-CAMPUS"
    add("Different service-site alias, new fully bound professional opinions", set_all(d))
    d = deepcopy(q["K01"])
    legacy_notice(d, "stop")
    d["roles"]["reviews"][-1]["through"] = DAY
    add("Expired earlier role stop, distinct from an expired principal objection", d)
    add("No aggregate evidence plus a separate current principal concern",
        vary(q["E03"], "other", finding="covered"))
    add("Adverse opinion given a different, valid digest beside current exclusions",
        alternate(q["K01"], "other", "covered", "old-binding", binding=fingerprint(q["K09"])))
    add("Period starting before publication, known and used later",
        vary(q["K01"], "remote", **{"from":"2026-11-18"}))
    add("Earlier role source reused as the opinion document, independent origin supplied",
        vary(q["K01"], "remote", source=q["K01"]["roles"]["fields"][0]["origin"]))
    add("Null-share record, private-only affirmative",
        vary(q["K12"], "remote", access="private", finding="covered"))
    d = deepcopy(q["K01"])
    d["roles"]["merchant"]["asOf"] = "2026-12-16"
    add("Retrospective date beyond action", d)
    d = deepcopy(q["K01"])
    d["roles"]["merchant"]["regulatory"]["subjectEAR"] = False
    add("Outside the specified subject-matter condition", set_all(d))
    return cases
