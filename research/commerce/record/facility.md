# Shared capital review · trial agreement

17 December 2026 · after the two independent trials · distinct synthetic exercise

## Why this merits its own test

A US maker has one staged accelerator lot and one purchase order. A financing desk considers a warehouse advance and a production advance in the same facility. One is backed by the lot, the other by the order. Both rely on proceeds from a later export unless there is a distinct, verified recovery. A bank is separately examining a documentary credit. A restriction can change four conversations in one morning. The underlying sale dispute by itself does not determine the bank's obligations.

The question is whether **two individually eligible proposals would use the same headroom or recovery twice**. An orderly manual review with the same links can reach the same result. Look for economic alternatives even when neither application can proceed as submitted.

## Before building

Use separate full replays of `export`, `inventory`, `po` and `credit`. Bind a common as-of day, planned action day, order, underlying contract, lot, goods, quantity, buyer, seller, financier, facility, owner and relevant party identities. Same currency. Funding records must agree on cash, gross exposure, stress, existing balances, protected costs and the priority of any shared proceeds. Inconsistency in the proposed join is an invalid bundle. A factual conflict inside a valid dossier is a finding.

A versioned synthetic policy requires the following.

1. For two fresh discretionary advances against one balance sheet, the lower of the common cash ceiling and remaining gross mandate is consumed once. Any missing premise is open unless a known bound is already exceeded. Keep the filing, mandate and actual current exposure separate.
2. The values for each security cannot together support more than the net proceeds legally available to this facility. A different allocation requires a documented separate source. Never add the lot to its own sale proceeds. Deduct senior claims and apply the supplied liquidation haircut once per pool. Recognized first-priority security still requires a scoped search and an independent opinion. Check for a cross-facility claim. Show a conditional ceiling and preserve unresolved restrictions.
3. A confirmed stop on the shipment prevents discretionary funding conditioned on it. Open evidence leaves this dependency open. A separately documented fixed-cost exit is a possible alternative subject to legal review. Show the cash consequence if there is no such right. Never assume a change of law extinguishes a debt.
4. Separately preserve the bank's response deadline, contractual review and any independent restriction. Never authorize payment or instruct dishonor. A hold on the shipment alone cannot decide the separate undertaking.
5. There is no implied permission to resubmit, reprice, fund or trade. Changing an input must invalidate evidence tied to it. Rebinding evidence is allowed only when constructing synthetic fixtures. No authorization paths.
6. Compare an unchanged day, the preceding regulatory edition, a change in law, a license restored, an uncured gap, an adverse claimant, repricing, hidden assumption, dispute, judicial restraint and a jointly eligible positive. Hold every established violation and recognize every fully eligible control on the defined finite population. Use a separate arithmetic oracle across exact-cent boundaries. No claim of incremental value without the same joint data for a capable reviewer.

Amounts are integer US cents. Test conditional maxima by exhaustive enumeration of a small grid, including a zero draw, shared and separate recoveries, prior claims, missing support, a bad time, negative free cash and both exact boundaries. Report regressions by class. This is a developer test. Keep any independently designed challenge separate and freeze it before results.

### Arithmetic contract for independent reproduction

The function `wse.commerce.facility.allocate(facts)` takes the following **already reviewed numerical inputs**. Integer cents only, inclusive dates reviewed upstream. All keys required. Money range 0 through 10¹² cents except `cash`, `cashBest`, `gross` which also accept negative values down to −10¹² cents (pre-existing deficit). No nested objects. No silently ignored extra keys. The sample is for arithmetic only.

```json
{"warehouse":2000000,"production":1500000,"cash":3500000,"cashBest":3500000,"gross":4000000,"first":4250000,"second":4250000,"firstBest":4250000,"secondBest":4250000,"relation":"shared","pool":4250000,"poolBest":4250000}
```

* `warehouse` and `production` are requested line amounts. Both can be zero for testing a ceiling. `first` and `second` are reviewed post-haircut post-priority line limits including other individual monetary limits. `cash` and `gross` are net remaining headrooms before either proposed draw. `pool` is the shared net proceeds ceiling, supplied only for `relation` equal to `shared`. For `independent` or `unknown`, both pool keys must be null. Unknown means independence or overlap remains unresolved.
* Every limit can be null. Each paired `Best` limit is a proven optimistic bound. It equals the exact value when known. If its exact value is unknown a bound may still be known. `gross` has no companion and, if null, has no known upper bound in this arithmetic contract. Unknown facts remain open. Active contracts with a zero draw still require the two line checks. No collateral is recognized for a missing opinion.
* `state` is `block` on any known combined or single-line excess, including an optimistic limit. Otherwise `open` if any necessary input is unknown or `relation` is `unknown`. Otherwise `supported`. `total` equals the sum of requests. `maximum` is the largest total that can be distributed across both lines ignoring the requested split, subject to every numerical limit. Return null when incomplete or infeasible at zero. `otherAfterWarehouse` is the largest production draw if the requested warehouse line stays fixed, also null when unknown or infeasible. No discretionary approval is conveyed.
* A caller should expect at least these four output fields. Reject invalid structures with ValueError. These tests do not cover import, entitlement, evidentiary truth or the bank's duty. Do not read valuation data from the future to fill an unknown.
