# Find and check a passage · 找到並核對佐證

Use the [local workspace](../../scripts/review) with a document you may process. Keep the original separately. A saved packet contains the extracted **text**, proposals and review history. Check rights before sharing any of it. The prepared public example uses WSE summaries and separate source references. It contains no publisher PDFs.

## Input and location

- Upload a text-based PDF up to 12 MiB, 64 physical pages and 200,000 extracted characters, or supply a UTF-8 excerpt up to 200,000 bytes. Record the source identifier, edition, reference, retrieval date and documented availability. For an excerpt, include the original page or section and the method of transcription in the reference. A supplied reference never triggers a URL fetch.
- [The reader](../../wse/scope_source.py) pins `pypdf==6.21.4` with strict parsing and plain text extraction. PDF page numbers count from the first PDF page, including covers. A text excerpt has a single local page. Lines split on LF and count from 1, including blank lines. Endpoints are inclusive. Preserve the displayed passage when verifying the visual page. Tables may flatten, headers can repeat, and a year can split across tokens.
- No OCR, signature authentication or document-completeness test runs. Encrypted files, broken files, pages with no readable characters or only a page number, and failed extraction require a checked excerpt or another authorized version. A scan with incidental text or a partial text layer can pass this screen. Check the visual original for omissions. The PDF child process has a 16-second wall timeout, plus 12 CPU seconds and a 512 MiB address-space limit on Linux. Use trusted local documents. The limits cannot make an arbitrary PDF safe.

### What the reader suggests

See [a fictional input](../../cases/scope/line4.txt). One labeled field per line works in English or Traditional Chinese. The parser also recognizes selected report phrases, ISO edition identifiers, dates and Scope 1 totals. A number in a multi-value Scope 1 row needs a nearby total and unit heading. Check the actual column ordering. A single number retains decimal places after verified comma grouping is removed. Ambiguous `ton` units need manual interpretation. The reader never converts units.

If competing recognized values differ, the field remains unfilled. Inspect the passages and record both readings if the conflict is genuine. Accept only after checking the stated scope. Explain each correction and each entity or population crosswalk. Review direct verification, intended users and conditions separately. A displayed name, provider logo or attachment label gives no automatic correspondence. Text can contain irrelevant or misleading instructions. Treat every suggestion as unreviewed.

### Integrity and replay

`sha256` identifies the input bytes. For an excerpt this is the excerpt hash, even when the reference cites another PDF. `textSha256` hashes the compact UTF-8 JSON array of exact page strings. New candidates are checked against deterministic proposals from those strings. Reopening checks the original packet chain, method, retained text, field positions, reviewed values and resulting assessment. Reopening does not call the parser or replace an earlier proposal.

A retained PDF hash cannot reauthenticate an absent original. To check a PDF again, acquire the same version through an authorized route, compare its SHA-256 and compare freshly extracted `textSha256`. If either differs, retain the old record, add a separate candidate and review it anew. Keep a trusted digest outside the packet. Someone who can rewrite every digest and the records can present a different history.

## Reproduction

From the root after setup, run `python -m unittest tests.scope.test_source -v`. These checks use original, redistributable text and generated PDF streams, including encrypted and textless controls.

The following **separate local check** requires both authorized [WSE-027 originals](../../cases/investigations/assurance-ethics-tw-evidence-fit/README.md). Keep the files outside the checkout. [Source receipts and rights](../../cases/investigations/assurance-ethics-tw-evidence-fit/bundle.json) bind the input hashes. [The check](../../tests/scope/test_source.py) refuses changed originals or changed proposals before applying reviewed mappings. Publication of the metadata grants no redistribution or reliance rights.

~~~sh
python -m tests.scope.test_source /path/to/tsmc-opinion.pdf /path/to/umc-opinion.pdf
~~~

| Input checked on 12 December 2026 UTC | Observed result |
| --- | --- |
| TSMC, October 2026 DNV opinion, seven pages | 12 proposals. Total on PDF page 2, lines 37–41. Its **own** FY2025 Annex A request matched technically. Reliance unresolved. A hypothetical kg target required explicit conversion. |
| UMC, April 2026 DNV opinion, four pages | 11 proposals. PDF page 1, lines 37–39 identify GHG Protocol inventory criteria and a separate ISO procedure. The criteria mismatch survived the reviewed unit interpretation on page 2, lines 31–36. Only unit and quantity changed. The site crosswalk and reliance remained open. |

Both original checks also tested unknown availability, later availability, an issue after the cutoff, an invalid calendar date, a **synthetic** withdrawal and preservation of the earlier result. The preparer mappings reproduce a public research interpretation. No practitioner approval is asserted.

Early parsing of the TSMC opinion proposed 11 fields. A combined Scope 1 and 2 heading produced a stray candidate number and suppressed the total. The corrected detector excludes joint headings. Probes also exposed over-eager suggestions on four negative or hypothetical English lines concerning criteria, procedure, assurance level and forecast amount. The filter now withholds all four and a Chinese forecast control. The controls remain in the test file. The filter covers common cues on a line. Reviewers must still consider the surrounding context.

## 中文操作要點

請在本機處理獲准使用的文字型 PDF 或 UTF-8 摘錄。記錄來源版本、取得日與可取得日期的依據。摘錄須另註原文件的頁碼、段落與轉錄方式。PDF 頁碼從檔案第一頁起算，摘錄一律以第 1 頁顯示。行號從 1 起算，空白行也計入，起訖行都包含在內。掃描、加密、擷取失敗或缺頁時，請查閱原件並提供標明出處的合法摘錄。

逐項核對出具日期、查證機構、報導個體、報導母體、指標、數量、單位、報導期間、直接查證、查證程序、盤查準則、確信程度及使用條款。可用「數量：0.500」等逐行標示。提議欄位須先審閱。法人與場址對應、表格欄位順序、直接查證及信賴權限均須另行確認。

匯出檔含擷取文字，請先確認可否分享。重開案件會檢查已存文字、定位與審查紀錄，不會重新擷取原 PDF。若無原件，僅能重現既存判定。若重新取得的原件或文字雜湊值不同，請保留舊案並將新版另列為候選文件，重新審閱。
