# Reading and verifying the downstream study

[Main argument](README.md) · [Quantitative analysis](presentation.md) · [繁體中文](README.zh-Hant.md)

## What counts as evidence

The core sample consists of **108 dated observations** drawn from 83 public documents from 16 issuers or publisher labels. It includes 36 filings, 13 filed exhibits, 32 issuer releases and two undated company pages. Documents were selected to test distinct roles across time and to seek both confirming and adverse evidence. This purposive sample cannot estimate how often misconduct occurs, how complete a company's records are, or which firms have the highest risk. Issuers can have incentives to promote technology, defend their conduct or emphasize uncertainty. Public exhibits can be redacted, amended or incomplete.

Read [ecosystem.json](ecosystem.json) as an index of attributable statements. To inspect an observation, use the following sequence.

1. Read the English or Traditional Chinese observation **and its limit**. The direction describes the stated relationship. A self-reference may describe a company's own measurement. A name represents the entity or brand in that source. It cannot resolve corporate identity on its own.
2. Follow the URL and locator. The publication field, `known`, is a public evidence cutoff for the reviewed edition. The field `period` can be much earlier or later. The status `documented` applies to the disclosure. Thus a documented statement that allegations were made supplies no adjudicated underlying act.
3. Look up `source` in `sourceRecords` in [sources.json](sources.json). The register gives the receipt, exact source URL, body size, retrieval time, hashes and filing or publisher metadata. Look up the observation ID in `passages` for one or more normalized character windows that support the locator. Other claims in the paper sometimes use separate passages of the same filing, particularly its geographic table or accounting notes. The links point to whole sources.
4. Treat `root` as a warning about common origin. The 75 distinct root labels give no count of independent witnesses. One disclosure may generate many observations. Two issuers can describe the same contract or press event. Different identifiers can still depend on the same backstage records. For example, [DN-069] and [DN-099] concern the same filing, [DN-088] and [DN-089] concern the same termination, and [DN-064] and [DN-065] describe a common launch.

A named supplier in a filed report has different evidentiary force from a product roster. A prospective announcement leaves execution open. A filed contract may establish a promised obligation, with its exceptions and conditions. Delivery, payment, amendment, breach, performance or actual inspection each require a distinct record. An equipment identifier that is valid for one issuer or generation may be ambiguous elsewhere. Nothing here establishes custody, rights of access or an approved transfer for a real shipment.

## The calendar is part of the result

* For SEC filings use the later of the filing day and the UTC calendar day of acceptance in the observed SEC submissions metadata. A period end, signature, event or exhibit date cannot replace it. The event may also have been public elsewhere. This study makes no universal earliest-publication claim. Day-level availability does not imply knowledge earlier that day.
* For issuer pages use the printed dateline and the latest recognized publication or revision day, whichever is later. [revisions.py](revisions.py) inspects selected metadata names, converting explicit offsets to UTC and keeping unzoned dates as printed. These tags can change after minor edits or represent a site migration. Their absence cannot exclude an unrecorded revision. Use these pages as attributed accounts, with an independently dated contemporaneous source where timing matters. For an undated company profile use the acquisition date, 17 December 2026.
* A condition described *in* the contract can have yet another clock. Compare printed document day, reviewed public copy and the participant's actual authorized receipt separately. Contract dates in [verify.py](verify.py) are transcribed from the selected agreement or order rather than predicted from a filing date. The output computes elapsed calendar days, never business days or legal timeliness.
* Calculations use the latest public availability of **all** operands. [tables.json](tables.json) preserves original columns and end dates, including comparative periods and changes of basis. [geography.py](geography.py) requires the appropriate heading, dates, area labels and totals, tests earlier comparatives on the common partition and compares derived H1 and Q2 against their later direct disclosures. The dated mode filters numerical operands. It reads a complete present-day catalogue and does not simulate the historical information system of any firm.

For example, NVIDIA's 14 April 2025 Texas post [DN-030] carries publication at 12:59:52 and modification at 18:09:11 UTC that day. A page with a later modification *day* is treated differently. The 10 May 2023 [Google Cloud post](https://cloud.google.com/blog/products/compute/introducing-a3-supercomputers-with-nvidia-h100-gpus) has a publication timestamp on 11 May in UTC. The current CoreWeave H100 release [DN-059] illustrates the larger risk of attributing a later edition to its dateline.

## Reproduction

Run from this directory with Python 3.12 and an English or C date locale. All scripts read local files only. No package installation, issuer account, network service, private credentials or live equipment is used.

~~~sh
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
python3 verify.py
python3 checks.py
python3 verify.py --at 2025-11-18
python3 verify.py --at 2025-11-19
python3 verify.py --at 2026-05-20
python3 verify.py --at 2026-08-26
python3 overlap.py
python3 verify.py --cross
python3 verify.py --manifest
~~~

