# Evidence, timing and reproducibility

This is a bounded historical research file through 17 December 2026. No private operational or transaction data, credentials, inferred affiliation, paid database or contact with a company is part of it. The materials are citations, derived observations, hashes, identifiers and original analysis. No redistribution right to underlying statements, reports, transcripts, software, illustrations or trademarks is assumed. Check terms, confidentiality, access and jurisdiction before any use. This work adds no right of operational reliance. Legal, financial, technical and local privacy review by qualified practitioners remains pending.

## Run locally

From the repository root use a Python 3.12 interpreter. The default checks need only the standard library. Full body extraction uses the formats listed below. No script establishes an external connection.

~~~sh
cd research/commerce/nv-controls
python3 -B verify.py
python3 -B verify.py --as-of 2025-01-30
python3 -B checks.py
python3 -B fleet_study.py --check
python3 -B compare_prior.py
~~~

The final command also needs the prior repository commit or copies of its two original JSON files via `--prior DIRECTORY`. The remaining checks work without history. The chronology view filters published observations, not hypothetical corporate awareness. It never establishes authentication, legal scope or an actionable decision. The repository files remain inspectable in full. Do not give the unfiltered files to an earlier historical decision simulation.

The recorded run used Python 3.12.14, lxml 6.1.1, Poppler pdftotext 25.03.0 and pdftoppm 26.05.0, with pdfinfo for metadata. Changes in parser and renderer versions can alter projections. Eight local tests passed. The synthetic results matched byte-for-byte, including the preserved false match when an input was deliberately made unreliable. The default verifier reports **zero originals replayed** until supplied with actual originals. Offline checks of the register alone do not re-establish publication or content.

### What was replayed

* [sources.json](sources.json) contains 90 source bodies, including eight public project documents, with 185 selected ranges. [timeline.json](timeline.json) contains 94 observations with locators and limits. [ecosystem.json](ecosystem.json) selects 39 bilingual observations for the integrated map. Repeated or related documents are not independent confirmations. Actor names on self-links denote disclosures or responsibilities. They do not designate transactions.
* The original collection rechecked all 90 source bodies, totaling 86,011,892 bytes, and all 185 range fingerprints. The separate [release index](releases.json) was checked against 13 individual public GitHub API release records. The numbers measure retrieval consistency under these projections. They have no evidentiary weighting or semantic accuracy denominator.
* For selected agency, corporate, committee and issuer records, SHA-256 covers exact retrieved HTTP body bytes requested with identity content encoding. The dates of retrieval and the publisher date describe different facts. For the eight GitHub documents the connector returned UTF-8 text. Bytes matched the listed Git blob ID at the tagged commit and are pinned with SHA-256. The register includes the connector URL, canonical raw URL and human-readable commit URL. No connector wrapper or source files are retained in the report.
* A record of a publication date, a document fingerprint or an HTTP header cannot prove a server’s entire publication history. Where present, original meta tags, PDF creation and modification fields and subsequent HTTP HEAD observations are recorded separately. These are secondary checks. The chronology uses original dated records, not a presumption that a current page looked the same years ago.

Given a lawfully obtained original file, use the exact ID from the register. A full set uses filenames such as `WALTZP.raw`, `TETERT.raw` and `V10I.raw` without the CT prefix. To reproduce a selected tag, use its exact commit URL. For release metadata pass one public release JSON object, not the list endpoint, using the URL within the respective record.

~~~sh
python3 -B verify.py --file CT-WALTZP /path/to/letter.pdf
python3 -B verify.py --file CT-V10I /path/to/install-deb.md
python3 -B verify.py --directory /path/to/authorized-originals
python3 -B verify.py --release 296401579 /path/to/release-296401579.json
python3 -B compare_prior.py --directory /path/to/prior-review-bodies
~~~

Use `-` in place of an individual filename for standard input. No automatic trust updates occur. A changed HTML wrapper, correction or response encoding can cause a body mismatch. Preserve the new version and check both the affected text and timing independently, without silently replacing the old hash. A matching projection is insufficient to accept different bytes as the original. The verifier checks body and length before invoking a document parser. Use a trusted copy of these registers and a safe local environment.

## Locators and comparison rules

Ranges are one-based, inclusive. A text range digest covers the exact projected units joined with one LF, without adding a trailing LF. Follow [verify.py](verify.py) for the executable procedure.

| Projection | Unit and safeguard |
|---|---|
| html-block | UTF-8 parsed text blocks or table rows, with whitespace collapsed and non-content headers, styles and scripts omitted. Original source bytes and designated metadata are checked separately. The projection is intended for cited passages, not a complete document reading. |
| pdf-physical | One physical form-feed-delimited page from layout extraction. Collapse whitespace but keep empty slots. A page without extracted text may still contain an image, scan or redaction. Never infer missing content. Use the visible original for quotations or difficult typography. |
| scan-pgm | The redacted superseding indictment has no usable text layer. Render each visible physical page directly at 180 dpi as binary grayscale PGM, hash its full bytes, join hexadecimal page hashes with LF and hash that string. Printed paragraphs and the caption were checked against the visible scan. OCR helped navigation and is excluded from the proof. No hidden layer or redaction recovery. |
| text-line | Lines in UTF-8 via Python splitlines. For GitHub file bodies also check the Git blob identifier using the standard header. SHA-256 is the primary receipt. |

