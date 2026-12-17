"""Additional private version-2 clock probes. Unscored, applied after the revision."""
from copy import deepcopy
from score import locked, run, encode
from explore import build


def checks():
    _, book = locked()
    base = next(row["data"] for row in book["core"] if row["id"] == "D02")
    credit = next(row["data"] for row in build() if row["id"] == "A14")
    debit = deepcopy(base)
    debit["schedule"]["entries"].append(dict(id="extraDebit", move="secondUse", units=1, cents=100000,
            day="2026-12-14", known="2026-12-15", kind="ship", proof="independent"))
    out = []

    def sample(text, d, decision, key=None, tm=None, at=None):
        q = deepcopy(d)
        if at is not None:
            q["at"] = at
        if tm is not None:
            q["entryMinutes"] = {key: tm}
        out.append(dict(id="T%02d" % (len(out)+1), issue=text, data=q, expected=decision))

    before = "2026-12-15T14:19Z"
    exact = "2026-12-15T14:20Z"
    later = "2026-12-15T14:21Z"
    h, q, r = "hold-proposal", "seek-evidence", "human-review"
    sample("Release confirmed one minute before review", credit, r, "row3", before)
    sample("Release confirmed at the inclusive cutoff", credit, r, "row3", exact)
    sample("Release confirmed one minute later", credit, h, "row3", later)
    sample("Review advances until that same receipt is known", credit, r, "row3", later, later)
    hidden = deepcopy(credit)
    hidden["schedule"]["entries"][-1].update(id="hiddenRelease", proof="conflict")
    sample("Invisible dispute with a changed alias", hidden, h, "hiddenRelease", later)
    sample("No receipt minute on a possible additional debit", debit, q)
    sample("Extra debit confirmed exactly now", debit, h, "extraDebit", exact)
    sample("Extra debit not yet known", debit, r, "extraDebit", later)
    sample("Minute assigned to wrong receipt date", credit, "exception", "row3", "2026-12-14T14:20Z")
    sample("Minute assigned to absent holder entry", credit, "exception", "ghost", exact)
    sample("Release has only a receipt day", credit, h)
    return out


def execute(module, revision):
    data = checks()
    return encode(dict(revision=revision, stage="post-revision",
                       calls=[dict(issue=x["issue"], predicted=x["expected"], **run(x, module.check))
                              for x in data]))
