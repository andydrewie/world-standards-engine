# Reproduce the comparison

[Decision](README.md) · [Primary records](sources.json) · [Predeclared design](plan.md) · [Fictional inputs](assumptions.json) · [Code](model.py) · [Tests](test_model.py)

Use Python 3.12 from the private checkout with the [commerce executable](../formal/README.md) built. These commands were run from the repository root.

~~~sh
python3 -B research/commerce/incumbents/evidence.py
python3 -B research/commerce/incumbents/model.py --check
python3 -B -m unittest research.commerce.incumbents.test_model -v
~~~

The [evidence checker](evidence.py) validates the ledger hash, identifiers, required references and date limits offline. This mode explicitly reports zero original files checked. The model re-evaluates the single order with the active experiment, checks the [earlier archived comparisons](../notice/results.json) at their pinned bytes, and compares all results against [the saved report](results.json) and [the table](worlds.tsv). Later archival controls and document counts are review context only. They supply no price, date, signal, capacity or decision to the June calculation.

## Primary evidence

Public first-party files were retrieved by HTTPS on 17 December 2026. No transaction service, customer, partner or paid feed was queried. Where dated regulatory answers or filings exist, use the answer or public filing day. Use the publisher's day for versioned release documentation. A later known edition displaces an earlier article date for its present wording. Transport metadata can reflect a rebuild. For live pages take the observed edition conservatively or use retrieval day when the relevant version cannot be dated more narrowly. The [ledger](sources.json) records the convention per row. Dates bound this selection. They establish neither market availability everywhere nor the first publication of any feature.

The 22 exact downloaded bodies and 31 selected ranges all matched in a separate original-file check. Only references, paraphrases and digests are retained here. To recheck privately held originals use the ledger's `filename` values in one folder. Run `python3 -B research/commerce/incumbents/evidence.py --originals DIRECTORY`. The checker has no network access requirement. A changed body, a missing file or a changed extraction fails this stronger check.

* Hash the HTTP response body after transport decompression, before decoding. Sizes are bytes. The checked files returned HTTP 200 at the recorded URLs. HTML extraction used lxml 6.1.1 with UTF-8, omitting script, style and noscript. The script specifies line breaks at block boundaries and removes empty HTML lines. PDF extraction used Poppler 25.03.0 with layout preserved. Plain text uses UTF-8.
* Range endpoints are inclusive and count from one in Python `splitlines()` over the extracted text. Join the selected lines and collapse whitespace to single spaces, encode in UTF-8 and check SHA-256. Use the editorial locator to inspect a changed live page, without silently replacing the old edition. Matching hashes check identity against a trusted ledger. They neither establish legal authority nor verify the claim itself.
* The Singapore annual launch release describes 23 June 2023 but this PDF was modified on 7 July. The joint release is dated 12 February 2025. An additional ABS FAQ had a restrictive marking and was excluded. A guessed carrier guide returned an access page. A DHL address redirected to sign-in. Some AWS release URLs failed and several older Oracle links redirected to a newer index. None supports an in-period claim. The AWS history and current carrier and data-provider descriptions are used only in the later comparison. No private access was attempted.
* No licensed content, restricted FAQ, search results on real persons, raw original or private deal records are redistributed. The material is purposive, English-language and incomplete. Multiple records from Oracle, the registry or other common publishers are related. Statements about products are attributable to those publishers. There was no procurement review, practitioner sign-off or independent test of the products.

## What was tested

The [design](plan.md) was fixed before computation. The developer knew the earlier case and supplied the new queue. The tests exercise arithmetic and preserve adverse examples. They are neither blinded nor an independent field trial. The source experiment compares a supplied file with a worksheet. The queue and economics use Python and have no formal proof.

A plan key such as `DDC-2-1` assigns the first two orders earlier access and the third bilateral access, with two service days per request and one officer. Each order has a distinct exposure in the invented example. Four references name three orders. A repeated reference points to the same observation and incurs one lookup charge. The tested invoices would change if each access route charged again. The same day can end one job and start the next. Completion on the deadline counts. A blank schedule entry means that order cannot qualify by the cutoff. No execution is assumed. Exact calendar-day order within a day is unobservable.

For each of eight paired plans, the table lists three substitute capacities and all eight sets of eligible orders. For example, `010` makes only the second eligible. Keep the three positions as text. A dash denotes no threshold or no feasible nonnegative premium. The same eligibility and capacity apply to both plans. Eligibility is an unobserved hypothetical state applied only for scoring. Neither operational scheduling nor case selection uses it. No probability or frequency is estimated.

~~~text
requests = orders whose review finishes by 8 June
changes = min(shared capacity, number of eligible orders in requests)
S = candidate changes − baseline changes
C = candidate lookup charges − baseline lookup charges
H = S × G − C
incremental net = H − (other candidate cost − other baseline cost)
~~~

G is a common improvement from zero to the prior stress endpoint, in integer USD cents. It already includes costs of the effective remedy. H is the headroom for the total net extra cost of a method over the comparison period, counting equipment, labor, ordinary costs saved and partner effort exactly once. A negative H requires offsetting savings. With positive S, the first nonnegative G is the ceiling of C divided by S. To earn a strictly positive return with integer cents, take the floor of C divided by S and add one cent. No selected pair has a negative C. For zero or negative S, a positive C cannot be covered. With zero C and negative S only zero G breaks even.

Intervals combine the stated endpoints and feasible subsets, never independent probabilities. The single cap models interchangeable actions with a common net value, no discount differences within the window, and no incentive to accept a harmful remedy. If requests have heterogeneous value, mutually conflicting rights or ordered acceptance, the capacity rule needs replacement. No conclusion about the globally optimal purchase follows from four access plans. All-C is a chosen bilateral comparison. A desk that can cheaply resolve a file another way is a further competitor.

Seven test methods enumerate all job permutations and reviewer allocations independently for 40 schedules, check the signs and thresholds of 192 rows, enforce time and authority boundaries and test duplicate references. All passed. Exact first-run outcomes for the earlier experiments remain separate.
