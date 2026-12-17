# What could the earlier treasury checks already establish?

**All 20 variations agreed on each of three questions.** The incumbent also returned the expected gross value or unknown in all 20. This is a reason to preserve those checks. Matching a new implementation on the same questions would demonstrate agreement, with no evidence of improved accuracy.

[Twenty input rows](funding.csv) · [Independent judgments and reasons](funding-reference.csv) · [First observation](incumbent-first.json) · [Legacy adapter and scorer](incumbent.py)

The machine assessor fixed both table digests before running this comparison on 17 December 2026 UTC. The [capital policy](../../../docs/TREASURY-CAPITAL.md) and [gross exposure rule](../../../docs/standards/advance.md) were available before the study. The examples use the same fictional advance, on 15 December with evidence known on 14 December 2026.

## Reading the table

Each money field uses **USD cents**. A blank is unknown. Recovery is in whole days. Keep three decisions distinct.

1. **Reserve** tests whether the applicant can retain USD 30,000 after paying the advance, meeting committed costs and allowing for separate additional spending over 30 days. There are no receipts. With an unknown outgoing amount, known outflows put an upper bound on what remains. A bound below the reserve suffices for a hold.
2. **Exposure** tests whether gross outstanding plus the proposal is at most USD 100,000. There is no credit for collateral or guarantees. If outstanding balances are unknown and the proposal alone exceeds the cap, the breach is still known.
3. **Recovery** allows eight days of stock coverage and up to two more days. The supplied drill tests the stated interval. Qualification, the alternate site and the supplier are held constant.

**M01 to M02.** The USD 40,000 advance consumes the full gross headroom. Raising the forecast stress outflow from USD 25,000 to USD 45,000 reduces cash after stress from USD 45,000 to USD 25,000. Meeting the reserve now requires USD 5,000 less upfront.

**M03 to M06.** With USD 35,000 upfront, the reserve test is at equality. M04 adds a cent and fails that test. M05 removes a cent and passes. M06 instead leaves the amount unchanged and takes one more day to recover. It fails the recovery test alone. These calculations do not establish that the underlying transaction is permissible or that funds will arrive.

## What was scored

The [legacy capital check](../../../wse/treasury_capital.py) returns findings for C3 and C7. The [legacy exposure summary](../../../wse/atlas_exposure.py) returns the gross amount and limit finding. We used the [legacy proposal](../../atlas/advance.json) and its balanced policy with the numeric substitutions in the table and no guarantee. Those three baseline files matched public revision `3370492ac3ec1ea408214b467b5d4751bc7934c0` byte for byte. The incumbent's stressed cash amount appears in explanatory text. Its structured reserve state is scored, while the numeric amount is excluded from the direct comparison with that method.

The comparison has **20 rows**, 60 related policy judgments and 20 gross amounts. It covers the shared numerical questions only. The old dossier is deliberately silent about the new product chain. Giving it credit or a penalty for those checks would compare different evidence. No row represents an independent company or a person's decision. M17 can also exceed other limits outside this comparison. The table makes no claim about real-world performance, transaction approval or how much to advance.

To replay the old checks from the repository root with the project Python environment available, run the following command.

~~~sh
PYTHONPATH=. python3 -B research/commerce/challenge/incumbent.py
~~~
