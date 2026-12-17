"""Post-capture checks. These do not set the scores or change their denominators."""
from copy import deepcopy
from hashlib import sha256
import json
import lzma
from pathlib import Path
import re
import sys

import disclosure
from execute import HERE, challenge
from score import read, decoded


def canonical(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def digest(x):
    return sha256(canonical(x).encode()).hexdigest()


def audit(repo):
    sys.path.insert(0, str(repo))
    from wse.commerce import continuation, objection

    def source_hash(rel):
        return sha256((repo / rel).read_bytes()).hexdigest()

    provenance = dict(policySha256=source_hash("research/commerce/record/objection-plan.md"),
                      implementationSha256=source_hash("wse/commerce/objection.py"),
                      kernelLock=source_hash("research/commerce/record/kernel.sha256"))
    permission = dict(approve=False, authorize=False, execute=False, publish=False)
    currents = {}

    def check_report(request, response, key):
        current = decoded(request["packet"])["current"]
        m = current["service"]["principal"]["roles"]["merchant"]
        index = digest(current)
        if index not in currents:
            fresh = continuation.review(current)
            stored = fresh.pop("digest")
            assert digest(fresh) == stored
            currents[index] = fresh["handoff"], stored
        initial, hashed = currents[index]
        assert key["currentHandoff"] == initial
        expected = dict(version="objection-review/1", order=m["proposal"]["order"],
                        revision=m["proposal"]["revision"], asOf=m["asOf"], actionDate=m["actionDate"],
                        permissions=permission, disclosure=dict(audience="order-desk", onward=False),
                        reproducibility=dict(currentReviewSha256=hashed, **provenance), **key)
        assert response["code"] == 0 and response["stderr"] == ""
        assert response["stdout"] == canonical(expected)+"\n", request["name"]

    reports = dict(main=0, reserve=0, assumption=0, disclosure=0)
    rejected = 0
    for filename in ("first.jsonl.xz", "reserve.jsonl.xz"):
        _, rows = read(HERE / filename)
        for request, response in rows:
            if request["kind"] == "invalid":
                error = decoded(response["stderr"])
                assert response["code"] == 2 and response["stdout"] == ""
                assert set(error) == {"decision", "error", "permissions"} and error["decision"] is None
                assert isinstance(error["error"], str) and error["error"]
                flags = dict(approve=False, authorize=False, execute=False, release=False)
                assert canonical(error["permissions"]) == canonical(flags)
                rejected += 1
                continue
            check_report(request, response, request["key"])
            reports[request["kind"]] += 1
    with lzma.open(HERE / "disclosure.jsonl.xz", "rt") as stream:
        _, *replies, _ = map(json.loads, stream)
    for (request, (_, _, _, state)), response in zip(disclosure.requests(), replies, strict=True):
        history = dict(state=state, stop=state == "outstanding")
        route = {"clear": "human-review", "outstanding": "hold-proposal",
                 "unavailable": "seek-evidence"}[state]
        check_report(request, response, dict(handoff=route, history=history, currentHandoff="human-review"))
        reports["disclosure"] += 1
    return dict(exact_success_bytes=reports, error_shapes=rejected, provenance=provenance,
                current_files=len(currents), distinct_current_digests=len({h for _, h in currents.values()}),
                intake=intake(objection))


def intake(objection):
    rows = {x["name"]: x for x in challenge("main")}

    def pair(name):
        row = rows[name]
        return json.loads(row["packet"]), json.loads(row["anchor"])

    packet, anchor = pair("observed")
    refused, steps = [], {}

    def refusal(label, packet, grant):
        try:
            objection.open_ticket(packet, grant)
        except ValueError:
            refused.append(label)
        else:
            raise AssertionError(label)

    def review(label, packet, grant, initial, state, final):
        result = objection.review(packet, grant)
        assert (result["currentHandoff"], result["history"]["state"], result["handoff"]) == (
            initial, state, final)
        assert result["history"]["stop"] is (state == "outstanding")
        assert all(value is False for value in result["permissions"].values())
        steps[label] = [initial, state, final]

    def append(packet, grant, item):
        packet["journal"]["events"].append(item)
        # Stand-in for the independently entrusted institution in this synthetic experiment.
        return grant | {"digest": digest(packet["journal"])}

    H, R, Q = "hold-proposal", "human-review", "seek-evidence"
    review("observed", packet, anchor, H, "clear", H)
    refusal("no-current-stop", *pair("clean"))
    refusal("no-register-or-grant", packet | {"journal": None}, None)
    refusal("no-permission", packet, anchor | {"permit": False})
    refusal("expired", packet, anchor | {"through": anchor["on"]})
    refusal("wrong-checkpoint", packet, anchor | {"digest": "a"*64})
    full, full_anchor = pair("many-open")
    refusal("full", full | {"current": packet["current"]}, full_anchor)
    bad, bad_anchor = pair("double-opening")
    refusal("defective", bad | {"current": packet["current"]}, bad_anchor)
    before = deepcopy((packet, anchor))
    item = objection.open_ticket(packet, anchor)
    assert before == (packet, anchor)
    expected = pair("logged-before-loss")[0]["journal"]["events"][0]
    assert re.fullmatch("[0-9a-f]{32}", item["ticket"])
    assert canonical(item) == canonical(expected | {"ticket": item["ticket"]})
    anchor = append(packet, anchor, item)
    review("recorded", packet, anchor, H, "outstanding", H)
    # Same observed stop can be submitted twice. A second valid, fresh ticket can survive.
    duplicate = objection.open_ticket(packet, anchor)
    assert duplicate["ticket"] != item["ticket"]
    again = deepcopy(packet)
    again_anchor = append(again, anchor, duplicate)
    packet["current"]["observations"] = []
    again["current"]["observations"] = []
    review("source-removed", packet, anchor, R, "outstanding", H)
    review("use-denied", packet | {"journal": None}, None, R, "unavailable", Q)
    _, proposal, acceptance, contest = pair("challenged-again")[0]["journal"]["events"]
    proposal["ticket"] = acceptance["ticket"] = contest["ticket"] = item["ticket"]
    anchor = append(packet, anchor, proposal)
    review("pending", packet, anchor, R, "outstanding", H)
    anchor = append(packet, anchor, acceptance)
    review("accepted", packet, anchor, R, "clear", R)
    old_pair = deepcopy((packet, anchor))
    anchor = append(packet, anchor, contest)
    review("challenged", packet, anchor, R, "outstanding", H)
    review("stale-register", old_pair[0], anchor, R, "unavailable", Q)
    review("both-rolled-back", *old_pair, R, "clear", R)
    again_anchor = append(again, again_anchor, proposal | {"seq": 3})
    again_anchor = append(again, again_anchor, acceptance | {"seq": 4, "target": 3})
    review("duplicate-intake-close-one", again, again_anchor, R, "outstanding", H)
    return dict(refused=refused, steps=steps, opening_fields=sorted(item),
                compact_event_bytes=len(canonical(item).encode()))


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]).resolve()), indent=2, sort_keys=True))
