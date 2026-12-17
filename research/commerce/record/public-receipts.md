# How many times did we count one announcement?

[繁體中文](public-receipts.zh-Hant.md) · [File index](public-receipts.json) · [Independent reader](receipts.py) · [Historical clock](../replay/README.md) · [Paper](../NVIDIA.md)

**Five observations. Two captures. One announcement.** NVIDIA's [14 April 2025 announcement](https://blogs.nvidia.com/blog/nvidia-manufacture-american-made-ai-supercomputers-us/) connects manufacturing, packaging and systems work. Three upstream entries and two downstream entries refer to it. The filing of an order, delivery to either site and an independently confirmed shipment would each require other evidence. A second collection of the page adds none of that.

| Local capture | Rows using it | Length | SHA-256 prefix |
| --- | --- | ---: | --- |
| Manufacturing | UP-067 through UP-069 | 106,750 bytes | `1e98b247` |
| Systems | DN-030 and DN-031 | 106,751 bytes | `4901489b` |

We parsed the captured HTML, removed scripts, styles, noscript and SVG elements and joined whitespace in each article element with one space. All nine article text fingerprints matched in order. The first contained 3,663 characters. We have not claimed the one-byte difference in length reflects a single changed byte, that the publisher never changed its page or that a later capture proves what a particular person read in 2025.

The [replay](../replay/README.md) links the two captures through the common URL, even though the source teams gave them different names and root codes. It also considers shared byte digests, declared roots and [known overlaps](../replay/overlap.json). The final 179 groups are candidates for common origins. Unknown dependence can remain across groups.

## What did the source audit actually check?

On 17 December 2026 we read the seven underlying map files separately from the decision evaluator and compared every recorded SHA-256 to a local copy of a public source. All 382 observations had a match among **232 distinct captured bodies at 231 URLs**. There are 379 observations of documented assertions, two marked unknown and one allegation. Those are classifications of assertions. They cannot be read as counts of confirmed customer relationships, independent sources or screened orders.

| Family | Observations | Distinct captured bodies in that family |
| --- | ---: | ---: |
| [Production and components](../nv-upstream/ecosystem.json) | 105 | 59 |
| [Systems, distribution and service](../nv-downstream/ecosystem.json) | 108 | 83 |
| [Licensing and controls](../nv-controls/ecosystem.json) | 39 | 33 |
| [Financial commitments](../nv-finance/ecosystem.json) | 61 | 43 |
| [Environmental disclosures](../nv-environment/ecosystem.json) | 20 | 19 |
| [Competing explanations](../nv-critique/ecosystem.json) | 23 | 18 |
| [Additional investigations](../nv-findings/ecosystem.json) | 26 | 24 |

Do not add the last column. Some source files appear in multiple families. The first pass found 226 of 232. FD-021 through FD-026 came from a separate examination of tools already available to the operator. After locating those copies we matched six more bodies. A [separate check](../desk-counterevidence/findings.md) also reproduced 126 passage fingerprints in 36 files, including six provisions or supplements across seven editions. This validates selected extractions. It cannot repair a poor choice of passage. A [hearing transcript](../nvidia/locator.md) demonstrates that precise failure.

## Independent reproduction

The default command rebuilds the file and observation mapping, with no access to the source bodies. The second command takes one or more **public-only** source directories and exits unsuccessfully for a missing or changed source. Use previously acquired, lawfully held material. Do not point the program at a personal or organizational drive.

~~~sh
python -m research.commerce.record.receipts
python -m research.commerce.record.receipts --public-files "$publisher_copies" "$further_copies"
~~~

Local source filenames are immaterial. Each supplied source must be at most 150,000,000 bytes, raw or inside one local gzip wrapper. Hidden entries and symbolic links are skipped. The comparison requires Python 3.12 and lxml for the two HTML captures. A freshly downloaded publisher page may differ. Preserve its separate receipt, identify the relevant edition and reread the passage. Never replace a recorded hash to obtain a pass. The delivery carries the fingerprints and citations only.

These results concern the relationship graph. They do not extend to every source in the standards library, eligibility under a rule or any actual shipment. [Access and time qualifications](../replay/annotations.json) enter the dated replay separately.
