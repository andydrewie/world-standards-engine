# Would both fabs accept the same declaration?

Suppose an engineer wants to introduce cleaning mixture **R2** on a Taiwan pilot line. A supplier confirms the absence of longer-chain PFAS. Its only PFAS has four fluorinated carbons under the TSMC description and a separate classification below C5 under the UMC description. The supplier has yet to disclose it to the buyer.

Under the TSMC reference profile the engineer must still obtain disclosure. Under the UMC profile this composition passes the selected new-introduction screen. A supplier that received the UMC change procedure must also sign and return its acknowledgment. Neither result establishes customer consent to the change, safe use, or legal permission to start production.

本例以台灣晶圓廠的假設變更案，比較台積公司及聯電公開說明的做法。若原料含四個碳氟鏈的 PFAS，台積公司要求揭露。聯電對新引進製程原料另有 C5（含）以上的限制。兩種分類須各自確認。供應商簽回變更管理文件，也不代表客戶已同意變更。

The [frozen decision](../../research/enterprise/acceptance.md) uses fictional evidence. The [investigation record](../../research/enterprise/buyers.json) separates issuer statements, interpretations, and synthetic inputs. The two public issuers serve as alternative reference profiles. No real project, customer relationship, approval or breach is alleged.

## Follow the evidence

The [TSMC](../../cases/taiwan/companies/tsmc/company.json) and [UMC](../../cases/taiwan/companies/umc/company.json) packages identify the FY2025 sustainability reports. The investigation cites both languages and records PDF page numbers counted from one. UMC prints page numbers one lower than the PDF position.

| Question for R2 | Report location | What the screen checks |
| --- | --- | --- |
| What must the supplier declare? | TSMC pp. 62–63, green procurement and PFAS source control | `tsmc.pfas` checks confirmation of no PFAS with more than four fluorinated carbons and disclosure if shorter PFAS are present, including exactly four. |
| Who reviews the change? | TSMC pp. 62 and 64, chemical management and new material review. See also p. 173. | `tsmc.esh` checks corporate and fab environmental, safety and health review. The English edition identifies R&D evaluation as the next step. The Chinese edition says subsequent evaluation. |
| What supports hazardous substance testing? | TSMC p. 64, raw material testing | `tsmc.lab` checks the presence of a relevant report from a laboratory identified under ISO 17025. The simulated positive input assumes a competent person reviewed the report. |
| Is this introduction excluded? | UMC p. 94, PDF 95, PFAS management | `umc.pfas` screens out new process raw materials containing PFAS in the buyer’s C5 or higher category, including C5. |
| What did the supplier acknowledge? | UMC §2.2.2, p. 89, PDF 90 | `umc.change` checks signed return after receipt of supplier management documents. R2 assumes the supplier received the procedure. |

### Test a single distinction

Keep all other evidence favorable at the **15 December 2026** snapshot. The table gives the expected result for the **composition check only**. Neither a favorable purchase price nor a signature can resolve incompatible or disputed chemistry.

| Scenario value | Evidence supplied | TSMC | UMC |
| --- | --- | --- | --- |
| `clear` | Supplier confirms no PFAS in this revision | Fits | Fits |
| `short` | Four fluorinated carbons, separately below C5, no longer PFAS, short PFAS undisclosed | Disclosure required | Fits |
| `disclosed` | Same case, with disclosure | Fits | Fits |
| `long` | Five fluorinated carbons, separately classified as C5 | Blocked | Blocked |
| `unknown` | Composition unestablished | Review | Review |
| `conflict` | Contradictory declarations of equal standing | Review | Review |

The two classifications are independent supplied facts. TSMC’s English p. 62 describes perfluorinated carbons, while p. 63 describes fluorinated carbons. The Chinese report refers to carbon–fluorine chain length. UMC uses C5. No universal conversion between those terms, concentration limit or chemical classifier follows. A real molecule with unresolved classification needs buyer and specialist review. A safety data sheet covering two related mixtures under [Taiwan’s shared-sheet conditions](../../research/enterprise/safety.json) cannot settle this separate question.

