"""Version clocks for publisher pages. These fields supplement the release dateline."""
from datetime import datetime, timezone
import re


VERSION = re.compile(
    r"(?i)(article:modified_time|article:published_time|published_time|modified_time|"
    r"datePublished|dateModified|lastUpdated)[^2]{0,45}"
    r"(202[0-6]-[0-9]{2}-[0-9]{2}(?:T[0-9:.]+(?:Z|[+-][0-9]{2}:?[0-9]{2})?)?)"
)


def version_metadata(raw):
    """Capture selected publisher field names and values. Use UTC for known offsets."""
    fields = sorted(set(VERSION.findall(raw.decode("utf-8-sig"))))
    result = []
    for name, value in fields:
        dt = datetime.fromisoformat(value)
        day = dt.date() if dt.tzinfo is None else dt.astimezone(timezone.utc).date()
        result.append({"field": name, "value": value, "day": day.isoformat()})
    return result


def version_day(printed, records):
    return max([printed, *(r["day"] for r in records)])
