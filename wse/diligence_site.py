"""Prepare the public walkthrough from the two fictional fixtures only."""
from .diligence import EXAMPLES, compare
from .records import ROOT, canonical, digest, load

# Narrative and labels are specific to these fictional exhibits.
FIXTURES = {
    'acquisition': '0406db495a8da8028693aa5d9b22170d1a257cff79810fda9f4ecfaa95235329',
    'bond': '75854822d06fdeaa1c6faedccc560cd74732aa2c0bf0dc01bed73f218adfcb85',
}
DATES = ('2026-12-14', '2026-12-15', '2026-12-17', '2026-12-18')


def page():
    book = {}
    for case in ('acquisition', 'bond'):
        packet = load(EXAMPLES / (case + '.json'))
        if packet['case'] != case or digest(canonical(packet)) != FIXTURES[case]:
            raise ValueError('Unexpected example')
        results = [compare(packet, date, DATES[i - 1] if i else None)
                   for i, date in enumerate(DATES)]
        # Prose describes these particular exhibits. Do not silently reuse it
        # if the published example or the decision path changes.
        if ([r['status'] for r in results] != ['investigate', 'hold', 'human-review', 'investigate']
                or any(r['executionAuthorized'] for r in results)):
            raise ValueError('Review copy and example before publishing')
        book[case] = dict(packet=packet, results=results)
    src = (ROOT / 'apps/diligence/index.html').read_text(encoding='utf-8')
    return src.replace('@@DATA@@', canonical(book).decode().replace('<', r'\u003c'))
