# EU distance-sale offer information

The investigation asks whether Formosa's proposed online listing for a new household bookend directed to Irish consumers contains the information required by Article 19 of Regulation (EU) 2023/988. The manufacturer is fictitious, established in Taiwan and acting as the seller. The listing, costs, and reviewed inputs are synthetic.

The fixture starts with a missing responsible-person contact block. In the scoped question, the original listing is conditional. Adding the verified details satisfies the four modeled listing checks. A genuinely in-store-only sale is outside the tested online offer provisions and needs a separate channel review. The broader release question retains relevant coverage gaps under each alternative.

| Finding | Evidence the evaluator uses |
| --- | --- |
| Manufacturer contact | Manufacturer identity and postal and electronic addresses clearly visible in this offer. |
| Responsible person | Establishment of the manufacturer in the EU, or the qualifying responsible person's name and postal and electronic addresses visibly displayed. |
| Product identification | The offered product's picture, type, and other appropriate identifiers visibly displayed. |
| Warnings | A scoped finding that no warning or safety information is required, or evidence that all applicable information is visible in the language determined by the destination Member State. |

The authority analysis applies from **13 December 2024** under Article 52. Article 4 asks whether the seller directs an offer to consumers in at least one Member State. Bare internet accessibility cannot establish that condition. Article 2 requires reviewing product exclusions and any specific Union provision with the same objective. Article 19 remains in Chapter III Section 2. Sector legislation can matter to scope and evidence, including warnings under Article 19(d). Article 51 requires separate assessment for qualifying compliant units already placed before the applicability date.

The authentic English Official Journal text and the Official Journal amending act support these findings. The 29 May 2026 working consolidation preserves Article 19 and incorporates Regulation (EU) 2024/2748, which changes Article 2(1)(b), includes additional terms and applies emergency provisions. The Cellar relationship graph records four language-specific corrigenda outside the English text, and separately marks proposed amendments. [Article 19 and surrounding provisions](https://publications.europa.eu/resource/celex/32023R0988) · [Amending regulation](https://publications.europa.eu/resource/oj/L_202402748)

- [Source and acquisition metadata](source.json) includes official links, hashes, rights and language.
- [Interpretations](interpretations.json) describe the four findings, inputs, exceptions and machine review.
- [Rule declarations](rules.json) implement the interpreted requirements using the authoritative Lean semantics.
- [Standalone Formosa scenario](../../scenarios.d/formosa-consumer-online-offer.json) contains the scoped and broader questions, alternatives, costs and stipulated evidence.
- [Fixed outcome fixtures](../../../research/benchmark/gpsr-online-offer-v1.json) include scenarios for prior dates, unclear targeting, legacy/sector scope, missing contact details, absent photos, warning language and exceptions.

## Reproduce

```sh
lake build
python tests/benchmark/run.py --lock research/benchmark/critical-expansion-lock-v1.json
python -m wse formosa-consumer-online-offer --scoped-question
python -m wse formosa-consumer-online-offer
```

The [observed expansion score](../../../runs/2026-12-11-mission/critical-expansion-first-score.json) includes the 12 pre-frozen GPSR cases. The direct Lean command uses stipulated findings about the parties and offer. The scenario's own broader question includes general safety, sector duties, consumer rights and physical labels. Other distance-sale channels, marketplace provider duties and evidence extraction are outside this investigation. Machine review is recorded. Practitioner review and authorization for reliance are pending.
