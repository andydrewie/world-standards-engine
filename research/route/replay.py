"""Read-only CLI exercise for the public supplier advance. See docs/REPLAY-CONTRACT.md."""
from copy import deepcopy
import subprocess
import sys

from jsonschema import Draft202012Validator, FormatChecker

from wse.records import ROOT, canonical, decode_json, digest, load
from wse.route import RouteError


# Pin this fictional request separately from the file being read. No private inputs.
FIXTURE_SHA256 = "ad03f5496cc5544639b1dbe78e688480adcdcc1c66ed749eacd0cbe6567c34d1"
SCHEMA = Draft202012Validator(load(ROOT / "docs/decision-route-v1.json"), format_checker=FormatChecker())


class Stop(Exception):
    """Only fixed diagnostics should reach the terminal."""


def require(condition, reason):
    if not condition:
        raise Stop(reason)


def receive(request, raw, exit_code=0):
    """Check the CLI envelope and its binding before using a handoff."""
    try:
        reply = decode_json(raw.decode("utf-8"))
        require(SCHEMA.is_valid(reply), "invalid response")
        if exit_code:
            require(reply["version"] == "decision-error/1" and
                    exit_code == (1 if reply["error"] == "engine" else 2), "unexpected exit")
            raise RouteError(reply["error"])
        require(reply["version"] == "decision-route/1", "missing decision")
        require(reply["digest"] == digest(canonical({k: v for k, v in reply.items() if k != "digest"})),
                "result digest mismatch")
        require(reply["workflow"] == request["expectedWorkflow"] == "advance" and
                reply["cutoff"] == request["cutoff"] and
                reply["actionDate"] == request["packet"]["context"]["actionDate"] and
                reply["packetSha256"] == request["expectedPacketSha256"] == digest(canonical(request["packet"])) and
                reply["requestSha256"] == digest(canonical(request)), "request mismatch")
        native = reply["native"]
        review = native["advanceReview"]
        require(native["executionAuthorized"] is False and
                review["executionAuthorized"] is False and
                native["cutoff"] == reply["cutoff"] and
                native["context"]["actionDate"] == reply["actionDate"] and
                native["excludedLater"] + native["excludedLaterSnapshots"] == reply["excludedLater"] and
                all(review[key] == reply[key] for key in ("status", "blocking", "open", "manualSources")),
                "inconsistent advance")
        if "previous" in request:
            require(native["comparison"]["fromCutoff"] == request["previous"] and
                    native["comparison"]["previousAdvanceReview"]["executionAuthorized"] is False,
                    "inconsistent comparison")
        return reply
    except RouteError:
        raise
    except (ValueError, TypeError, KeyError, RecursionError):
        raise Stop("invalid response") from None


def call(request):
    process = subprocess.run([sys.executable, "-B", "-m", "wse.route", "-"], cwd=ROOT,
                             input=canonical(request), capture_output=True, timeout=60)
    require(not (process.stdout if process.returncode else process.stderr), "unexpected output")
    return receive(request, process.stderr if process.returncode else process.stdout, process.returncode)


def rehearse():
    current = load(ROOT / "cases/route/advance.json")
    require(digest(canonical(current)) == FIXTURE_SHA256, "fixture changed")
    first = dict(current, cutoff="2026-12-14")
    del first["previous"]
    middle = dict(current, cutoff="2026-12-15", previous=first["cutoff"])
    earlier, revised, latest = (call(request) for request in (first, middle, current))
    previous = latest["native"]["comparison"].get("previousSha256")
    require(previous and previous == revised["native"].get("visiblePacketSha256"), "comparison mismatch")
    require(latest["blocking"] == ["gross-limit"], "unexpected blocker")

    # A deliberate second evaluation on this build. Never repeat a downstream action.
    retry = call(current)
    require(retry["digest"] == latest["digest"], "different retry result")

    # Lose the last snapshot but keep the caller's original pin.
    stale = deepcopy(current)
    stale["packet"]["context"]["advances"].pop()
    try:
        call(stale)
    except RouteError as error:
        if error.code != "digest":
            raise
    else:
        raise Stop("accepted stale packet")

    # Inject delivery faults into real replies, without altering any saved record.
    for raw, reason in ((canonical(earlier), "request mismatch"), (canonical(latest)[:-1], "invalid response")):
        try:
            receive(current, raw)
        except Stop as error:
            require(str(error) == reason, "unexpected rejection")
        else:
            raise Stop("accepted wrong response")

    for view in (earlier, revised, latest):
        print(f"{view['cutoff']} status={view['status']} handoff={view['handoff']} "
              f"later={view['excludedLater']} open={len(view['open'])}")
    flags = " ".join(f"{key}={str(latest['permissions'][key]).lower()}" for key in ("approve", "execute", "publish"))
    print(f"blocking={latest['blocking'][0]} {flags}")
    print("retry matched on this build (request and result)")
    print("stale packet rejected (exit 2, digest)")
    print("late reply rejected / truncated reply rejected")


def main():
    try:
        rehearse()
    except (RouteError, Stop) as error:
        print(f"Replay stopped / 重播中止 — {error}", file=sys.stderr)
        return 1
    except subprocess.TimeoutExpired:
        print("Local review timed out. 本機審查逾時。", file=sys.stderr)
        return 1
    except (OSError, ValueError, RecursionError):
        print("Check the fixture and local build. 請核對範例檔與本機建置。", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
