# Can the pilot line use one safety data sheet for both mixtures?

**Sometimes.** A different concentration can share a safety data sheet (SDS) under Taiwan’s Article 14. The reviewer must first confirm that both mixtures are of the same chemical type and have the same hazardous ingredients, use and hazards. The sheet must name the different chemicals. A previous revision number alone leaves coverage unresolved.

本案假設供應給臺灣晶圓廠的工業混合物適用《危害性化學品標示及通識規則》。同一種類的混合物濃度不同，但危害成分、用途及危害性相同，且列明不同化學品名稱，才可依第十四條共用同一份安全資料表。供應者應於供應前提供。雇主應提供勞工使用，並將資料表置於工作場所易取得之處。文字以中文為主，必要時輔以作業勞工能瞭解的外文。僅有舊版資料表，仍須查明涵蓋範圍。

[Source text, hashes, dates and interpretation](../../research/enterprise/safety.json) · [Frozen pilot assumptions](../../research/enterprise/acceptance.md) · [Official Chinese regulation](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060054) · [Government English translation](https://law.moj.gov.tw/ENG/LawClass/LawAll.aspx?pcode=N0060054)

## From supply to the work station

The example is a hypothetical order for an industrial cleaning mixture containing two hazardous ingredients. It assumes a competent health-hazard classification, a domestic wholesaler supplying a Taiwan employer, worker use and no special restriction, exclusion or withholding. It makes no assertion about either reference company’s actual chemicals or workforce.

| Decision point | Basis | Evidence to inspect |
| --- | --- | --- |
| Does this duty apply? | [Occupational Safety and Health Act](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060001) Articles 1–4 and 10, regulation Articles 1–4 and 12 | Check roles, applicable designations, classification and exclusions. Article 12 covers each chemical containing hazardous chemicals **or** meeting Attachment 3. A process input does not become an exempt intermediate merely because a fab will use it. Article 4(7) concerns intermediates undergoing reaction. |
| Can the supplier deliver? | Act Article 10(2), regulation Articles 12–13 | Verify provision of the applicable SDS **before supply**. For the modeled mixture the sheet addresses hazards after mixing. Check the underlying mixture assessment and records of delivery to the recipient. Changed information also engages the Act’s duty. |
| Can a common sheet cover this order? | Regulation Article 14 | Document the mixture comparison, different concentrations, all matching attributes above and the names on the sheet. A changed hazard or omitted name defeats this route. The supplier can provide an applicable dedicated sheet instead. |
| Can workers use the sheet at this site? | Regulation Articles 12, 13(3) and 17(1)(3) | Check that the SDS is primarily in Chinese, with any necessary supplement understood by operating workers. Verify provision to workers and easy access at the workplace. A supplier receipt alone establishes neither. |

The rule text on shared use reads “前條所定混合物屬同一種類之化學品，其濃度不同而危害成分、用途及危害性相同時，得使用同一份安全資料表，但應註明不同化學品名稱。” The record separates that wording from the WSE interpretation `tw.sds.provision.1`. Internal revision and identity checks help show evidence fit. The law does not prescribe a WSE revision key.

The pilot tests these evidence conditions for each supply plan. Confirmed absence before a proposed action calls for a corrective step. Missing knowledge of coverage requires review. Neither finding establishes a past infringement. Prior qualification of a fallback supplier cannot waive the SDS checks.

## Why the newest linked form can be premature

The [amendment history](https://law.moj.gov.tw/LawClass/LawHistory.aspx?pcode=N0060054) records the Ministry of Labor order of 26 August 2026. Article 23 makes most amendments effective on the general publication route. Under [Central Regulation Standard Act Articles 13 and 14](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=A0030133), the general change takes effect on 28 August 2026, counting publication as day one. The revised Attachment 3 follows that route. The revised Attachments 1 and 4 have a specified commencement of **1 January 2029**.

For the January 2027 pilot, the relevant Attachment 4 remains the 2018 revision effective 1 January 2020. Compare the left column beginning on page 27 of the [2018 comparison](https://law.moj.gov.tw/LawClass/LawGetFile.ashx?FileId=0000232410&lan=C&type=1&date=20181109) with the middle column of the [2026 comparison](https://law.moj.gov.tw/LawClass/LawGetFile.ashx?FileId=0000423719&lan=C&type=1&date=20260826). Both include 化學性質 in the mixture section. The deferred version removes that field. The modeled decision assumes an independent content check and does not validate form fields.

The official consolidations reported a cutoff of 4 December 2026. The source observations on 12 December in Taiwan have UTC timestamps in the package. Before actual use, check for intervening amendments, changed designations, and new official publications. The proposed action assumes no intervening change. The selected review window does not imply that the underlying duties first arose in 2026 or lapse in 2029.

## What still needs professional review

- Obtain the actual formulation, authorized CNS 15030 classification, relevant exposure assessment, applicable form, disclosure permissions and competent review of any Article 18 or 18-1 withholding issue. Keep restricted inputs outside the public bundle. Article 15 requires timely updates and review at least every three years, plus three years of update records. The sheet’s issue date alone cannot establish that review was missed.
- Separately check labeling, hazard communications, inventory, training and risk controls. The [hazard assessment rules](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060070) Articles 3–6 and 8 address a separate question. Where Article 6 applies, a relevant change raising concern about increased exposure risk requires reassessment and reclassification before the change **or within three months afterward**. Other controls can have their own timing. A positive SDS finding does not resolve them.
- Request dated delivery, worker-language and access evidence for the particular receiving site. Escalate applicability and timing to qualified Taiwan counsel and safety professionals. No practitioner has approved this research interpretation. A Lean property about evidence states cannot authenticate chemical evidence or endorse a legal reading.

## Recheck the selected Chinese provisions

The [Copyright Act, Article 9(1)(1)](https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=J0070017&flno=9) excludes statutes and orders from copyright subject matter. The package preserves selected Chinese provisions and acquisition fingerprints. It grants no rights to third-party standards, supplier sheets or the website. The public URLs return mutable HTML, including visitor counters. Compare both the page digest and the selected provision text. Review the amendment history whenever either changes.

From the repository root, run this read-only check in the project Python environment with public internet access. For an offline replay, replace the download line with a read of each authorized original HTML file.

```sh
python - <<'PY'
import hashlib, json, pathlib, urllib.request
from lxml import html
data = json.loads(pathlib.Path("research/enterprise/safety.json").read_text())
digest = lambda b: hashlib.sha256(b).hexdigest()
for src in data["sources"] + data["contextOnly"]:
    raw = urllib.request.urlopen(src["url"], timeout=30).read()
    page = html.fromstring(raw.decode("utf-8"))
    print(src["id"], "same page bytes", digest(raw) == src["sha256"])
    for provision in src["provisions"]:
        nodes = page.xpath('//a[@name=$n]/ancestor::div[@class="row"][1]//div[@class="law-article"]/div',
                           n=provision["article"])
        text = "\n".join(node.text_content().strip() for node in nodes)
        if not nodes or text != provision["text"] or digest(text.encode()) != provision["sha256"]:
            raise SystemExit(f'Review {src["id"]} article {provision["article"]}')
    print("matching provisions", len(src["provisions"]))
PY
```
