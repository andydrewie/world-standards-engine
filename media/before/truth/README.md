# Before You Say Yes · the decision behind LINE-07

A team wants to commit one installation budget for a packaging line in Taiwan. The buyer accepted an earlier process revision. A lower estimate leaves the team with the same question. **Will the buyer accept the revision the partner would actually run?**

This is an illustrative branch of the [production exercise][prepare]. It uses TSMC’s public reporting context. The proposal, site phase, terms, estimates, decisions and dates of the reviews are fictional. No supplier or issuer participated. The terrain, machinery and international freight illustrate the ambition in the [charter][charter]. They make no claim about a real site, shipment, emissions measurement or security assessment.

## What changes on screen

All implementation links use [215845ad][base]. The [native replay](replay.py) supplies scenario deltas to the existing engine. The [four receipts](receipt.json) identify each decision, executable input and validated report. Dates below are knowledge cutoffs in December 2026.

| Cut | Evidence and consequence | Source |
| --- | --- | --- |
| Proposal | LINE-07 starts 15 Jan 2027. First qualified lot due 5 Feb. Partner line ready 3 Feb, water recovery test planned 4 Feb. Both must be ready, leaving one day. | [Inputs][ramp] · [timing][commitment] |
| 12 Dec · fracture | Buyer acceptance for P7 rev B has the same partner, site, dates and pilot batches as the rev C request. Only the revision differs. The attestation has the wrong scope. Consent to C remains unknown. | [Bindings][commitment] · [customer fields][rules] |
| 13 Dec · price | Partner upper estimate falls from TWD 760m to 710m. Low stays 595m on the same 12 Dec price basis. Funding and governance reviews are renewed separately. Buyer acceptance stays unresolved. No plan qualifies. | [Delta](replay.py) · [money][money] |
| XBRL | [Issuer FY2025 20-F][filing] fact f-132, context c-3, CIK 0001046179. Consolidated assets of TWD 7,932,842,500,000 at 31 Dec 2025. An assumed 0.01% screen yields TWD 793,284,250. Assets establish neither cash availability nor signing authority. | [Mapping][money] · [issuer check](issuer-check.json) |
| Alternatives | Single crew exceeds the modeled ordinary limits, including 750 minutes against 720 per day. Staged ramp finishes 16 Feb, eleven days late. Both are blocked. Only eligible plans enter the speed preference. | [Labor review][labor] · [rules][board] · [comparison][commitment] |
| 14 Dec · meeting | Matching buyer review makes the partner the sole eligible plan within scope. A simulated conditional choice requires the process lead to confirm a backup test slot by 10 Jan. No receipt or authority to execute. | [Eligibility][change] · [history][history] |
| 20 Dec · withdrawal | The 4 Feb test falls after 31 Jan and before a proposed 10 Feb extension. Relying on that extension requires two approvals under the modeled facts. The agency **evidence** is withdrawn. Industry evidence and buyer support stand. Only `relay/environment.deadline` reopens, 71 findings stay unchanged and no plan qualifies. The earlier meeting survives. | [Environmental review][env] · [deadline test][board] · [evidence][evidence] |

## What is checked

The [Lean evidence resolver][evidence] receives scoped attestations. The [wire evaluator][wire] applies modeled rules. [Kernel replay](proofs.txt) checked [exact support, withdrawal, historical cutoff and simulated permission][targets] and [eligibility and pre-ranking conditions][change]. Python builds bindings, compares dates and amounts, maps the reported fact, runs the preference comparison and retains the event history. The replay also feeds the later ledger to the earlier cutoff and checks that the decision ID and all alternatives survive unchanged.

People supply the facts and determine which edition, authority, interpretation and contract apply. A standard alone creates no universal legal duty. No theorem authenticates a document, establishes those interpretations, certifies the application or authorizes action.

The model uses a retained processor extract. A separate offline Arelle run checked the pinned original filing, processing 3,565 facts and matching the mapped assets fact including its end-of-day instant, scale 6 and decimals −5. The four [WSE projections][projection] carry simulated statuses and estimates. The native history holds evidence and meeting terms. Publisher files stay outside this package. Follow the [source and taxonomy terms][issuer] before reprocessing or commercial integration.

## Reproduce from the engine checkout

Use the [pinned base][base] with the film source directory alongside it. Set `FILM` to the directory containing this file. Start in the engine root with Python 3.12 and Elan available. The output directory must be new.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence
PYTHONPATH=. python "$FILM/replay.py" --out /tmp/line-07
python -m wse.meeting --resume /tmp/line-07/history.json \
  --head b5cd2ab575d5a4db8b18c6b1baf65a1cfe17b2f2c4bb2d399f3ba0e20af7d1b9 \
  --brief /tmp/line-07/brief.txt --xbrl /tmp/line-07/resumed.zip
cmp /tmp/line-07/resumed.zip /tmp/line-07/v4.zip
sha256sum -c engine/board-proof-targets.sha256 engine/change-proof-targets.sha256
lake env lean --trust=0 --run engine/Audit.lean --board
lake env lean --trust=0 --run engine/Audit.lean --change
```

For the separate issuer check, append `--issuer-cache PATH` to the replay command with an [authorized, provisioned cache][issuer]. Without that flag only the four WSE reports receive fresh XBRL validation. The [build hashes](build.json) identify the production machine’s native evaluators. The replay compares portable semantic receipts independently of host-specific binary hashes.

[base]: https://github.com/andydrewie/world-standards-engine/tree/215845ad3c02b6d6a3ef14c1d5210d9608c983d0
[filing]: https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm#f-132
[prepare]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/docs/PREPARE.md
[charter]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/CHARTER.md
[ramp]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/cases/commitment/ramp.json
[commitment]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/wse/commitment.py
[rules]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/wse/commitment_rules.py
[money]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/wse/board_money.py
[labor]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/research/board/labor.md
[board]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/wse/board_rules.py
[change]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/engine/Wse/ChangeTargets.lean
[history]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/wse/followthrough.py
[env]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/research/board/env.md
[evidence]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/engine/Wse/BoardEvidence.lean
[wire]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/engine/Wse/Wire.lean
[targets]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/engine/Wse/BoardTargets.lean
[projection]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/adapters/board_xbrl/README.md
[issuer]: https://github.com/andydrewie/world-standards-engine/blob/215845ad3c02b6d6a3ef14c1d5210d9608c983d0/adapters/company_ixbrl/README.md
