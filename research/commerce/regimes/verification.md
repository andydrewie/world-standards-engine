# Reproduce the regulated-action study

[Decision and scope](README.md) · [Source register](sources.json) · [Requirement register](interpretations.json)

The 17 December 2026 study records 108 sources, 151 retrieval receipts, 24 additional XML selection fingerprints and 14 executable finding types. Four receipts cover only stated prefixes of EU texts. The five XML instruments are compared on selected provisions. These counts are inventory and test coverage. They measure neither legal completeness nor confidence in a real transaction.

## Local checks

Run from the repository root with Python 3.12.14 or the project environment. The following checks ran using the standard library. No external service, customer file or credentials are required.

```sh
python3 -B research/commerce/regimes/verify.py
python3 -B research/commerce/regimes/replay.py
python3 -B -m unittest discover -s tests/commerce -p test_regulation.py -v
```

The first checks register structure, date and digest formatting, unique editions, citation integrity and review fields. It cannot authenticate publisher text from metadata alone. The second evaluates the frozen comparisons, verifies the named finding and case outcome, and rejects any authority or execution flag. The third runs the detailed tests, including FAQ 401's five examples, duplicate or disconnected holdings, cycles, exact thresholds, date boundaries, independent adverse facts, unresolved evidence, the three original faults and citations across profile checkpoints.

The 35 cases and six transitions in [expectations.json](expectations.json) predate implementation of the first candidate. Their SHA-256 is `f1bf704e194d4cf36bde9d5d1f529db96b58f9669c2fe1f60f41f53cf22c7ca3`. The comparison order is cases followed by transitions. The result digest uses the ordered result array encoded in UTF-8 as compact JSON with sorted keys, literal Unicode and no trailing newline.

| Archived version 2 run | Result |
|---|---|
| Corrected evaluator SHA-256 | `1f723a465d9f6048a367454da69c707ecd673b41acda738843a8b7674327ec43` |
| Fixed comparisons | 41/41 matched named and overall expectations. 16 blocked, 18 open, 7 supported. No action authorized or executed. |
| Ordered result array SHA-256 | `ed55a30b9552143354b958a11e2ae93c62f0c2e728b63af70e5ef63ee8612198` |
| Unit tests | 11/11 methods passed, including the additional checks above. These overlap the 41 comparisons. |
| Fresh official byte checks | 4/4 matched in the targeted comparison below. The denominator is those four, not all 151. |

These are synthetic conformance tests designed by the research lane. They supply no prevalence, predictive accuracy, practitioner agreement or out-of-sample estimate.

## Preserve the license and notice correction

The [version 3 study](notice.md) reproduces all 41 version 2 results by digest and 21 targeted historical outputs. It documents the license validity failure, dependencies, repair and seven additional passing test methods. The coverage test includes 1,458 combinations across three legs, three destinations, six validity windows and three values each for conditions, refusal and recipient notice. These are structured comparisons. Both the original 11 methods and the 41 frozen expectations still pass. The version 3 evaluator SHA-256 is `b9970e522a7d82e67cd99934a2a7841ad1f96b9ca221dbf0a2b418792e114c94` and the ordered 41-result array digest is `21ebdbd7bae8bd89c05a9a28ca10b93db89872e9b0dc5c9e6020d744eab13fbb`. Version, evidence dependencies, explanations and citations affect the digest even where conclusions agree.

## Preserve the enforcement-guidance correction

The first corrected profile at a50ae2a treated the absence of 3A090.a from one earlier §744.23 paragraph as sufficient to exclude a headquarters question. [amendment.json](amendment.json) freezes six further cases, the superseded evidence and source digests, and the original 41-result array digest. The issue was discovered while comparing testimony with BIS guidance. Version 2 now checks the pre-change link separately under §742.6 and the June FAQ. If either relevant HQ is unknown without another established link, review stays open. A reviewed positive link still needs matching authority. The original six headquarters outputs were all outside. The amended results in order are open, supported, open, open, block and outside. The original 41 expected findings and summaries remain satisfied.