Public release records are a separate stable-field projection. The API returns mutable fields such as download counts. Hash the exact UTF-8 body string, bind the selected fields plus that digest by UTF-8 sorted compact JSON and pin a specified body-line range as well. The source request uses the release ID. Fields and procedure appear in `release_receipt`. The tag-to-commit association is a retrieval-time observation. Names and release times come from current publisher metadata. The release relationship, earlier repository visibility and actual installations remain separate inferences. The agent and out-of-band projects are linked by the current NVIDIA guides [CT-FAG, CT-FOOB]. The older article links via the NVIDIA organization. Do not infer corporate relationships from repository namespaces.

## Historical availability

* The chronology uses day-level public availability in the source’s jurisdiction. A US House date is treated at the end of that Eastern day. UTC offsets are retained when available. A release tagged by software version uses the UTC date of its published timestamp. Use month or year end when only the broader edition period is used. Mutable service and Oracle documentation without a verified earlier date enters on December 17, 2026.
* The House H20 letter [CT-WALTZP] is dated January 29, 2025. The PDF shows creation and modification at 15:24:16 UTC that day. Its server reported Last-Modified January 30 at 15:19:32 GMT, with the matching content length. The committee’s letter index [CT-WALTZ] reports publication at 14:04:58 Eastern on the 30th, and subsequent modification September 9, 2026. The press reproduction [CT-WALTZPR] reports publication at 13:51:24 Eastern that day and revision December 8, 2025. Use the index only for the publication event, the attached letter for wording and the later press body as retrospective corroboration of the same source. No claim of an exact moment of public awareness is made.
* The January 20, 2025 White House memorandum has a January 28 web revision. The January 2 House letter’s server reports January 6. Microsoft’s displayed document dates are earlier than its web build metadata. The observed PDFs of the two introduced chip security bills have later file revisions. These substantive bodies are conservatively deferred. A later file date does not change when a bill was introduced or a memorandum issued.
* The Huang interview release is dated December 4, 2026 at 18:43:12 Eastern. The linked transcript’s server time of December 5 00:54:10 GMT corresponds to December 4 at 19:54:10 Eastern. The header page’s later December 10 change cannot supply earlier wording. Read the separately dated PDF. The Teter publication followed on December 7. A classified hearing on December 10 has no verified public transcript here.
* [CT-NPROD] gives May 11, 2026 at 19:44:27 UTC and August 14 at 20:10:35 UTC for initial and revised publication. The August date governs the article’s substantive statements. The March release files provide a distinct, earlier technical record. Different whole-page downloads can vary. For secondary comparison with [the downstream projection](../nv-downstream/extract.py), use its HTML reader and select the final 284-character passage from the last general-availability sentence through the final attestation sentence. Its UTF-8 SHA-256 is `a05227a5f9b4f734fe0f4004b8672bca3f1d454fefb2ac24bc1377222b66e37b`. This comparison does not substitute for the full body.

## Name search and historical error audit

The 29 sources with `scanFor` were searched unit by unit, case-insensitively, for the standalone token H20, allowing one ordinary space or hyphen. All projected units in each searched record are bound by an additional full-range fingerprint. The screen covers the 18 records through K25 in the earlier history, the GAO report, chapters 1, 3 and 6 of the 2024 US–China commission report, two antecedent House letters, the White House memo, the H20 letter, its index and press reproduction, and the April 15 filing. Only the letter, reproduction and filing matched. The later press edition repeats the original letter. This deliberate sample excludes many sources, scans without extractable text, cross-unit variants, descriptions by performance alone, and private notices. The screen supplies a bounded search result, not proof of absence. Identifying a product in technical documentation differs from advocating a control on it.

[legacy-review.json](legacy-review.json) records a fresh comparison against the original prior-study commit `734ffeef638eb6044c360cf51206ade02dc88a18`. The read-only [comparator](compare_prior.py) rechecked 55 originals. Forty-seven bodies matched their earlier bytes. HOLD, BISH, SETTLE, BISR, PLAN, TETER, CHAIR and HELD differed, while all 130 historical scope fingerprints matched. This overlap must not be added to the new receipt count as independent evidence.

One substantive indexing defect survived all of those fingerprint comparisons. The historical projection dropped empty-text PDF pages. For TETERT, earlier projected units 16–17 were physical pages **25–26**. The stated narrative about partner checks belongs to **physical pages 16–17**, projected legacy units **7–8**. These are now separately fingerprinted in CT-TETERT. The prior comparison pins the original commit, original data hashes and exact observations. The correction does not silently rewrite the earlier result. Page and paragraph alignment still require human judgment.
