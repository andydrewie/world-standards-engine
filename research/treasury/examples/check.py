"""Verify saved fictional records and generated reader panels offline with the standard library."""
from collections import Counter
from copy import deepcopy
from datetime import date
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re

from apps.treasury.public_site import assets

HERE = Path(__file__).resolve().parent
RIGHTS = {"approve": False, "execute": False, "publish": False}
REVIEW, HOLD, ASK, RESET = "human-review", "hold-proposal", "seek-evidence", "reassess"


def require(ok, name):
    if not ok:
        raise ValueError(f"Check failed for {name}")


def canon(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def digest(data):
    return sha256(canon(data)).hexdigest()


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON name")
    return dict(pairs)


def parse(blob):
    return json.loads(blob, object_pairs_hook=unique)


def record(item):
    require(item["digest"] == digest({k: v for k, v in item.items() if k != "digest"}), "record digest")
    if item["version"] != "transfer-review/1" or "permissions" in item:
        require(canon(item.get("permissions")) == canon(RIGHTS), "missing or forbidden permission")


def read_records():
    files = {p.name: p for p in HERE.glob("*.json")}
    entries = [s.split("  ", 1) for s in (HERE / "SHA256SUMS").read_text().splitlines()]
    require(len(entries) == len(files) == 27 and {name for _, name in entries} == files.keys(), "manifest")
    records = {}
    for checksum, name in entries:
        path = files[name]
        require(not path.is_symlink(), name)
        raw = path.read_bytes()
        require(sha256(raw).hexdigest() == checksum, name)
        records[path.stem] = parse(raw)
    return records


def check_records(data):
    # Expected handoff, open items, required holds and assigned tasks per case.
    expected = {
        'initial': (REVIEW, 0, 0, 0), 'change': (ASK, 12, 0, 8), 'limit': (HOLD, 14, 1, 11),
        'cap': (ASK, 14, 0, 10), 'original-amount': (ASK, 14, 0, 10), 'seller': (HOLD, 11, 1, 10),
        'renewed': (REVIEW, 0, 0, 0), 'conflict': (HOLD, 0, 1, 1), 'withdrawn': (ASK, 1, 0, 1),
        'history': (RESET, 0, 0, 0)}
    for k, target in expected.items():
        q = data[k + '.request']
        r = data[k + '.result']
        record(r)
        record(r['base'])
        require(r['requestSha256'] == digest(q), k + ' request')
        require(r["base"]["requestSha256"] == digest(q["request"]), k + " underlying request")
        native = r["base"]["native"]
        require(native["executionAuthorized"] is False and native["advanceReview"]["executionAuthorized"] is False,
                k + " native authority")
        cutoff = q["request"]["cutoff"]
        require(r["cutoff"] == r["base"]["cutoff"] == native["cutoff"] == cutoff, k + " cutoff")
        dated = [a for a in q["request"]["packet"]["context"]["advances"] if a["recordedOn"] <= cutoff]
        require(native["context"]["advances"] == dated, k + " visible advances")
        require(native["advanceReview"]["exposure"] == r["exposure"], k + " exposure")
        require(all(r["exposure"][field] == amount for field, amount in dated[-1]["exposure"].items()),
                k + " supplied amounts")
        tasks = r['followUp']['matters']
        actual = (r['handoff'], len(r['open']), len(r['blocking']), len(tasks))
        require(actual == target, k)
        require(canon(r['permissions']) == canon(RIGHTS) == canon(r['base']['permissions']), k + ' rights')
        require(r['followUp']['historicalOnly'] == r['historicalOnly'] == (k == 'history'), k + ' historical')
        require(len(r['checks']) == len(r['base']['native']['findings']) == 12, k + ' checks')
        require(Counter(x['id'] for m in tasks for x in m['reasons']) == Counter(r['open'] + r['blocking']), k + ' tasks')
        require(not r['manualSources'], k + ' manual')
    require(data['history.result']['status'] == REVIEW, 'prior record')
    for k, supported in [('initial', 12), ('change', 5), ('limit', 3)]:
        b = data[k + '.result']['base']
        require(sum(x['evaluation'] == 'satisfied' for x in b['native']['findings']) == supported, k + ' supported')
    limit = data['limit.result']
    for k, advance in [('limit', 5000000), ('cap', 4000000), ('original-amount', 2500000), ('seller', 5000000)]:
        r = data[k + '.result']
        e = r['exposure']
        require((e['advanceMinor'], e['existingMinor'], e['limitMinor'], e['currency']) == (advance, 6000000, 10000000, 'USD'), k + ' terms')
        require(e['grossMinor'] == advance + 6000000 and e['minimumExcessMinor'] == max(0, advance - 4000000), k + ' gross')
        require(e['claimedGuaranteeMinor'] == 5000000 and e['guaranteeCreditedMinor'] == 0, k + ' guarantee')
    payment = data['limit.request']['request']['packet']['context']['advances'][-1]
    recorded = {f: payment[f] for f in ['accountToken', 'beneficiaryId', 'instructionRef', 'recordedOn']}
    recorded.update({f: limit['exposure'][f] for f in ['advanceMinor', 'currency', 'grossMinor', 'limitMinor', 'minimumExcessMinor']})
    for day, route in [('16', HOLD), ('17', RESET)]:
        rc = data['receipt.' + day]
        record(rc)
        require(rc['reviewedOn'] == '2026-12-' + day and rc['handoff'] == route and rc['savedHandoff'] == HOLD, day)
        require(rc['historicalOnly'] is (day == '17') and rc['savedStatus'] == limit['status'], day + ' history')
        require(rc['staleReasons'] == (['different-review-day', 'different-statement-day'] if day == '17' else []), day + ' reasons')
        require(rc['savedPayment'] == recorded and all(rc[k] == limit[k] for k in
            ['actionDate', 'cutoff', 'fileSha256', 'requestSha256']), day + ' payment details')
        require(rc['savedResultSha256'] == limit['digest'] and rc['statementSha256'] == digest(data['register']), day + ' binding')
        require(rc['blocking'] == limit['blocking'] == ['gross-limit'] and rc['open'] == limit['open'], day + ' preservation')
    for kind, routes in [('lot', [HOLD, REVIEW, ASK]), ('capacity', [HOLD, ASK, REVIEW])]:
        previous = None
        for i, dates in enumerate(['15-16', '16-17']):
            x = data[kind + '.' + dates]
            record(x)
            for stage, number in zip(("previous", "current"), dates.split("-"), strict=True):
                record(x[stage])
                request = parse((HERE.parent / "transfer" / f"{kind}-{number}.json").read_bytes())
                require(x[stage]["requestSha256"] == digest(request), kind + " " + stage + " request")
            require([x[t]['handoff'] for t in ['previous', 'current']] == routes[i:i + 2], kind)
            require(canon(x['previous']['permissions']) == canon(x['current']['permissions']) == canon(RIGHTS), kind + ' rights')
            if previous is not None:
                require(previous == x['previous'], kind + ' continuity')
            previous = x['current']


def translated_records(panels, data):
    """Reconcile text in HTML with JSON without evaluating any case."""
    def flatten(s):
        return ' '.join(unescape(re.sub('<[^>]+>', ' ', s)).split())
    def normalize(s):
        return ' '.join(s.split())
    def textfields(s):
        return [normalize(unescape(t)) for t in re.split(r'<[^>]+>', s) if t.strip()]
    def day(iso, lang):
        d = date.fromisoformat(iso)
        mon = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[d.month - 1]
        return [f'{d.day:02} {mon} {d.year}', f'{d.year} 年 {d.month} 月 {d.day} 日'][lang]
    language = {
        'matched': ('Supported', '有佐證'), 'supported': ('Supported', '有佐證'),
        'conflict': ('Disputed', '有爭議'), 'block': ('Hold', '暫緩'),
        'wrong-scope': ('Different terms', '不適用於本次條件'),
        'open': ('Open', '待查'), 'withdrawn': ('Withdrawn', '已撤回')}
    instruction = {REVIEW: ['Refer for review', '送交權責人員審查'], RESET: ['Reassess the file', '重新審查檔案'],
                 ASK: ['Get more evidence', '補齊佐證'], HOLD: ['Hold the advance', '暫緩預付']}
    rows = tasks = 0
    keys = {k.split('.')[0] for k in data if k.endswith('.result')}
    for n in (0, 1):
        versions = panels[n]
        require(set(versions) == keys and len(keys) == 10, 'reader cases')
        for name, (cover, brief, checks, documents) in versions.items():
            r = data[name + '.result']
            native = r['base']['native']
            proposed = native['context']['advances'][-1]
            reference = r['exposure']
            # The instruction can recur in explanatory copy. Check the exact
            # heading and owner independently, never by substring on the panel.
            for pattern, val in (
                (r'<h2>(.*?)</h2>', instruction[r['handoff']][n]),
                (r'<p class="wording">(.*?)</p>', r['nextStep'][n]),
                (r'<p class="owner">[^<]*<strong>(.*?)</strong></p>', r['owner'][n])):
                require([flatten(t) for t in re.findall(pattern, cover, re.S)] == [normalize(val)], (name, 'cover', val))
            flags = [flatten(v) for v in re.findall(r'<div class="flag">(.*?)</div>', cover, re.S)]
            require(len(flags) == 1 and flags[0].endswith(day(r['cutoff'], n)), (name, 'cutoff'))
            identity = cover.split('<div class="identity">', 1)[1]
            require([flatten(t) for t in re.findall(r'<b>(.*?)</b>', identity, re.S)] == [
                proposed['beneficiaryId'], proposed['accountToken'], proposed['instructionRef'], day(r['actionDate'], n)], (name, 'identity'))
            money = [reference[k] for k in ('existingMinor', 'advanceMinor', 'grossMinor', 'limitMinor')]
            amounts = [int(s.replace(',', '')) * 100 for s in re.findall(r'<b>\$([0-9,]+)</b>', cover)]
            require(amounts == money, (name, 'amounts'))
            counters = [sum(x['evaluation'] == 'satisfied' for x in native['findings']),
                      sum(x['state'] == 'supported' for x in r['checks']), len(r['blocking']), len(r['open'])]
            require([int(v) for v in re.findall(r'<strong[^>]*>([0-9]+)(?: / 12)?</strong>', brief)] == counters, (name, 'totals'))
            require(r['digest'] in documents and r['requestSha256'] in documents, (name, 'printed fingerprints'))
            summary = parse(unescape(re.search(r'<pre[^>]*>(.*?)</pre>', documents, re.S)[1]))
            require(canon(summary) == canon({k: r[k] for k in ("version", "cutoff", "status", "handoff",
                                                               "historicalOnly", "blocking", "permissions")}),
                    (name, "machine summary"))
            require(re.findall(r'data-download="([^"]+)"', documents) == [name + ".request", name + ".result"],
                    (name, "matching downloads"))
            details = re.findall(r'<details class="rule">(.*?)</details>', checks, re.S)
            findings = sorted(native['findings'], key=lambda x: x['locator'])
            require(len(details) == 24 and len(findings) == len(r['checks']) == 12, (name, 'row count'))
            for row, f in zip(details[:12], findings, strict=True):
                review = f['evidenceReview']
                fields = textfields(row)
                require(fields[:3] == [f['locator'].split()[0], normalize(f['question'][n]), language[review['fit']][n]], (name, 'condition', f['locator']))
                if f['nextStep']:
                    require(fields[3] == normalize(f['nextStep'][n]), (name, 'native action'))
                for e in review['latest']:
                    require(all(normalize(v) in flatten(row) for v in (e['ref'], e['reviewer'], day(e['recorded'], n))), (name, 'reference'))
                rows+=1
            for row, f in zip(details[12:], r['checks'], strict=True):
                fields = textfields(row)
                require(fields[:5] == [f['clause'].split()[-1], normalize(f['title'][n]),
                        language[f['state']][n], normalize(f['reason'][n]), normalize(f['owner'][n])], (name, 'buyer item', f['id']))
                require(normalize(f['nextStep'][n]) in flatten(row) and all(normalize(k) in flatten(row) for k in f['refs']), (name, 'buyer sources'))
                rows+=1
            work = re.findall(r'<li>(.*?)</li>', checks, re.S)
            for item, task in zip(work, r['followUp']['matters'], strict=True):
                require(textfields(item) == [normalize(task['owner'][n]), normalize(task['request'][n]),
                    normalize(' · '.join(x['clause'] for x in task['reasons']))], (name, 'task'))
                tasks+=1
    require(rows == 480 and tasks == 102, 'bilingual correspondence')


def presentation(data):
    # Parse the data literal without executing the JavaScript. Only treasury examples belong here.
    files = assets()
    literal = files["reader-data.js"].decode()
    payload = re.fullmatch(r'const savedReview=\{id:"([0-9a-f]+)",records:(.*)\}\s*', literal, re.S)
    require(payload, "reader data")
    panels, records = parse(payload[2])
    public = {k: v for k, v in data.items() if k.endswith((".request", ".result"))}
    public.update({k: data[k] for k in ("receipt.16", "receipt.17", "register")})
    require(canon(public) == canon(records) and len(panels) == 2, "reader records")
    for lang, name in enumerate(("index.html", "zh-Hant.html")):
        page = files[name].decode()
        require(f'data-release="{payload[1]}"' in page and f'reader-data.js?v={payload[1]}' in page, name)
        require(all(part in page for part in panels[lang]["limit"][:2]), name + " static fallback")
        desk = page.split('<div data-content="desk" hidden>', 1)[1].split('<div data-content=', 1)[0]
        for day in ("16", "17"):
            comparison = records["receipt." + day]
            require(comparison["nextStep"][lang] in unescape(desk) and f'data-download="receipt.{day}"' in desk,
                    (name, day, "comparison"))
    translated_records(panels, records)
    return panels


def reject(reason, check, *args):
    try:
        check(*args)
    except ValueError as exc:
        require(reason in str(exc), f"unexpected failure instead of {reason}: {exc}")
    else:
        raise AssertionError(f"Undetected change to {reason}")


def negatives(data, panels):
    """Mutate disposable copies after the file hashes pass. Renew digests to challenge semantic checks."""
    reject("duplicate JSON name", parse, '{"name":1,"name":2}')
    reject("record digest", record, dict(data["limit.result"], handoff = REVIEW))
    reject("limit request", check_records, {**data, "limit.request": data["cap.request"]})
    original = data["receipt.17"]
    for key, replacement, reason in (
        ("permissions", dict(RIGHTS, execute = True), "forbidden permission"),
        ("permissions", dict(RIGHTS, execute = 0), "forbidden permission"),
        ("handoff", REVIEW, "17"),
        ("savedPayment", dict(original["savedPayment"], beneficiaryId = "other-party"), "payment details"),
        ("savedPayment", dict(original["savedPayment"], advanceMinor = 4_000_000), "payment details"),
        ("staleReasons", [], "reasons"),
        ("historicalOnly", False, "history"),
        ("statementSha256", data["limit.result"]["digest"], "binding"),
    ):
        modified = {**original, key: replacement}
        modified["digest"] = digest({k: v for k, v in modified.items() if k != "digest"})
        reject(reason, check_records, {**data, "receipt.17": modified})

    for lang, panel, before, after, reason in (
        (0, 0, "$110,000", "$11,000", "amounts"),
        (1, 0, "暫緩預付", "可以執行", "cover"),
        (1, 2, "不適用於本次條件", "有佐證", "condition"),
        (0, 2, "A08 · recourse", "A01 · identity", "task"),
        (1, 3, "limit.result", "history.result", "matching downloads"),
    ):
        edited = deepcopy(panels)
        fragment = edited[lang]["limit"][panel]
        require(before in fragment, reason + " control")
        edited[lang]["limit"][panel] = fragment.replace(before, after, 1)
        reject(reason, translated_records, edited, data)


def main():
    data = read_records()
    check_records(data)
    print("PASS 10 saved treasury pairs, two comparisons, one register and four non-payment transitions")
    panels = presentation(data)
    print("PASS 20 summaries, 480 detail rows and 102 follow-up entries in English and Traditional Chinese")
    negatives(data, panels)
    print("PASS 16 deliberate inconsistencies rejected")


if __name__ == "__main__":
    main()
