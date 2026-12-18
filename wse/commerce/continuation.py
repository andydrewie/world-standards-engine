"""Did outside provision end, or only the power to launch something new?

On an authorized synthetic workspace only. Reduce supplied classifications
to one service assertion per source. Do not merge incomplete witnesses,
request raw job data, or infer contractual exclusivity from technical access.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path

from . import service, wire

FILE = "continuation-file/1"
DECISION = "continuation-review/1.1"
LOCK = "076b543cbb4a4dbf39081aaea0e984bac6f107b76cc39845c67fb48a8f8f2e7a"
DEFINITION = ("id","binding","role","issuer","roots","from","through","known","expires","access")
CHANNELS = ("opening","launches","attachments","other")
PROVISION = CHANNELS+("closing",)
SIGNALS = ("launchAccess",)+PROVISION
VALUES = ("present","absent","unknown")


def assess(row):
    """A source finding. Evidence admission and the decision follow separately."""
    for key in SIGNALS:
        wire.need(row[key] in VALUES, "invalid capacity classification for "+key)
    if any(row[k]=="present" for k in PROVISION):
        return "exception"
    return "confirmed" if all(row[k]=="absent" for k in CHANNELS) else "unknown"


def _reduce(row):
    wire.exact(row,DEFINITION+SIGNALS,"capacity observation")
    reduced = {key:row[key] for key in DEFINITION}
    reduced.update(topic="service",finding=assess(row))
    return reduced


def _explain(row, reduced):
    """Only for records already admitted to the internal view.

    'Inconsistent' means the reporter asserts something at the end but also
    denies the opening state and all ways of arriving. An exception is
    retained for review even in such a case. No day or party is inferred.
    """
    answer = reduced["finding"]
    positive = [k for k in PROVISION if row[k]=="present"]
    missing = [k for k in CHANNELS if row[k]=="unknown"] if answer=="unknown" else []
    inconsistent = row["closing"]=="present" and all(row[k]=="absent" for k in CHANNELS)
    return dict(id=row["id"],finding=answer,admission=reduced["admission"],
                role=row["role"],issuer=row["issuer"],known=row["known"],
                **{"from":row["from"],"through":row["through"]},
                launchAccess=row["launchAccess"],signals={k:row[k] for k in PROVISION},
                outsideReported=positive,missing=missing,inconsistent=inconsistent)


def review(packet):
    wire.clean(packet)
    wire.need(len(wire.canonical(packet))<=wire.MAX_BYTES,"pool review exceeds packet limit")
    wire.exact(packet,("version","service","observations"),"capacity file")
    wire.need(packet["version"]==FILE,"unsupported capacity profile")
    direct = packet["service"]
    service._validate(direct)
    observations = wire.unique(packet["observations"],"capacity observation",64)
    derived = [_reduce(row) for row in observations.values()]
    # Revalidate the *union* of the original testimony and derived findings.
    # This reuses source, scope, time, roots, independence and permission checks
    # as well as the two-incumbent-condition rule and its original kernel.
    inputs = dict(direct,attestations=[*direct["attestations"],*derived])
    decision = service.review(inputs)
    visible = [_explain(observations[row["id"]],row) for row in decision["records"]
               if row["id"] in observations]
    if not decision["aligned"]:
        # The custodian still needs to reconcile a visible mismatch. The
        # nested service view gets no records, evidence weight or exception.
        visible = [_explain(observations[r["id"]],dict(r,admission="mandate-mismatch"))
                   for r in sorted(derived,key=lambda r:r["id"])
                   if r["access"]=="review" and r["known"]<=decision["asOf"]]
    # No count, digest, alert or request comes from withheld or future rows.
    result = dict(
        version=DECISION,
        handoff=decision["handoff"],permissions=decision["permissions"],
        observations=visible,review=decision,
        disclosure=dict(audience="internal-review",default="withhold",
                        onward=False,rawEvents="not collected"),
        limits=[
            "A proposed order depends on earlier capacity. Technical withdrawal alone says nothing about continued service.",
            "A provision means any allocation in the reserved slice to an outside account, even when idle.",
            "Coverage of every admission mechanism and the opening state requires external verification.",
            "A report may be incomplete or inaccurate. A snapshot cannot clear an earlier dispute.",
            "A running instance elsewhere, hardware activity or billing alone cannot establish this service.",
        ],
        reproducibility=dict(implementationSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
            traceModelManifestSha256=LOCK,combinedReviewSha256=decision["digest"],
            view="only visible observations and the corresponding service review"),
    )
    wire.need(not any(result["permissions"].values()),"no authority to act")
    return wire.clean(dict(result,digest=wire.sha(result)))