The vice-president approval route in the neighboring column on TSMC p. 62 concerns controlled substances. No such exception was carried into the banned or restricted category. UMC describes work on substitutes, exemptions and an existing photoresist at USJC. Those passages establish no waiver for a newly introduced raw material. UMC also identifies PFOS, PFOA, PFOA-related substances, PFHxS and PFHxA for all materials. The clear and short examples assume those separately named substances absent. An already introduced R1 or B1 remains outside this new-introduction comparison. Its ongoing obligations need separate review.

## Evidence still needed at an operating site

- **Supplier qualification.** TSMC pp. 73 and 75 describe code and ethics commitments, delivery, quality, fire safety and security checks. UMC p. 66 (PDF 67) describes code signatures for new and existing suppliers. Obtain the effective signed agreement, scope, controlled change procedure, delivery record and acknowledgment. No customer notice period or firmware digest requirement can be derived here. ECO-17 supplies separate fictional contract and internal controls.
- **Material approval.** Ask for the buyer’s current classification method and restricted list, complete revision-specific declaration, sample traceability, laboratory competence and method scope, test limits, and site approval. TSMC p. 62 also involves pollution and waste specialists. UMC p. 168 (PDF 169) describes legal and fab safety checks before acceptance and use, plus change assessment, notification or training and technical updates. The English version adds application and approval detail. The pilot screen leaves the broader site question open.
- **Authority and time.** The FY2025 reports describe issuer practice. Their use on 15 January 2027 is a hypothetical premise. Original Chinese editions indicate August 2026 for TSMC and July 2026 for UMC. The [edition discrepancies](../../cases/taiwan/companies/README.md#reproduce-the-acquisition) do not establish operational dates. Obtain the effective specifications, governing contract, authorized buyer decisions and qualified review before relying on a real conclusion. Version any changes and replay affected decisions while retaining prior results.

## Recheck the source trail

The [source record](../../research/enterprise/buyers.json) stores references, body digests and independently written summaries. No report text or supplier manual is bundled. TSMC’s website limits access to personal, non-commercial browsing under its terms. Seek express permission for broader reuse. UMC reserves promotional use for written permission. UMC’s public supplier page linked a code carrying an internal confidentiality marking. Its metadata is recorded separately. It supplied no modeled clauses. Request an authorized operative edition before using its contents.

The source check matched all four PDFs against the company records and repeated 20 individual page extractions across two local caches. Font-weight warnings from Poppler did not prevent extraction. These hashes check bytes and page selection. They do not authenticate supplier assertions or establish practitioner agreement.

From the repository root, set `WSE_COMPANY_CACHE` to an authorized local directory with the four `cacheFile` entries. Use Python 3.12 and Poppler 25.03.0. If a page hash differs, first check the PDF digest and extractor version, then inspect the page. Preserve the old edition when recording a change.

```sh
python - <<'PY'
import hashlib, json, os, pathlib, subprocess
root = pathlib.Path(os.environ["WSE_COMPANY_CACHE"])
package = json.loads(pathlib.Path("research/enterprise/buyers.json").read_text())
def digest(data):
    return hashlib.sha256(data).hexdigest()
for source in package["sources"]:
    path = root / source["cacheFile"]
    company = json.loads(pathlib.Path(source["companyRecord"]).read_text())
    prior = next(s for s in company["sources"] if s["id"] == source["id"])
    if digest(path.read_bytes()) != source["sha256"] or source["sha256"] != prior["content"]["sha256"]:
        raise SystemExit(f"Source version changed: {path}")
    for page, wanted in source["pageTextSha256"].items():
        data = subprocess.check_output(["pdftotext", "-layout", "-f", page, "-l", page, path, "-"])
        if digest(data) != wanted:
            raise SystemExit(f"Review {path}, PDF page {page}")
    print(source["id"], "pages checked", len(source["pageTextSha256"]))
PY
```