The December FAQ adds a sixth checkpoint on 1 December with no assumption of a new XML edition that day. An earlier information cutoff cannot import that FAQ into the cloud or notice finding. The review exercises both sides of this date and confirms that even a post-FAQ assessment cannot obtain a 90-day reprieve for a new hardware proposal. During the update the crosswalk test caught the obsolete version field. The aligned version and references now pass.

## Preserve a failed result

The initial candidate passed the fixed comparisons but failed additional challenges. The original outputs are unsafe for reliance. [challenges.json](challenges.json) identifies the exact inputs, prior source and full prior response digests. [before-guidance.patch](before-guidance.patch) restores the first correction for analysis. [initial.patch](initial.patch) then reconstructs the initial candidate. Use **separate temporary copies**. Never replace the active evaluator. The patch also captures changes in checkpoint selection, the EEI reminder and the date guard for sanctions. Those edits can affect result digests even where the status stays the same.

| Additional challenge on 15 December | Prior outcome | Corrected consequence |
|---|---|---|
| A license covers the use, but the foreign center refuses or cannot supply adequate evidence | Supported | Independent internal stop in `ear.flags`. Keep the license finding separate. |
| Covered access above the threshold and a matching license, but the center's special diligence is missing | Supported | Open an independent diligence review. |
| Customer appears as its own independently blocked ancestor | Block | Reject the malformed graph. Require direct status and ancestry to be recorded separately. |

Run the following from the recorded corrected revision using GNU patch 2.8. The optional isolated replay checks the prior source's SHA-256 before executing those exact bytes, rechecks all three input and output digests and prints the former dispositions. A copy of the active module passed as the prior source was separately rejected. The three first-pass findings reproduced as supported, supported and block.

```sh
tempdir=$(mktemp -d)
patch -o "$tempdir/v2.py" wse/commerce/regulation.py < research/commerce/regimes/before-notice.patch
patch -o "$tempdir/before.py" "$tempdir/v2.py" < research/commerce/regimes/before-guidance.patch
sha256sum "$tempdir/before.py"
patch -o "$tempdir/regulation.py" "$tempdir/before.py" < research/commerce/regimes/initial.patch
python3 -B research/commerce/regimes/replay.py --prior "$tempdir/regulation.py"
```

The remedy is to invalidate any dependent evaluation of these cases, inspect separate diligence and identity evidence, rerun with current applicable law and preserve prior records. The prior program must never select governing law for a new action.

## Confirm primary text independently

[verify.py](verify.py) accepts a single already decompressed public response on standard input. It makes no network requests and cannot silently replace a digest. For an exact response it rejects extra bytes, a length mismatch or changed SHA-256. For an explicitly marked prefix it can compare only that many leading bytes. Source IDs with dated eCFR receipts require the requested edition. The following four public, read-only checks ran successfully with shell pipeline error checking.

```bash
set -o pipefail
curl --fail --silent --show-error --compressed --max-filesize 50000 'https://www.ecfr.gov/api/versioner/v1/full/2026-11-18/title-15.xml?section=742.6' | python3 -B research/commerce/regimes/verify.py --stdin ear7426 --edition 2026-11-18
curl --fail --silent --show-error --compressed --max-filesize 50000 'https://www.ecfr.gov/api/versioner/v1/full/2026-11-19/title-15.xml?section=742.6' | python3 -B research/commerce/regimes/verify.py --stdin ear7426 --edition 2026-11-19
curl --fail --silent --show-error --compressed --max-filesize 50000 'https://www.ecfr.gov/api/versioner/v1/full/2026-12-15/title-15.xml?section=744.24' | python3 -B research/commerce/regimes/verify.py --stdin ear74424 --edition 2026-12-15
curl --fail --silent --show-error --compressed --max-filesize 900000 'https://www.govinfo.gov/content/pkg/FR-2026-11-19/pdf/2026-23529.pdf' | python3 -B research/commerce/regimes/verify.py --stdin frRemote
```

