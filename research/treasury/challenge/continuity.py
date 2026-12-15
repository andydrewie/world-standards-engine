"""Post-integration challenge. Can a new dossier erase a live denial?"""

from copy import deepcopy
from hashlib import sha256
import json

from .frozen import HERE, ROOT, ASK, HISTORY, REFERRAL, REJECT, STOP, cases, day, fingerprint


# A disagreement must remain visible even after an unrelated replacement.
DENIALS = {
    "ownership": ("status", "rejected", "party-ownership"),
    "restrictions": ("status", "restricted", "party-restrictions"),
    "contacts": ("status", "revoked", "party-account"),
    "accounts": ("status", "denied", "party-account"),
    "contracts": ("discharge", "none", "party-contract"),
    "providers": ("status", "denied", "party-provider"),
}


def probes():
    """Use independent record edits and canonical receipts, without requesting a decision."""
    seed = json.loads((HERE / "buyer-file.json").read_text())
    if fingerprint([seed]) != "c740196b06c228504c33494d6e7d83fe54602e26fc9a34790f8cb0aa8d07b171":
        raise ValueError("Use the original buyer controls")
    requests = {r["id"]: r["request"] for r in cases()}
    rows = []

    def add(name, group, mode, allowed, *, cutoff=15, source="original", show_reason=True):
        request = deepcopy(requests[source])
        request["cutoff"] = day(cutoff)
        field, negative, reason = DENIALS[group]
        original = deepcopy(seed)
        old = original["party"][group][0]
        old[field] = negative
        second = deepcopy(seed)
        second.update(recordedOn=day(15), ref="follow-up-15", reviewer="next-reader", reason="correction",
                      previousSha256=fingerprint(original))
        replacement = second["party"][group][0]
        replacement.update(ref="replacement-" + group, recordedOn=day(15), validFrom=day(15))
        # A later contact must not be used for an earlier instruction. Reaffirm the
        # pre-existing contact file under a separate reference in that case.
        if group == "contacts":
            replacement.update(recordedOn="2026-12-02", validFrom="2026-12-02")
        if mode in {"carry", "withdraw", "late-withdraw", "expired-copy"}:
            carried = deepcopy(old)
            second["party"][group].append(carried)
            if mode == "withdraw":
                carried["withdrawnOn"] = day(15)
            elif mode == "late-withdraw":
                carried["withdrawnOn"] = day(16)
            elif mode == "expired-copy":
                carried["validThrough"] = day(17)
        elif mode == "overwrite":
            replacement["ref"] = old["ref"]
        elif mode not in {"omit", "gap-then-replace"}:
            raise ValueError(mode)
        files = [original, second]
        if mode == "gap-then-replace":
            third = deepcopy(second)
            second["party"][group] = []
            third.update(recordedOn=day(16), ref="follow-up-16", previousSha256=fingerprint(second))
            third["party"][group][0].update(recordedOn=day(16), validFrom=day(16))
            files.append(third)
        profile = "line-7-treasury/1"
        digest = fingerprint({"profile": profile, "packet": request["packet"], "dossiers": files})
        data = dict(version="treasury-request/1", profile=profile, request=request, dossiers=files,
                    register=dict(state="matched", ref="fictional-register", expectedSha256=digest))
        rows.append(dict(id=name, data=data, allowed=allowed, blocking=[reason] if show_reason else []))

    # Excluding an earlier live record is either invalid input or requires carrying the veto.
    for group in DENIALS:
        add("drop-" + group, group, "omit", [REJECT, STOP])
    add("overwrite", "accounts", "overwrite", [REJECT, STOP])
    add("shorten-life", "accounts", "expired-copy", [REJECT, STOP])
    add("skip-a-file", "accounts", "gap-then-replace", [REJECT, STOP], cutoff=16)
    add("both-active", "accounts", "carry", [STOP])
    add("invalid-future", "accounts", "late-withdraw", [REJECT], show_reason=False)
    add("as-of-denial", "accounts", "withdraw", [HISTORY], cutoff=14)
    add("withdraw-and-replace", "accounts", "withdraw", [REFERRAL], show_reason=False)
    add("different-terms", "accounts", "carry", [ASK], source="affiliate", show_reason=False)
    return rows


def freeze():
    files = ["docs/TREASURY-PARTY.md", "research/treasury/challenge/continuity.py",
             "research/treasury/challenge/continuity.md", "research/treasury/challenge/buyer-file.json"]
    return {
        "basis": {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in files},
        "requests": [{**{k: v for k, v in row.items() if k != "data"}, "sha256": fingerprint(row["data"])}
                     for row in probes()],
    }


if __name__ == "__main__":
    print(json.dumps(freeze(), ensure_ascii=False, indent=2))
