# Why an apparently complete chain was sent back

[Replay guide](README.md) · [繁體中文](README.zh-Hant.md) · [Regression tests](../../../tests/commerce/test_epcis.py)

**One additional withheld document used to turn a known holder disagreement into an ordinary request for evidence.** The importer was erasing an inconvenient fact while trying to represent missing access. The repaired version keeps that fact, suspends two proposed relationships where present and leaves the decision on hold. This is the eighth example below. The first seven concerned the shared evaluator.

These are open engineering tests developed during implementation on 17 December 2026 UTC. The custody reviewer constructed the inputs separately from the common evaluator's author. That author repaired the shared evaluator. The custody reviewer retested the same inputs and repaired the importer. No trade or deployment took place. All permissions were false, including in the failed runs. These tests measure route changes on constructed examples. They supply no estimate of frequency, commercial value, resistance to coordinated falsification or performance on an unseen population.

## Five premature referrals

The [first probe](probes.py) mutates one feature of the fictional export packet at a time. It deliberately simulates two reviewers accepting a changed scope in the last two cases. The production of those test records is confined to the probe. The native import never performs that operation. All five results were originally `human-review`. Each should request more evidence. The [paired rerun](after.json) produced `seek-evidence` on each identical input.

| Input | Missing inference | Response after repair |
| --- | --- | --- |
| `restricted-event` | A known inaccessible observation touches the chain. No content may be inferred from its presence. | Ask an authorized reviewer to determine coverage. The private seal value cannot establish conflict. |
| `restricted-verification` | Two grants disagree about access to the same verification source. | Request clarification. A subsequent refinement distinguishes this ambiguity from unrelated private material alongside a complete visible pair. |
| `pre-observation` | Both attestations were filed before the reported events. | Require review covering the events when available. |
| `ambiguous-order` | Commissioning and dispatch have the same UTC date. An event identifier has no temporal meaning. | Leave sequencing open, even when a stable sort is needed for presentation. |
| `unobserved-move` | The dispatch site differs from the commissioning site without an intervening record. | Reconstruct that movement. A site difference alone does not establish loss. |

[First capture](before.json) came from a working tree during another change. A clean [earlier replay](599a2b7.json) differs only in result digests. We reproduced the first capture with the source set at `70a18e8` and only `wse/commerce/evidence.py` taken from `599a2b7`. This distinction matters because the result includes a digest of the implementation. The [source manifest](../../../wse/commerce/engine.py) fingerprints the shared evaluator. The adapter has its own digest. Keep the original running binary with an archived run.

| Source set | SHA-256 of shared implementation manifest |
| --- | --- |
| `599a2b7` | `98c32406899e88bcabefe80984e80a4290812eaea9c4d47c1ad98c891fe02c8e` |
| First capture, mixed as above | `1f0375a8663d2c727ebe5b2b99b90c8c2991bbd4a72c47f087120b16ff5a417a` |
| `70a18e8`, first repair | `416dd38a1171a0f15a4abd28daff22208ebfc00040b6905b7899b64a6c362e5d` |
| `341bbfe`, follow-up repair | `de03af04ef34d8e4e0b766ff4d4c87befc4b8979ecfe7e4189a0b8b7366549f8` |

## Two conflicts lost despite the first repair

The [next probe](followup.py) produced these [failures at 70a18e8](70a18e8.json). Both [reruns at 341bbfe](retested.json) produced `hold-proposal`.

* In `missing-middle-seal`, the missing dispatch seal masked a disagreement between the commissioning and receiving seals. The first repair returned `seek-evidence`. Compare all available seal identifiers before treating missing ones as the decisive issue. The new finding is `broken-seal`, a code for conflicting records.
* In `premature-replacement`, a premature positive attestation purported to displace a current adverse verification. A later positive record then produced `human-review`. The premature statement lacked a basis to retire the adverse finding. With the adverse record retained, the new finding is `opposed`. Resolve the disputed record with the issuer.

The same first five probes continued to request evidence. The same-source access case now reports `access-ambiguity`, where the first repair had reported `restricted`. Private content does not supply either a positive or a negative observation.

## The importer hid a disagreement

[Admission probe](admission.py) supplies a stock declaration naming the maker as current holder, despite a visible receipt by the depot. Adding one inaccessible delivery changed `hold-proposal` into `seek-evidence` in the [draft run](draft.json). The draft had set the asserted holder to null to express incomplete coverage. That overwrote the disagreement. The [repair run](repaired.json) keeps `maker` and the finding `other-custodian` in both conditions. Both runs use the same engine manifest. The two adapter digests differ. The draft's exact source tree was not archived. The triggering inputs, observed outputs and disallowed transformation are preserved.

The repaired projection retains the submitted stock header, all reviewer records and all visible scan claims. A private or statement-only delivery suspends the proposed `custody` and `warehouse` links where present in the working copy only. The audit records the reasons and digests. Reopen any related stock, warehouse, security, purchase-order or export assessment, and any disclosure relying on the changed custody facts. Preserve historical reviews and obtain a fresh assessment under the applicable terms. This is a conservative response to incomplete access in a single-lot batch. It does not determine lien priority, legal title or contested custody.

## What can be tested again

From the repository root run the following commands. Compare input digests, permissions and handoffs before comparing result digests across builds.

~~~sh
python -m research.commerce.trace.probes
python -m research.commerce.trace.followup
python -m research.commerce.trace.admission
python -m unittest discover -s tests/commerce -p test_epcis.py -v
~~~

The [formal results](../formal/README.md) explain why a supplied conflict dominates a gap. They do not establish that the caller supplied every conflict. All eight failures occurred before that boundary. Two stronger informal claims fail. Perfect agreement cannot prove genuine silicon because copied serials can generate the same transcript. A digest alone cannot prove complete custody because the sender can omit a record before hashing. Neither claim was attempted as a Lean theorem. No formal proof of this adapter or of the physical occurrence is offered.