The dated commands produce 0, 4, 9 and 11 available comparisons respectively. The last two additions on 26 August are direct checks on previous calculations. The overlap supplement verifies 46,801 individual marginal assignments across four windows and prints the extreme matrices. The default report checks the internal index, metadata consistency and calculations. It prints hashes of inputs and scripts for comparison with [verified.json](verified.json). A default run will report no raw verification. It cannot verify a quotation from a hash alone.

The manifest lists 91 tab-separated filenames, expected SHA-256 values and primary URLs. To check exact prior bytes, provide lawfully retained local copies with these names. The core source bodies account for 86,958,145 bytes. Two additional controls publications and six dated SEC submissions index snapshots are separate from those 83 bodies. A complete original replay with sibling studies available is

~~~sh
python3 verify.py --raw /path/to/receipts --indexes --cross
~~~

The recorded full run and a second replay matched byte-for-byte in their output. For a partial audit omit `--indexes` if the original rolling SEC snapshots are unavailable, or omit `--cross` outside the parent project. Neither reduced check verifies the omitted evidence. To recheck after a revision, preserve the original observation, compare the support and applicability in the new source, assign its own observation date and rerun affected analyses under review. Do not simply substitute the latest hash into the old record.

| Check | Result in the recorded run | Limit |
|---|---|---|
| Body and normalized text | 83 sources matched. [extract.py](extract.py) decodes UTF-8, skips selected non-content, script and inline XBRL metadata elements, joins text, applies Unicode NFKC and collapses whitespace. | This deterministic parser does not render CSS or execute scripts. A normalized match alone cannot authenticate a publisher or recover formatting. |
| Passage and topic | 157 windows, 339 short locator terms from [anchors.py](anchors.py). Each window uses Unicode character indices with the stop excluded and SHA-256 of UTF-8 text. Terms ignore case and whitespace. | A short term in a passage cannot verify interpretation, translation, qualifications or legal effect. Read the surrounding document. |
| Filing identity | 49 source and exhibit records matched their filing index entries across six snapshots. For the 14 NVIDIA annual and interim records, no matching 10-K/A or 10-Q/A period amendment was found in those checked index series through the cutoff. | The check is limited to observed index records and matching report dates. It cannot exclude other forms of correction, subsequent changes, missing archives or a changed accounting population. |
| Independent extraction | Twelve geographic tables matched. The finance study matched 23 source URLs, body hashes and dates, the historical NVIDIA study 13. The first financial column of each of the twelve filings matched an independent worldwide figure, period end and filing date. The Q1 and H1 FY2026 China incl. Hong Kong changes matched 4,137 and 5,353. | Repeating the same issuer source checks extraction. It cannot independently establish underlying transactions. Common documents must never be counted as separate demand. |
| Fleet passages | [context.json](context.json) checks [CT-015] and [CT-021] against the [controls study](../nv-controls/ecosystem.json) without adding duplicate observations. | One body differed across downloads. See below. The technical data were never tested on hardware. |

The comparison studies use [finance receipts](../nv-finance/sources.json), [finance statements](../nv-finance/statements.json), [historical receipts](../nvidia/sources.json) and [historical calculations](../nvidia/checkpoints.json). Four supplementary Item 8.01 filings [A22] [A23] [B23] [B25] were also retrieved independently on 17 December at 12:17:04, 12:17:05, 12:17:05 and 12:17:06 UTC and matched the historical register's URLs and body hashes. These supplementary re-reads and the linked CFO reconciliations [C126] [C226] remain outside the 83-body count and the local manifest. The H20 context in the main paper also uses normalized offsets 28,700–29,200 and 30,280–31,020 of DN-NV-Q261, 67,700–68,265 of DN-NV-Q262 and 44,785–45,510 of DN-NV-K26. These are manual reading aids within verified whole bodies.

### Failure history and negative checks

