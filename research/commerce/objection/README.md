# The report disappears. Should the order resume?

[繁體中文](zh-Hant.md) · [Predeclared policy](../record/objection-plan.md) · [Decision code](../../../wse/commerce/objection.py) · [Experiment](study.py) · [Numbers](results.json)

**Withdrawing access changes what the reviewer can see. It says nothing about whether the objection was resolved.** In an earlier [independent test](../continuation-test/README.md), a file that required a hold became eligible for referral when the objection was withheld. The current view was identical to a clean record. Even a perfect classifier of that view cannot distinguish the two histories.

This is a separate, synthetic order review. The same equipment order and evidence about earlier service appear in steps 2–5. A separately authorized **custodian** records a dispute without keeping its source in the dispute register. A second reviewer can propose a correction. The order desk must accept that exact correction for the applicable scope. At no point can the model grant approval, make a payment or ship equipment.

| Step | Current file | Custodian's status | What the order desk does |
| --- | --- | --- | --- |
| 1 · `visible` | Hold | Clear before recording | Pause. If authorized, register the objection |
| 2 · `removed` | Refer | Outstanding | Keep the pause after inspection ends |
| 3 · `pending` | Refer | Outstanding | Obtain the order desk’s acceptance |
| 4 · `resolved` | Refer | Clear | Refer to a human decision-maker |
| 5 · `reopened` | Refer | Outstanding | Investigate the new challenge |

Try `no-access` separately. The institution cannot establish that it may use a complete history. Request an authorized answer. Do not inspect or retain an unpermitted copy. A fresh stop on the current evidence still controls. Neither a prior resolution nor a command-line flag can waive that stop.

## Reproduce

From the root, after [building the local kernel](../VERIFY.md), use a private scratch folder. The filenames demonstrate two different inputs. Their common origin here provides **no trust**.

~~~sh
for example in visible removed pending resolved reopened no-access; do
  python -m wse.commerce objection "$example" --brief en
done
work=$(mktemp -d)
python -m wse.commerce objection-example removed > "$work/order.json"
python -m wse.commerce objection-anchor removed > "$work/checkpoint.json"
python -m wse.commerce objection-review "$work/order.json" "$work/checkpoint.json"
python -B research/commerce/objection/study.py --check
python -B -m unittest tests.commerce.test_objection
~~~

In the private reader choose **Transaction → Service rights → What if the objection disappears?** Only named fictional cases are available there. The downloaded internal response excludes the journal. Neither the underlying source nor the custodian files enter the browser on this route. A deterministic digest of the **current review** still allows linkage and candidate comparison. The internal answer must remain private.

### The limits of a complete register

1. On the original `formerly-visible` input the [custodian function](../../../wse/commerce/objection.py) recomputes the prior stop and proposes a minimal event with a fresh random ticket. It refuses this operation with absent permission, expired permission or an absent checkpoint. It does not persist or dispatch anything.
2. Replay `private-alarm`. The ordinary current result matches the clean `ordinary` review byte for byte. In the augmented procedure the retained objection still stops the order, even if we omit the whole previously visible source. The ticket contains no source name, source hash or narrative. The issuer still needs a separate authorized way to investigate and challenge the stop.
3. Replace either the register or checkpoint alone with its earlier version. The check asks for evidence. **Replace both together and it incorrectly refers the order.** An intentionally incomplete but attested register is also indistinguishable from a complete one. A hash or signature alone cannot establish freshness, actual registration or correction coverage. An independently administered current record, recovery controls and order-to-case reconciliation are prerequisites.

Our internal history permits up to 256 events and uses trusted receipt ordering within a day. Different role IDs do not establish organizational independence. The correction binds the modeled service scope. If a correction is true only for a narrower set of facts, or a change matters outside that binding, a reviewer must investigate. A new revision cannot erase an outstanding issue merely by changing the terms. An unlinked new order may escape the check. A retained stop is a reason to pause, never proof of wrongdoing.

## How much can a status reveal?

We tested a deliberately small language of histories. Assume two possible tickets, an initially clear order and six observation points during a single synthetic day. The current file is always favorable. At each point either nothing happens or at most one event occurs. A new issue can open once. A reviewer can propose a resolution. The desk can accept that pending resolution, or the custodian can challenge a pending or closed ticket. A challenge returns it to the open state. This enumeration excludes other permitted event sequences such as replacement proposals. It has no timing or probability model.

[The study](study.py) generates the true ticket states before encoding events. It compares the custodian’s reduction against that independent grammar at **1,730 distinct prefixes** and checks all the same prefixes without permission. Of 1,243 complete histories, 1,168 end with an open issue and 75 are eligible. Reading the file alone would miss every remaining hold in this constructed population. Never lifting a hold would falsely stop 74 of the 75 eligible files. Neither rate estimates institutional error.

For each observation schedule, group histories with identical responses. A fact is known when every history in that group agrees on the answer. The numbers below count histories where the observer can settle each question, including a definitive negative.

| Responses seen | Distinct sequences | Did an objection ever exist? | Was any resolution accepted? | Number of issues still open |
| --- | ---: | ---: | ---: | ---: |
| None | 1 | 0 | 0 | 0 |
| Final only | 2 | 1,168 | 0 | 75 |
| Same final answer, six times | 2 | 1,168 | 0 | 75 |
| Third and sixth | 4 | 1,234 | 66 | 75 |
| Every point | 28 | 1,243 | 229 | 121 |

A final answer does not distinguish a correction already accepted from a file with no dispute. A series of answers can. Even if the history field were suppressed, the handoff alone would reveal precisely the same binary pause in this example. The system does not implement a distributed disclosure budget. Ask only for a necessary decision, on a legitimate version, at a justified time. Split duties and audit the **combined** answers across versions. An institution unable to support the necessary retention, correction or disclosure should decline this optional workflow. Existing controls still apply.

### Independent challenge

The [two independently scored panels](../objection-test/README.md) compare the complete procedure, a competent conventional register and both shortcuts. The conventional register tied on 73 decisions and the separate 48. In an additional 24-query test, responses on one version of a file left a pair of alternative histories indistinguishable. Changing to a second version could disclose which applied. The submitted file and permission to ask about that revision need their own review.

### What would change the conclusion?

A conventional register can implement the same rule. For a commercial trial, measure the original rate of objections lost between desks, the count of valid corrections that miss the deadline, and the labor and disclosure cost of reconciling either. Require a distinct action still available when the answer arrives. If the incumbent already retains and closes the same objections on time, this test offers no evidence of further commercial value. The [earlier dispute between the payment desk and warehouse](../joins/README.md) remains a different matter. There was no evidence of this additional agreement in that case.

**If the receipt or the latest copy is lost**, see the [two-office follow-up](../custody/README.md). A stable intake number helped with retries. Neither office could identify a common rollback.