The responses measured 38,154, 33,421, 9,751 and 433,941 bytes respectively. The FR PDF captures the published pages. Its HTML text view can vary across requests. The eCFR service supplies historical editorial XML. Publication, effectiveness, compliance dates, transit relief, stays, information available to an actor and our later retrieval are separate dimensions. The source register uses null for dates not established or not applicable to the whole record.

[anchors.py](anchors.py) walks the dated XML in document order, joins descendant text and normalizes whitespace. It selects a narrow set of paragraphs or explicit country-table cells and hashes the UTF-8 rows joined by line feeds. A reader can inspect the selection expressions in that file. Each receipt preserves the full digest separately. A stable paragraph fingerprint says nothing about the rest of a changed provision.

| Authority | What the selected rows show |
|---|---|
| `ear7426` | One worldwide paragraph on 18 Nov, then four selected destination and exclusion rows. The four later selections agree on 19 Nov, 20 Nov, 10 Dec and 15 Dec, despite changes to the wider section. |
| `ear7402` | Two selected exception-limit paragraphs changed between 18 and 19 Nov and then agreed across the remaining sample. |
| `ear772` | Two selected definitions on 18 Nov, three including aggregate TPP thereafter. |
| `ear732` | All six selected general customer guidance steps agreed across the five sampled XML dates. |
| `ear740s1` | Five selected rows for four countries agreed on 18 and 19 Nov, 10 and 15 Dec. A new 20 Nov table was not sampled. |

For the unsliced `ear74424` XML the 19 November and 15 December digests match. The program chooses the most recent profile checkpoint available by both the action and the information cutoff, applying the 19 November change only once available. The study carries the selected interpretation between sampled dates. This is an explicit modeling assumption. The sample cannot establish uninterrupted legal continuity, the time of posting during a day, the actual knowledge of any actor or the state of a live party list. Review all intervening notices before operational reliance.

## Update and challenge procedure

1. Record the actor, precise action, relevant zones, document revision, public and private availability dates, observed date, affected party and original reviewer. Preserve prior editions rather than overwriting them.
2. Check the competent publisher's operative law, amendments, corrections, entry-specific measures, stays, exceptions and transition language. Compare both byte digests and material text. Dynamic government pages can change without a change in law. Resolve contradictory dates in a new signed assessment. Track a disputed source as unresolved.
3. Trace the changed source ID to **all** entries in [interpretations.json](interpretations.json), actual cited findings and the upstream or downstream actions that rely on them. Suspend affected reliance. A new date, changed user, revised item, amended license, new applicable list entry or disclosed property interest demands a new assessment.
4. Record proposed interpretive changes and expected affirmative, negative and unknown outcomes before revising code. Have an independent reviewer challenge the sources and transitions. Preserve the previous input, source, code and result digests. Replay both the contemporaneous and later-corrected view. A previous software version cannot reinstate superseded law.
5. Confirm actual professional approval, access permissions, filing capability and unresolved scope before any separate operational decision. This research grants none.

**Limits of the collection.** The record contains public references, concise interpretations, digests and synthetic tests. It includes no mirrored lists, publisher documents or case dossiers. The EU Cellar prefixes were read as English XHTML with the response extent recorded. No technical annex was fully classified. FATF entries pin the issuer's public summaries, not full monographs. Japanese, Taiwanese and Dutch instruments were consulted in the original language without certified translations. The ECRA statutory reference is the 2024 edition. Outstanding UK revisions, the domestic status of later amendments, current local lists, licensing files, customs declarations and private notices require specialist confirmation. Changing HTML, access restrictions or an unavailable source should trigger documented re-verification. No digest confers rights to redistribute a publisher's text.
