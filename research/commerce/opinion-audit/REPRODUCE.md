# Reproduce the role objections

Use Python 3.11 or later with its standard library including LZMA. No network, package installation, customer record, project checkout or access token is needed for the offline check. Run these commands inside this directory.

```sh
sha256sum -c package.sha256
python3 -B check.py
python3 -B check.py --details
```

The first command checks the distribution files. The Python program verifies the original and revised captures before reading records. It checks canonical JSON content digests. All baselines and relative paths are local. Keep a trusted copy of the manifest digest separately to detect a rewritten package. No signature verifies authorship.

The corrected review used 32 complete packets in [requests.json.xz](requests.json.xz), each submitted directly to both CLI commands. The role command takes its nested `roles` member. The principal command takes the entire packet. The independent check recalculates ownership on these fully resolved graphs, intersects only current and known assignments with exact proposal and identity digests, compares the [worksheet](slots.tsv), checks both levels of issue reporting and preserves every prior open slot or stop. It checks all false permissions and the original grading. The two scope diagnostics remain ungraded. A separate worksheet comparison of their matches does not change that rule.

## Repeat both commands against a project

From the root of a project containing this package under `research/commerce/opinion-audit`, choose a new private, nonexistent output directory. With this package elsewhere, set `audit` to its local path. The project must supply its own required data and runtime.

```sh
audit=research/commerce/opinion-audit
scratch=$(mktemp -d)
python3 -B "$audit/replay.py" --project . --output "$scratch/replay"
python3 -B "$audit/check.py" --compare "$scratch/replay" --identical
```

The replay records 64 calls to `python3 -B -m wse.commerce` using `role-review -` and `principal-review -`. It preserves full decoded responses as canonical JSON in XZ, including error diagnostics if a command fails, and records selected implementation hashes before and after. Existing output is never overwritten. Compare `--identical` using the exact revised build. Without that option the comparison still checks the frozen conclusions, reports changed modules and says whether the complete response objects are identical. It does not hide a change in implementation digests or reclassify a failed check. Compression can vary across library versions. Equality of report objects compares the uncompressed canonical bodies.

## Provenance and limits

* [frozen.txt](frozen.txt) records the initial expectations and method, 17 December 2026 at 17:58:32 UTC. It is a local chronology, without external timestamp attestation.
* The [original manifest](capture.sha256) SHA-256 is `15eaf0b387a70eadbca934155b4e25c848d8dfac59f1a698b928f7c21c85ba62`. The original [results](results.json) contain implementation hashes and whole-object hashes in addition to each report’s own digest. [construct.py](construct.py) and [score.py](score.py) document the original direct Python API run. They require the original project files. They are unnecessary for the offline comparison. Keep them frozen.
* The hand-coded [role worksheet](slots.tsv) SHA-256 is `a8dffbeafa4884455c81588f46dd9a24e3b4e3522ef7695264d189177770afbc`. It was created on 17 December at 18:03:39 UTC after reading the original results and the additional role policy, before the first run of the revised CLI. It distinguishes an expected assignment match from an already existing independent stop or inquiry.
* The [revised receipt](fee4df6/receipt.json) identifies the code by selected source hashes. The directory uses the build label supplied by the project lead. The original API declared `role-review/1` and `principal-review/1.1`. The subsequent CLI declared `role-review/1.1` and `principal-review/1.2`. Both versions accept the same original packets. The [revised comparison](fee4df6/assessment.json) is regenerated offline and checked on each run.
* The original candidate had already been inspected. These are synthetic regression checks. The protocol contemplates wider review than the old role fields. Identical referral decisions cannot establish actual legal coverage, service provision, privacy permission, source independence or the effects of real-world corrective action.

A second local run from a different working directory without the inherited Python search path reproduced all 64 outputs and the same receipt under Python 3.12.14. Its duplicate scratch data are unnecessary for the distribution. The offline comparison also rejected an in-memory favorable slot substitution and a spurious approval after recomputing their embedded digests. The archived objects remained unchanged.
