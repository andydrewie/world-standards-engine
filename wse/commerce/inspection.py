"""Observation times for public-inspection filings, separate from the print series.

Never infer legal effect from a timestamp. No later printed title, final rule
or calendar delta participates in the as-of output. The inspection copy and
its current metadata cannot establish past access or byte identity.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import re

from . import wire
from .wire import need, sha

SOURCE = Path(__file__).resolve().parents[2]/"research/commerce/legal-review/inspection.json"
PIN = "cdc278204a700b9bee7f0c95d3d112dca22e0d078b8e40124f92fb2a81d4d9ce"
VERSION = "inspection-observation/1"
NY, TP = ZoneInfo("America/New_York"), ZoneInfo("Asia/Taipei")
UTC = timezone.utc
FORMAT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:Z|[+-](?:(?:0[0-9]|1[0-3]):[0-5][0-9]|14:00))")


def instant(text):
    need(type(text) is str and FORMAT.fullmatch(text) and not text.endswith("-00:00"),
         "expected ISO date and time with seconds and an explicit UTC offset")
    try:
        dt = datetime.fromisoformat(text).astimezone(UTC)
    except (ValueError, OverflowError):
        raise ValueError("invalid public inspection timestamp") from None
    need("2022-01-01" <= dt.date().isoformat() <= "2026-12-17", "outside the inspection study")
    return dt


def stamps(dt):
    return dict(utc=dt.astimezone(UTC).isoformat().replace("+00:00","Z"),
                eastern=dt.astimezone(NY).isoformat(),taipei=dt.astimezone(TP).isoformat())


def _records():
    raw = SOURCE.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==PIN, "independent public inspection register changed")
    register = json.loads(raw)
    need(register["version"]=="public-inspection/1","unsupported inspection register")
    return register["records"]


def calendar():
    """Preset cutoffs for exploring the experiment. Excluded from the dated report."""
    seconds = timedelta(seconds=1)
    return sorted({stamps(instant(r[field]["utc"])+bias)["utc"]
                   for r in _records() for field in ("filedAt","pdfUpdatedAt")
                   for bias in (-seconds, timedelta(), seconds)})


def _project(now, records):
    roster=[]
    for r in records:
        start = instant(r["filedAt"]["utc"])
        if start>now:
            continue
        number=r["documentNumber"]
        link=r["inspection"]["url"]
        need(re.fullmatch(r"[0-9]{4}-[0-9]+",number)
             and link.split("?")[0] == f"https://public-inspection.federalregister.gov/{number}.pdf",
             "unexpected public inspection identity")
        filed=dict(number=number,title=r["title"],filed=stamps(start),url=link)
        text = instant(r["pdfUpdatedAt"]["utc"])
        if start<=text<=now:
            filed.update(pdfUpdated=stamps(text),question=dict(en=r["earlySignal"],zh=r["earlySignalZh"]),
                         limit=dict(en=r["limit"],zh=r["limitZh"]))
        roster.append(filed)
    roster.sort(key=lambda x:(x["filed"]["utc"],x["number"]))
    out=dict(version=VERSION,observedBy=stamps(now),filings=roster,
             reading="possible-review-only", observedReceipt="unknown", legalEffect="requires-counsel",
             permissions=dict(approve=False,authorize=False,execute=False,publish=False))
    return wire.clean(dict(out,digest=sha(out)))


def review(at):
    return _project(instant(at),_records())
