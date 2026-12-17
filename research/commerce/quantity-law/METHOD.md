# What the comparison verifies

Private exploratory check, 17 December 2026. Read [the note](NOTE.md) first. [sources.json](sources.json) records 94 successful official-source receipts, 50 locators and 29 non-successful HTTP responses. The latter supply no substantive evidence. A source code such as `TOL` points to `passages.TOL`, which points to `sources` by `receipt` and `id`. Each receipt records the source URL, retrieval time UTC, status, MIME type, byte count and SHA-256. The eCFR point-in-time URL supplies the edition date. Snapshot date, legal effectiveness, announced enforcement practice and actual license term are separate facts.

## Recheck

Run locally with Python 3 and no network.

```sh
python3 -B verify.py
python3 -B verify.py --list
```

The offline check binds the JSON to a fixed digest in the script, validates the inventory, date fields, selectors and comparison membership. It does not authenticate the government publisher, rule out joint replacement of both files, or verify legal scope.

With previously retrieved primary payloads in a private directory, each named exactly by ID, run the following.

```sh
python3 -B verify.py --raw /path/to/primary-payloads
```

This stronger replay ran successfully against all selected original payloads. It checks the exact body hashes, recomputes XML text comparisons and Federal Register byte spans, and checks selected wording changes. PDF locators were read manually. The dated evidence is a local observation. Later API or HTML results can change even for static legal content. Byte drift requires review and does not by itself prove a legal change.

For a separately authorized fresh public-source replay, `retrieve.py` accepts only the exact source rows emitted by `verify.py --list`, including subsets. It uses curl, must run from a **new, empty, private** directory under /dev/shm named quantity-law with mode 0700, and never follows redirects. Files remain there. Avoid fetching mutable endpoints when exact historical bytes are required and unavailable. Keep failures separate. The compact packet contains no government originals.

## Scope and limits

- `titles` reported Title 15 up to date on 15 December 2026. Federal Register official front matter and Reader Aids on 16 and 17 December (`frfront16`, `frfront17`, `frdec16`, `frdec17`) plus secondary index checks (`frnew`, `frnewc`) showed no intervening change material to these clauses. Agency filters can miss documents. This is not an independent compilation through the 17th, a complete historical search or a continuing alert.
- The eCFR is editorial. GovInfo annual Title 15 CFR editions revised 1 January 2025 and 2026 were checked against the corresponding eCFR dates. **48** section pairs (24 per year) matched on the defined paragraph projection. `groupComparison` groups **264** dated observations in **26** sections or supplements by projected SHA-256. The groups use different dates and make no claim about unsampled days. Three groups for §750.7 reflect the term wording. Section-wide changes do not establish changes to every subparagraph. The observed controls in §§748.4, 748.10, 750.11, 758.4 and 740.10 had one projected text each across the sampled dates. §750.7(f) was checked separately for its joint quantity and value language. The source list retains eCFR version metadata (`v*`) for date discovery only.
- XML projection takes P descendants in order, excluding GovInfo SECTION/EDNOTE. It concatenates text, removes whitespace and hashes UTF-8 bytes. It can miss a structural, formatting, whitespace, table or numbering change. P offsets are zero-based and inclusive. FR excerpt hashes use raw bytes split on LF and selected one-based inclusive lines. The original row contents are joined with a single LF, without adding a final LF. Full document hashes are primary. Individual paragraphs, surrounding qualifications and the dated amendments still require human reading.
- No literal word stem `decrement` appeared in the selected paragraph projection. The affirmative source for cumulative limits is §§750.7(f), 750.11 read with §§748.4(e) and 750.7(a), not the keyword test. No definitive claim about AES, ACE or BIS back-office arithmetic, timing or restoration is supported. The legal limit and an internal reservation practice stand on different grounds.
- Ordinary network access to the official eCFR failed at the sandbox proxy. Public-source retrieval used the approved environment. CBP AESTIR requests returned 403, including the introduction and appendix probes. Unresolved full Part 740 requests returned 429. §§740.2 and 740.10 were separately retrieved. Other transient 429s on dated snapshots were resolved by individual retries. Older or incorrect volume paths, guessed links and redirects are recorded separately. The initial BIS EAR HTML pages for the index and Parts 748, 750 and 758 exceeded a 1.2 MB local cap. A supplemental BIS guide initially exceeded its cap, then proved to be a translated image scan. Neither those pages nor that scan support the legal findings. The separate English guide `ecp1` is guidance only.
- Legal interpretation, issuer authority, actual orders, current amendments, records and elected restrictions need independent specialist confirmation. The numerical example is an original illustration. No legal evaluator, operational gate, real data exchange or empirical performance claim is supplied.
