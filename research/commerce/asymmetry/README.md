# Can faster checks keep up with cheaper claims?

[繁體中文](zh-Hant.md) · [Source ledger](sources.json) · [Frozen experiment](design.md) · [Results](results.json) · [Reproduce](#reproduce)

**A buyer can pay less to read a claim and still spend more to reach a defensible decision.** In one online labor market, proposal word count per posting in a later period was **2.69×** its earlier level. Among the applications employers likely considered, it was **1.81×**. A hypothetical halving of the price per word would leave the first workload 35% more expensive and the second 9% cheaper. A modest fixed handling cost can erase even that saving.

**For the exporter, price a timely independent check first.** In our synthetic end-user comparison, WSE and a conventional review process agreed on **21 of 21** evidence patterns. Both missed a hidden dependency. When each statement appeared 16 times, both small models gave eight wrong answers a score of at least 0.90. No order could be authorized. The exercise leaves any commercial advantage for WSE and actual AI error rates unmeasured.

This private research note combines selected primary studies, exploratory calculations from published tables and one predeclared developer experiment. We reviewed public material through 17 December 2026. The [ledger](sources.json) identifies 13 responses for 12 studies, editions, access limits and the exact figures used. This is a targeted investigation. We lack the private transactions and randomized deployment needed to estimate a net industry effect.

## Who benefits when words get cheaper?

Suppose a supplier knows who will actually use a device. The buyer sees a polished explanation and must decide what to check before commitment. That gap in knowledge is information asymmetry. AI can change the price of closing it and the price of concealing it. A writing aid can help an honest supplier explain a difficult arrangement. It can also let someone with little supporting evidence sound equally well prepared. Style can become less informative if the cost of producing it falls most for the poorly informed. A clearer statement of a verifiable fact can still improve the buyer's decision.

On the buyer's side, AI could locate a qualification, match names across files or direct scarce reviewer time to a contradiction. It can also miss a correction or treat a supplier's sentence, its summary and a search result quoting it as three witnesses. A transformation derived solely from records the buyer already holds adds no independent observation once those records are known. Reducing the effort to understand them can have substantial value.

| Question | What the primary studies establish | What remains open |
| --- | --- | --- |
| Can expression get cheaper? | In a randomized writing experiment with 453 professionals, [Noy and Zhang](https://doi.org/10.1126/science.adh2586) report 40% less time and 18% higher graded quality. The [authors’ manuscript](https://shakkednoy.com/Noy%20Zhang%20NBER%20SI.pdf), p. 7, explicitly sets aside precise factual accuracy. | The cost of substantiating a commercial claim. |
| Can better writing widen access? | [Wiles, Munyikwa and Horton](https://www.nber.org/papers/w30886) report 8% more hiring in relative terms after algorithmic résumé assistance in a field experiment with nearly half a million jobseekers. They found no evidence of lower employer satisfaction. | Equivalence in satisfaction, or a general effect of generative AI. |
| Can assistance improve review? | [Choi and Xie](https://doi.org/10.1111/1475-679x.70052) report that use in accounting was associated with more detailed ledgers and faster month-end closing in platform data covering 79 enterprises and over 200,000 records. In a separate framed experiment, AI assistance improved average classification accuracy. Following recommendations that lacked consensus could increase error risk. | Causality for the platform associations, independent verification and losses avoided. |
| Does speed travel with quality? | In a staggered rollout to 5,172 support agents, [Brynjolfsson, Li and Raymond](https://doi.org/10.1093/qje/qjae044) report 15% more issues resolved per hour on average and uneven quality effects. [Dell’Acqua and colleagues](https://doi.org/10.2139/ssrn.4573321) report gains on selected tasks among 758 consultants, yet lower correctness with AI on a complex managerial task. | The mix of routine and exceptional cases in a trade file. |

Legal work illustrates the importance of the comparator. In one randomized law-student study [Choi and colleagues](https://doi.org/10.2139/ssrn.4626276) found speed gains with GPT-4 and small, inconsistent quality changes. [Schwarcz and colleagues](https://doi.org/10.1177/2755323X261427048) report better quality and productivity gains on five of six tasks in a trial with Vincent AI 2024, o1-preview and an unaided arm. Tasks and tools differ. These studies cannot measure a trend. A related warning comes from [ContractNLI](https://aclanthology.org/2021.findings-emnlp.164.pdf), Table 4. In that 2021 benchmark of 607 annotated contracts one system recorded 0.875 accuracy and 0.357 contradiction F1. These metrics ask different questions. Always inspect the errors that change the decision.

## How much text must the buyer process?

[Galdin and Silbert](https://agaldin.github.io/webfiles/GaldinSilbert_MakingTalkCheap.pdf), working paper dated 14 November 2025, study selected English fixed-price coding jobs on Freelancer.com with USD 30–250 budgets. The sample includes verified employers who hired and paid someone at least once, even outside the sample period. Their 1 January 2021 to 26 July 2024 sample splits around 30 November 2022. A platform writing tool arrived on 18 April 2023. External tool use is unobserved. Worker composition, posting volume and job descriptions changed. **These comparisons cannot assign the volume increase to AI.**

We recomputed the following from Tables 1 and A2 of the 124-page author file. “Considered” is an estimate based on activity, bid-list positions and timing rules that expand small sets and trim large ones, pp. 91–92. There is no record here of words actually read.

| Per posting | Earlier | Later | Later / earlier | Unit cost reduction needed for parity |
| --- | ---: | ---: | ---: | ---: |
| All applications | 28.92 | 62.67 | 2.167 | 53.86% per application |
| All proposal words | 2,574 | 6,936 | 2.694 | 62.88% per word |
| Applications likely considered | 12.13 | 17.38 | 1.433 | 30.21% per application |
| Words likely in that set | 1,050 | 1,904 | 1.814 | 44.86% per word |

Table 1 gives 957,442 applications for 33,112 postings and 1,723,462 for 27,500. Multiply each unrounded ratio by average proposal length, 89.03 and 110.67 words. For Table A2 multiply the reported counts per posting by 86.54 and 109.54 words per considered application. Allowing ±0.005 for each published two-decimal input puts the two word ratios in 2.693962–2.694508 and 1.812158–1.815071, respectively. These ranges cover rounding alone. Table 2 reports 990,001 pre-period applications in column 1. We could not reconcile that sample with Table 1 and excluded Table 2 from the arithmetic.

**Which cost is falling?** Let *f* be the original fraction spent on a fixed task per application, such as obtaining consent. If only the cost per word halves, relative expense becomes *f* × count ratio + (1 − *f*) × word ratio / 2. For the considered set, parity occurs at **17.72%** fixed cost. With half the original cost fixed per application, the two expenses become **1.757×** and **1.170×**. In the full inbox the fixed work alone already exceeds the old total. These are [sensitivity calculations](sensitivity.json). We chose the halving as an illustrative assumption.

Did tailored writing still predict performance? In Table 4, columns 2 and 5, the coefficient on the authors’ tailoring signal for five-star completion falls from 0.0158 to 0.0025, with robust standard errors 0.0017 and 0.0026. Both regressions control for reputation, bid, arrival and country. Only winners with observed effort enter, 8,185 and 1,659 respectively. The later window starts after 26 March 2024. Selection and changing composition could explain part of the difference. These regressions measure conditional associations with completion. They give no estimate of dishonesty.

## When can more convincing writing hurt?

In [Spitale, Biller-Andorno and Germani](https://pmc.ncbi.nlm.nih.gov/articles/PMC10306283/), 697 participants evaluated selected social posts. True GPT-3 posts were recognized more often than true human posts, 0.84 against 0.72. False GPT-3 posts were detected slightly less often, 0.89 against 0.92. The items differed. The paper cautions against overstating small effects. The main text reconciles 869 responses less 157 incomplete and 15 too fast. The Fig. 1B caption says 615 too fast, which would leave 97. We use the main text.

Consider the rounded scores as illustrative rates. Let *p* be the fraction of false items and *L* the cost of accepting one relative to wrongly rejecting a true one. The fall in expected loss from the change of item sets would be **0.12(1 − p) − 0.03pL**. At equal costs this reaches zero at 80% false. At 10% false it reaches zero at **36×** error cost. Allowing ±0.005 on each score moves the latter threshold across **24.75× to 58.5×** from rounding alone. Neither assumption estimates commercial prevalence or damage. Plausibility and cheaper drafting make fabrication a credible concern. These separate experiments do not identify the cost or success rate of a fabricated commercial claim.

Search can help or hurt. [Aslett and colleagues](https://doi.org/10.1038/s41586-023-06883-y) found in five experiments that searching to evaluate false news could increase belief, especially with low-quality results. [Renault and colleagues](https://doi.org/10.31234/osf.io/85quw_v5), preprint v5, report that models can match professional checkers' agreement on headlines and that restricting sources or disabling search can hurt accuracy. The decision-relevant question is what reliable, current evidence a search actually makes available.

## A controlled end-user question

We [fixed the design](design.md) and [all synthetic labels](assertions.json) at `6173b8f` before writing the experiment. The developer knew the merchant implementation. No external model, observed trader, live correspondence or human reader participated.

Two local multinomial naive Bayes classifiers learn from 24 authored English statements. One counts words, the other also counts adjacent word pairs. Each predicts whether the current order's proposed user matches, differs or remains unresolved. On 36 further balanced examples, **both got 23 right**. A constant unresolved answer got 12. Each model made 1 error on plain statements, 3 on paraphrases, 5 on qualifications and 4 on scope, out of nine apiece. Equal totals hide different mistakes.

We then treated 1, 4 or 16 exact copies as repeated observations, equivalent to raising each likelihood to the copy count under equal priors. That never changes the winning answer. It can drive the normalized score toward one. The reader using words and pairs interpreted “The operator matches. The user differs.” as a user match every time. Its score rose from 0.508207 to 0.760320 to 0.990505. The scores are uncalibrated. This is a controlled failure of a statistical assumption, with no implication for a particular generative model.

Assume a perfect reviewer resolves every score below 0.90. For each of the 36 statements, compare the resulting route with the authored reference under two possible source histories. This intentionally tests the **unsafe** shortcut of letting a prediction fill a reviewed field. Neither model writes to a business file.

| Reader | Copies | Human reviews / 36 | Wrong readings left / 36 | Changed handoffs / 72 |
| --- | ---: | ---: | ---: | ---: |
| Words | 1 | 36 | 0 | 0 |
| Words | 4 | 26 | 1 | 2 |
| Words | 16 | 10 | 8 | 14 |
| Words and pairs | 1 | 35 | 0 | 0 |
| Words and pairs | 4 | 19 | 4 | 6 |
| Words and pairs | 16 | 10 | 8 | 13 |

Grouping exact copies before scoring preserves the one-copy results. Without any adjudication the two models respectively changed 23 and 22 handoffs, missed 16 and 12 holds and caused 11 and 10 excess referrals. Categories overlap. Each denominator of 72 pairs repeats the same 36 statements under two conditions. None are independent field observations.

### Does WSE add anything at equal access?

The [study](study.py) runs the [merchant evaluator](../../../wse/commerce/engine.py) on the existing fictional AC-8 export. The claimant affirms the end user. Only the reviewed comparison, its declared dependence and multiplicity vary. A separate script models a competent reviewer working from a case docket with the same inputs and narrow standard.

| Reviewer evidence | Independent basis | Relies on claimant |
| --- | --- | --- |
| Agrees | Refer for a human decision | Seek evidence |
| Contradicts | Hold proposal | Hold proposal |
| Unresolved | Seek evidence | Seek evidence |

A declaration alone also leaves the question open. Seven patterns at three copy counts yielded **zero handoff differences**. All action permissions stayed off. This tests implementation on one stipulated rule. It cannot establish superiority over capable reviewers.

Three further interpretations share **one identical visible packet**. A genuine separate check supports referral. An undisclosed common origin should trigger a request for evidence if known. A favorable but wrong check masking an adverse fact should trigger a hold if the conflict becomes visible. Both methods refer all three. Even a perfect reading cannot distinguish them. Compare [missing notices](../notice/README.md), [authenticated receipt limits](../receiver/README.md) and [emissions estimates based on spending](../nv-environment/README.md).

## Two prices to negotiate separately

**Reading.** Normalize a correct review of one distinct statement to one unit. The capable reviewer groups copies and spends 36 units. Four copies mean 144 inputs and 1,120 words, against 36 and 280 originally. At 0.10 units per input, the model using both features costs 14.4 + 19 reviews = 33.4. It has only **2.6 units** for implementation and its four errors, or **0.65 per mistake** with zero overhead. Charge consequences to either the extraction or the resulting decision to avoid double counting. At sixteen copies, 576 inputs and 4,480 words, cost rises to 67.6 before losses. Grouping costs 38.6 at the same price, or 35.36 at 0.01. If manual effort halves, grouped cost at 0.10 is 21.1 against a baseline of 18. A correctly supplied structured field can eliminate this reading step altogether. It still needs a defensible source.

**A new observation.** Suppose seeking evidence delays a legitimate file at cost 1. A mistaken hold costs 3 instead. Referring an adverse file costs 100. Set all other route losses to zero. Let *p* denote the adverse share, *u* the chance of a usable answer in time and *e* the symmetric error rate given an answer. Otherwise the file stays open. The maximum fee before losing the advantage over asking is

**u × [(1 − p)(1 − 3e) − 100pe]**.

At *p* = 1%, *u* = 50% and *e* = 1%, this is **0.47515** units. At 20%, 50% and 10%, it is **−0.72**. A policy that requires following an unreliable check loses even at zero price. A buyer able to ignore it can keep the prior course. Of 36 stipulated combinations, 18 are positive, 12 zero and 6 negative. That count has no probabilistic meaning. With the same answer available to the conventional reviewer, **WSE's additional routing value is zero throughout**.

## A test that could change the recommendation

Run a consented shadow comparison with a competent process that already groups copies, tracks provenance and requests missing checks. Randomize reading assistance separately from access to one additional permitted observation. Keep the authority, deadline and information cutoff identical within each comparison. Log full intake volume and sampled work on skipped files. Have reviewers blind to assignment adjudicate both the recorded assertion and later independently established facts, retaining unresolved outcomes. Count labor, fees, rework, delayed legitimate files, missed conflicts and excess referrals **per proposed commitment**, clustered by common source. Specify acceptable error limits in advance.

Prefer the cheaper ordinary process if the assisted arm saves no net effort at comparable error limits. If only the new observation helps, fund its acquisition and correction channel. A change in the supply of plausible claims needs a separate sender-side comparison with a measured denominator of submissions and independently checked truth. A test holding incoming files fixed cannot capture that response.

## Reproduce

From the repository root, use the project's Python environment with the local commerce kernel built. The checks run offline.

```sh
sha256sum -c research/commerce/asymmetry/frozen.sha256
python -B -m research.commerce.asymmetry.study --check
python -B -m research.commerce.asymmetry.verify --check
```

[Results](results.json) include individual readings, truncated score millionths, routes, request digests, transitions and the full cost grid. The [second calculation](verify.py) uses integer products to check 216 scores, rechecks transitions and costs and recomputes [published-table sensitivities](sensitivity.json) from the [ledger](sources.json). Omit `--check` to print either report.

The raw public responses are not redistributed. To test a separately obtained exact copy, run `python -B -m research.commerce.asymmetry.verify --receipt AI-03 FILE` with its local path. PDF inspection needs PyMuPDF. This checks byte length, SHA-256 and text markers, including the cited cells for AI-03 and AI-04. A revised file or dynamic metadata may differ. Record a new edition before reusing the analysis.
