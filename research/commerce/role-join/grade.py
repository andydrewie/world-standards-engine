"""Check frozen dispositions and retain diagnostic differences at each layer."""
from collections import Counter, defaultdict

from cases import COLUMNS, digest

ROUTES = {"hold-proposal": "H", "human-review": "R", "seek-evidence": "Q", "reassess": "T"}
STATES = {"block": "H", "open": "Q", "supported": "R"}
SHORT = {v: k for k, v in COLUMNS.items()}
RIGHTS = {"approve", "authorize", "execute", "publish"}


def expected_slot(key, col):
    return "H" if col in key["holds"] else "Q" if col in key["asks"] else "R"


def tier_labels(graph):
    """Additional trace diagnostic. Propagate increments by breadth-first round."""
    book = defaultdict(Counter)
    for row in graph["stakes"]:
        book[row["owner"]][row["entity"]] += row["bps"]
    levels = {owner: 0 for owner in graph["blocked"]}
    current, arrived, step = set(levels), Counter(), 0
    while current:
        step += 1
        for org in current:
            arrived.update(book[org])
        current = {org for org in arrived if arrived[org] >= 5000 and org not in levels}
        levels.update(dict.fromkeys(current, step))
    return levels


def score(raw, packets, manifest):
    errors, notes = defaultdict(list), Counter()
    table = defaultdict(Counter)
    per_slot = Counter()
    aliases = Counter()
    by_name = {}

    def require(name, test, reason):
        if not test:
            errors[name].append(reason)
            notes["failed." + reason.split()[0]] += 1

    def record(axis, expected, actual):
        table[axis][expected + ">" + actual] += 1
        if expected != actual:
            require(name, False, f"{axis} {expected}>{actual}")

    def mapping(keys):
        return sorted(SHORT[k] for k in keys)

    for packet, row, observed in zip(packets, manifest, raw["observations"], strict=True):
        name = row["name"]
        if observed["name"] != name or digest(packet) != row["packetSha256"]:
            raise ValueError("ordered manifest mismatch", name)
        by_name[name] = observed
        key, minus = row["key"], row["withoutJoin"]
        r, principal = observed["role"], observed["principal"]
        for desk, reply in (("role", r), ("principal", principal)):
            if "error" in reply:
                code = "X" if reply["error"] == "ValueError" and not reply["mutated"] else "!"
            else:
                code = ROUTES[reply["handoff"]]
            record(desk, key[desk], code)
            table["noJoin." + desk][key[desk] + ">" + minus[desk]] += 1
            notes["differsFromNoJoin." + desk] += int(code != minus[desk])
        if key["role"] == "X":
            notes["malformed"] += 1
            continue
        notes["valid"] += 1
        order = r["merchant"]
        file = packet["roles"]
        m = file["merchant"]
        record("merchant", key["merchant"], ROUTES[order["handoff"]])
        require(name, r["merchantHandoff"] == principal["merchantHandoff"] == order["handoff"], "order-carried")
        require(name, principal["roleHandoff"] == r["handoff"], "role-carried")
        require(name, order["retrospective"] is (m["asOf"] > m["actionDate"]), "retrospective")
        for view in (order, r, principal):
            rights = view["permissions"]
            require(name, set(rights) == RIGHTS and all(v is False for v in rights.values()), "authority")
            require(name, view["disclosure"]["audience"] == "internal-review" and
                    view["disclosure"]["default"] == "withhold", "disclosure")
            notes["permissionVectors"] += 1
        issues = principal["earlierIssues"]
        require(name, set(r["slots"]) == set(SHORT), "slot-set")
        require(name, mapping(r["blocking"]) == mapping(issues["roleStops"]) == key["holds"], "stop-list")
        require(name, mapping(r["open"]) == mapping(issues["roleOpen"]) == key["asks"], "inquiry-list")
        require(name, r["unplacedReviews"] == issues["unplaced"] == key["unplaced"], "unplaced")
        require(name, issues["merchantStops"] == order["blocking"] and issues["merchantOpen"] == order["open"],
                "order-issues")
        require(name, r["reproducibility"]["requestSha256"] == digest(file), "input-hash")
        notes["slotsWithInquiries"] += len(key["asks"])
        notes["slotsWithInquiryAndHold"] += len(set(key["asks"]) & set(key["holds"]))
        for col, slot_id in COLUMNS.items():
            slot = r["slots"][slot_id]
            proposed, actual = expected_slot(key, col), ROUTES[slot["handoff"]]
            table["slot"][proposed + ">" + actual] += 1
            if proposed != actual:
                per_slot[col] += 1
                require(name, False, f"slot {col} {proposed}>{actual}")
            alt = expected_slot(minus, col)
            table["noJoin.slot"][proposed + ">" + alt] += 1
            notes["differsFromNoJoin.slot"] += int(alt != actual)
            require(name, STATES[slot["state"]] == actual, f"state-route {col}")
            require(name, bool(slot["blocking"]) == (actual == "H"), f"stop-reason {col}")
            require(name, bool(slot["open"]) == (col in key["asks"]), f"open-reason {col}")
            active = sorted(x["id"] for x in file["fields"] if x["field"] == slot_id and
                            x["known"] <= m["asOf"] and x["from"] <= m["actionDate"] <= x["through"])
            require(name, sorted(slot["active"]) == active, f"active {col}")
        if any(expected_slot(key, c) != ROUTES[r["slots"][s]["handoff"]] for c, s in COLUMNS.items()):
            notes["wrongSlotPackets"] += 1
        if key["matches"]:
            notes["matchPackets"] += 1
        notes["matchRecords"] += len(key["matches"])
        levels = tier_labels(m["regulatory"]["ownership"])
        for text in key["matches"]:
            aliases[str(levels[text.split("=")[1]])] += 1
        expected = [(s[0], *s.split("=")) for s in key["matches"]]
        direct = [(SHORT[k], e) for k, slot in r["slots"].items() for e in slot["blocking"]
                  if e.get("code") == "separate-party-review"]
        carried = [(SHORT[e["slot"]], e) for e in issues.get("separateParties", [])]
        for desk, hits in (("role", direct), ("principal", carried)):
            disclosed = sorted((col, issue["field"], issue["alias"]) for col, issue in hits)
            require(name, disclosed == sorted(expected), desk + "-match")
            notes[desk + ".correctMatchDetails"] += sum((Counter(expected) & Counter(disclosed)).values())
            for col, issue in hits:
                require(name, issue["tier"] == levels.get(issue["alias"]) and issue["owner"] == "Sanctions counsel",
                        "match-route " + col)
        if row["pairedWith"]:
            notes["timingOrAccessPairs"] += 1
            other = by_name[row["pairedWith"]]
            require(name, r["asKnownComparison"] == other["role"]["asKnownComparison"], "role-pair")
            require(name, principal == other["principal"], "principal-pair")
            notes["roleReceiptDifferences"] += int(r["digest"] != other["role"]["digest"])
        checks = {x["id"]: x for x in order["checks"]}
        required = {x["id"] for x in m["links"]}
        present = {x["link"] for x in m["evidence"] if x["role"] == "verifier"}
        for missing in required - present:
            notes["omittedProofs"] += 1
            require(name, checks[missing]["state"] == "open", "proof-gap " + missing)
        for decision in checks.values():
            if decision.get("unresolvedPremises"):
                require(name, decision["state"] not in ("outside", "supported"), "unproven " + decision["id"])
                text = decision["explanation"]
                if "A reviewed license covers" in text or "proceeds under a current matching license" in text:
                    notes["favorableSentenceWithOpenPremise"] += 1
        if checks["license"]["state"] == "supported" and m["regulatory"]["licenseMatches"] is False:
            notes["corroboratedAbsences"] += 1
            notes["explicitlyNamedAbsences"] += int("no matching license" in checks["license"]["explanation"])
        notes["technicalConditionsInPrincipal"] += int(any("technical screens are conditional" in text
                                                for text in principal["assumptions"]))
        notes["technicalConditionsInOrder"] += int(any("technical screens are conditional" in text
                                            for text in order["regulation"]["additionalReview"]))
        technical = {x["id"]: x["state"] for x in principal["technical"]}
        require(name, technical == {topic: checks[topic]["state"] for topic in
                                    ("ear.hq", "ear.cloud", "ear.notice", "ear.permission")}, "technical-carried")
    return dict(revision=raw["revision"], design=raw["design"], counts=dict(notes),
                expectedToObserved={axis: dict(values) for axis, values in table.items()},
                incorrectSlots=dict(per_slot), requiredMatchesByTier=dict(aliases), discrepancies=dict(errors))
