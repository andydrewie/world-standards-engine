# How much work did this review take?

**No efficiency advantage was established.** A worksheet, a cited language-model review and WSE each identified all five registered initial warnings and both affected conclusions. WSE required source preparation, verification of suggestions, explicit mappings and interpretation. The specific benefit demonstrated here is a replayable comparison with preserved field-level provenance. Whether staff find that worth the extra review steps remains unmeasured.

三種方式都找到五項預先登錄的警示，也找出兩項受變更影響的判定。WSE 可重現原始審查與變更後的判定，仍須確認文件、法人與母體對應。這是公開資料的機器比較，未量測人員工時，沒有企業參與或節省成本的證據。

## Same question, same evidence

The [reference](reference.json) was fixed before implementation and before the candidate ran. A separate machine reviewer read the two original issuer-hosted PDFs and checked their SHA-256 values against the prior [verification investigation](../../../cases/investigations/assurance-ethics-tw-evidence-fit/README.md). The lock communicated to the integration owner on 12 December 2026 UTC was `42b03cb495a817aff6d0c41c2e285f741f7e5aee48263c65c0cbb88506034e03`. This engineering exercise uses familiar public material. The independent transfer test is separate.

- **A.** [DNV Rev.1, 1 October 2026](https://esg.tsmc.com/file/public/ISO14064_TSMC_2025(1).pdf), all seven pages. Test the opinion’s own FY2025 Scope 1 aggregate, 2,196,516 tCO₂e on its stated Annex A population. Its technical match leaves external reliance unresolved.
- **B.** [TSMC sustainability report](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf), only PDF p. 236, DNV limited assurance dated 21 July 2026. Its scope excludes direct GHG verification. Reject this reuse. Both statements need engagement terms and authority for the proposed external use.
- **Change.** At the **same 12 December 2026 cutoff**, add one hypothetical site outside Annex A to the request. The population comparison changes and A loses its technical match. Its amount still matches numerically. The emissions of the added site are unknown. B remains unsuitable. The public reader rehearses the opposite direction first with WSE summaries. Here B supplies only a year end and the precise start remains open.

The original files were already available in the authorized research cache. Both had been observed by 11 December. We checked both byte hashes, extracted eight pages with pypdf 6.21.4 plain text and [bound the text hashes](pages.sha256) in A1–A7, B236 order. B exceeds the upload limit. Its single assurance page was selected manually, a real input cost. No earlier availability was inferred. No original pages or extracted passages are redistributed.

## Activity and results

| Method | Setup and initial preparation | Revision |
|---|---|---|
| [Ordinary worksheet](worksheet.csv) | Read the documents and transcribe 24 candidate observations, including two reliance judgments, plus 24 locator cells. Check the column sum, entity and population manually. Write [findings](worksheet.md). | One request cell changed. Compare both columns again and write a change note. |
| [Cited model](model-initial.md) | Provide eight local page extracts and [one request](prompt.md) to a fresh-context Codex agent. It read nine files including the task, returned a cited answer and reported no clarification requests or corrections. Citations still need checking. | [One follow-up](prompt-change.md) and [one answer](model-change.md). No source files reopened. |
| [WSE](wse.json) | Build Lean and install the pinned dependencies. Populate the request and two source records. Review 15 suggestions, accept 14 and expand one procedure to include its edition and Verisustain. Supply four missing fields on B. Record three unresolved readings and three identity or population mappings with reasons. | Revise population and give the reason. Run the comparison, inspect the delta and replay both versions. No source values re-entered. |

The worksheet cells and WSE fields represent different units of work. WSE also requires a named preparer, purpose, party, dates, version and source references. The three unresolved entries cover the two terms reviews and B’s period. B also lacks quantity, unit, inventory criteria and a site crosswalk. For entity correspondence the reviewer used the [issuer profile](../../../cases/taiwan/companies/tsmc/company.json). Neither PDF supplies the CIK. For population correspondence A was mapped to its own listed population. No equivalence to another report’s site list was assumed.

**[Observed score](comparison.json).** All three methods identified 5/5 required warnings with 0/5 incorrect adjudicated warnings, and 2/2 changed outcomes with 0/2 incorrect adjudicated reopenings. The eleven registered checks include the overall conclusions and some of their causes. These are dependent observations on one packet. Comparisons use issue IDs, so several precise reporting details outside the register are preserved without being graded. One useful additional model observation concerned apparent anomalies in the Annex B table on p. 6. Reconcile the symbols and repeated entity row with the verifier before relying on individual coverage. That question was never a scored part of matching the opinion’s own aggregate.

The [comparison](compare.py) reuses the [pilot’s paired measurement and issue classifier](../../commitment/pilot/score.py) with a public-research record and one question revision. It omits the organizational permission, dispute and follow-up fields and does not run the pilot’s two-date eligibility check. Worksheet and model reports were coded by the study agent. WSE codes come from the recorded states. We compared the changed states directly, including the dependent overall finding. The worksheet and WSE exercises shared that agent and the known reference. The separate model agent received only the public extracts and task and saw the revision after saving its first answer. There was no randomized assignment or blinded human review. This comparison measures work products and handling steps. Person-minutes, clarity, dispute resolution and adoption remain unmeasured.

## Corrections retained

In development the first extraction returned 11 suggestions on A and three on B. A joint Scope 1 or 2 header interfered with the quantity suggestion. The first A proposal digest was `da900302d41aba80a86762131f2de7965bb3b4caa4090a37293fb2820f6e22db` using the pilot’s canonical JSON digest. Generic heading handling recovered the total and a later locator refinement included the commissioning context. The final A run proposed 12 fields. We used the same two documents and same issue register throughout. The first comparison also listed B’s unanswered boundary as unknown to unknown. The revised delta omits that unchanged unanswered item. Both assessments still report B’s unknown population. The sole changed facet is A’s boundary and its overall technical conclusion changes with it.

## Reproduce

From the repository root after [setup](../../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout), score the retained public observations offline.

~~~sh
python -m research.scope.effort.compare | cmp - research/scope/effort/comparison.json
~~~

For a fresh WSE check, obtain the two exact lawfully held originals above. Provide the local paths in A, B order. The [script](observe.py) verifies the documents, extracted pages and proposals before replaying the recorded review actions for this case. It refuses changed inputs. The output contains only derived metadata, findings and hashes. Matching counts cannot establish source authenticity.

~~~sh
python -m research.scope.effort.observe /path/to/opinion.pdf /path/to/report.pdf > /tmp/effort-run.json
cmp /tmp/effort-run.json research/scope/effort/wse.json
~~~

The language-model observations are retained responses from this particular run. Repeating those prompts can yield different answers.