* **Publication timing.** The first 105-observation draft used printed datelines too readily. Its ecosystem SHA-256 was `72299f8c4f0dba713fb2c09c824e0d5bf0a69a3a79c02ee169dd056832911064`, and its source register SHA-256 was `7f267c35f66610d5365c4f2ffd9976601adaa0430f64850f7aa5315b9485639a`. The final run records 16 later page dates in `versionAfterDateline`. A separate proposed-merger page presented conflicting 6 and 7 July dates and later version information. It was replaced with the contemporary 7 July SEC filing [DN-087]. As expected, the earlier cache then failed the source-byte check for DN-PROP. Three observations from a separately dated NVIDIA release support the March 2023 cloud comparison [DN-106] [DN-107] [DN-108]. The retired data are excluded.
* **No inference from search failure.** Candidate Equinix pages returned HTTP success with an error document. The issuer's actual DGX release [DN-063] supplies the narrower claim. A limited literal-name screen on selected annual filings of Dell, Arrow, TD SYNNEX and Equinix failed to establish the desired links. That tells us about the search. It does not establish absence of a relationship. No negative relationship is encoded.
* **Changed Fleet article.** The two recorded [CT-015] bodies differ. Independent extraction with the same parser gave an identical 284-character eligibility and attestation passage, SHA-256 `a05227a5f9b4f734fe0f4004b8672bca3f1d454fefb2ac24bc1377222b66e37b`. No cause of the byte differences was inferred. The local full replay tests its own body and that passage. It checks the other study's recorded metadata, without re-reading that second private body. The two downloads of [CT-021] matched completely.
* **Backdating and bad joins.** [checks.py](checks.py) exercises ten test methods, including changed references, mismatched period or basis, altered passage or body, date boundaries, page revisions, and compensating changes that preserve a total. Deliberately missing or invalid future numbers do not alter the earlier calculation. Once a contradictory comparative becomes available, the computation fails.
* **Mathematical limits.** Direct enumeration of 65,536 paired assignments for four labeled units in four categories yields 1,225 distinct pairs of marginal vectors. All independently counted minimum changes match the formula. Even identical one-per-category totals admit zero or four changes. A small half-unit uncertainty lattice checks the rounding enclosure. [overlap.py](overlap.py) separately reconstructs the FY2025 counterexamples from the recorded inputs. These finite tests illustrate the [argument](presentation.md). They do not prove any real-world pairing, jurisdictional inference or effectiveness claim.

The reference output records checksums and observed results. It carries no independent signature. A party able to replace the references and code together could defeat the comparisons. Preserve versions and review access separately in a real control environment.

## Custodians and limits on use

Public availability is not a license to redistribute publisher files. This study retains references, hashes, short locators, selected quantitative facts and original summaries. Respect SEC access guidance and publisher terms. A fresh retrieval may differ. Private source copies, operational files, individual account records and client traffic are excluded from this deliverable.

An accounting reviewer should test the common population and measurement basis. A contract owner and counsel should check signed versions, amendments, jurisdictions, actual notices, disclosure rights and applicable obligations. Operations should test identifier continuity against authorized stock and service records. A privacy or security reviewer should decide what can be shared, how long it can be retained and who may contest a finding. An independent reviewer should test the evidence for each contested inference, including contrary records. These are proposed roles for a future evaluation. This work confers no legal authority, independent audit opinion, deployment approval or validation of a real transaction.

[A22]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581022000146/nvda-20220826.htm>
[A23]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581023000217/nvda-20231017.htm>
[B23]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581023000221/nvda-20231023.htm>
[B25]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm>
[C126]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000115/q1fy26cfocommentary.htm>
[C226]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000207/q2fy26cfocommentary.htm>
[CT-015]: <https://developer.nvidia.com/blog/introducing-nvidia-fleet-intelligence-for-real-time-gpu-fleet-visibility-and-optimization/>
[CT-021]: <https://nvidianews.nvidia.com/news/nvidia-announces-expanded-national-security-and-export-controls-compliance-programs>
[DN-030]: <https://blogs.nvidia.com/blog/nvidia-manufacture-american-made-ai-supercomputers-us/>
[DN-059]: <https://www.coreweave.com/blog/coreweave-announces-novelai-as-among-the-first-to-have-nvidia-hgx-h100-gpus-online>
[DN-063]: <https://newsroom.equinix.com/2024-01-24-Equinix-Announces-Fully-Managed-Service-for-NVIDIA-DGX-AI-Supercomputing>
[DN-064]: <https://www.coreweave.com/blog/coreweave-becomes-the-first-cloud-provider-with-generally-available-nvidia-gb200-nvl72-instances>
[DN-065]: <https://blogs.nvidia.com/blog/blackwell-coreweave-gb200-nvl72-instances-cloud/>
[DN-069]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962825000047/crwv-20250909.htm>
[DN-087]: <https://www.sec.gov/Archives/edgar/data/1839341/000119312525156266/d945892d8k.htm>
[DN-088]: <https://www.sec.gov/Archives/edgar/data/1839341/000114036125039808/ef20057995_8k.htm>
[DN-089]: <https://www.sec.gov/Archives/edgar/data/1769628/000095010325014006/dp236631_8k.htm>
[DN-099]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962825000047/crwv-20250909.htm>
[DN-106]: <https://nvidianews.nvidia.com/news/nvidia-hopper-gpus-expand-reach-as-demand-for-ai-grows>
[DN-107]: <https://nvidianews.nvidia.com/news/nvidia-hopper-gpus-expand-reach-as-demand-for-ai-grows>
[DN-108]: <https://nvidianews.nvidia.com/news/nvidia-hopper-gpus-expand-reach-as-demand-for-ai-grows>
