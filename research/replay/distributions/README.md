# Why did the cash field differ from the earnings movement?

A meeting preparer comparing two figures would see five differences in 25 distributions by the 20 listed issuers. Each difference can be reconciled once the team checks the other security classes and the source of the cash. This is a useful document check before asking for corrections. **No avoided loss or historical intervention by WSE is established.**

## Evidence and time

[Financial Supervisory Commission, Securities and Futures Bureau (金融監督管理委員會證券期貨局), dataset 31612](https://data.gov.tw/dataset/31612), via [TWSE OpenAPI](https://openapi.twse.com.tw/v1/opendata/t187ap45_L), [Open Government Data License Taiwan 1.0](https://data.gov.tw/license). WSE selected fields, matched securities and calculated differences. Keep this attribution with derivatives. These data rights do not cover the linked issuer documents or establish a project license.

The [snapshot](snapshot.json) retains fields 0–21 in native order from 34 of 1,280 returned rows. The government catalog specifies the same 24 ordered columns and references the [OpenAPI specification](https://openapi.twse.com.tw/v1/swagger.json). We omitted charter extracts and remarks. The 25 ordinary rows include four quarters for TSMC and two half-years each for MediaTek and Quanta. The other nine rows are distinct securities. Treat the five companies and their distributions separately. Consolidated earnings or a subsidiary's cash cannot stand in for these listed issuers.

- The TWSE table date is 11 December 2026. The response was observed 12 December 2026. Use that later cutoff for this evidence. The board date and any shareholder date describe the reported process. They cannot establish when all values first became public or what was in a pre-meeting packet.
- Match the four-digit security code and exact short Chinese name to [issuer identities](../../board/entities.json). The name in English and business ID come from that roster. Keep 14 board resolutions (董事會決議) and 11 shareholder confirmations (股東會確認) distinct. A blank shareholder date remains unknown. A cash amount of zero, such as Quanta's first half of 2026, is an observed amount.
- Candidate classes share a four-digit prefix. Accept only reviewed codes and names in the snapshot's class mapping. Match table date, year, period label, dates, series, board date, shareholder date, resolution stage and earnings fields 10–13. Count those common earnings fields once. Recheck the class mapping on any revision. See the independent [industrial issuer documents](../bridges/industrial.md) and [financial holding evidence](../bridges/banks.md) for corroboration and gaps.

## Reconcile in whole TWD

The first difference is distributable earnings (12) less closing undistributed earnings (13) less ordinary cash (17). Deduct the separate class cash totals (17) sourced from earnings in this schedule. Add back ordinary cash sourced entirely from capital surplus (16 positive, 14 and 15 zero). The resulting amount is a reconciliation diagnostic. Mixed capital sources stay unknown. No stock distributions (21) or legal reserve cash (15) appear in these rows. Do not reuse this arithmetic unchanged for other funding arrangements.

| Code | First difference | Deduct class cash | Add capital surplus cash | Remaining |
| --- | ---: | ---: | ---: | ---: |
| 1101 | −5,589,295,394 | 405,250,000 | 5,994,545,394 | 0 |
| 2002 | 53,575,199 | 53,575,199 | 0 | 0 |
| 2881 | 3,964,130,961 | 3,964,130,961 | 0 | 0 |
| 2882 | 3,701,376,074 | 3,701,376,074 | 0 | 0 |
| 2891 | 1,251,977,880 | 1,251,977,880 | 0 | 0 |

A zero confirms the arithmetic for these fields. Authority, legal reserves, liquidity, the final share register and bank settlement still require separate evidence. For a changed class allocation, seek the approved appropriation schedule and matching resolutions before revising the brief. A remaining discrepancy would justify an inquiry. It cannot be counted as a loss.

## Reproduce

From the repository root, run `python -m wse.distributions` and `python tests/replay/distributions.py`. For a second check against the original response bytes, run `python -m wse.distributions --original /tmp/div-replay.json` using your local copy's path. The live API changes. A different response needs a new dated snapshot.

The receipt pins response SHA-256, size, ETag, HTTP dates, dataset reference and zero-based row positions. Per-row SHA-256 covers the complete original object encoded by `wse.records.canonical` in UTF-8 including fields intentionally omitted here. The optional check reselects every candidate in the raw response and compares all retained values. Offline replay checks the retained projection digest and the ordered roster of code, short name, English name and business ID. It cannot independently recover omitted fields. The calculation and tests are Python arithmetic outside the Lean proof boundary.
