# What the earlier comparisons can tell us

One useful benchmark for this exercise is a careful person with the same evidence and a dated checklist. A machine can replay the arithmetic and each decision. Whether that capability improves a person's decision or saves work remains unanswered.

The independent assessment started from public revision `3370492ac3ec1ea408214b467b5d4751bc7934c0`. The studies below use different units and sometimes reuse the same records.

| Previous test | Finding | Consequence for this comparison |
| --- | --- | --- |
| [Board challenge](../../board/challenge/BASIS.md) | Both methods held the 15 known problems and accepted the 11 supported options. The simple checklist passed 13 of 20 unresolved options. It expressly omitted scope, dates, conflict and withdrawal. Five other unsafe clearances surfaced after that benchmark. | Give the conventional method the scope and date checks as well. Test both stale and current approvals. Separate new discoveries from original results. |
| [Three retrospective decisions](../../decision/README.md) | Every one of the 12 machine responses withheld the commitment. Assisted responses scored 30/30 on the rubric, compared with 27/30 for the public packet. The cases were selected after adverse outcomes. On a second six-tool ledger, both the text reader and WSE scored 18/18. | Distinguish an improved explanation from a changed decision. Supply supported proposals and near misses. Do not interpret points on a rubric as prevented incidents. |
| [Scope 1 effort comparison](../../scope/effort/README.md) | All three methods found five registered warnings and both affected conclusions. The worksheet and WSE reviewer knew the key. This was one familiar packet. [Independent transfer](../../scope/transfer/README.md) still required manual mapping. | Lock expected results before the new candidate runs. Separate evidence preparation, verification and review work. No person-time estimate follows from counting rows. |
| [Order rehearsal](../../../docs/TRIAL.md) | The sample used 25 checklist minutes and 30 assisted minutes. Both numbers were invented. | Neither amount belongs in an estimate of staff savings. |
| [79 treasury requests](../../treasury/challenge/README.md) | The original labels agreed with all 79 handoffs and only 73 detailed responses. A different reading explained six. A separate test found nine improper referrals among 13 ineligible replacement histories. | Test historical and current views separately. Pin individual reasons, relevant gaps, preserved findings and replay behavior. Retain the first score after corrections. |
| [Buyer file](../../treasury/crosscheck/README.md) and [receiver](../../treasury/receiver/README.md) | The buyer file initially produced eight unsafe referrals among 47 ineligible requests and missed one of 29 reasons. A shortfall remained provable despite a missing schedule. The receiver first referred one of 34 ineligible transfers. The corrected runs removed these errors on these examples. | Test a known restriction alongside missing facts. Watch for changed roles, ambiguous identity and the difference between receiving a file and having authority to rely on it. |
| [Board mandates](../../treasury/mandates/README.md) | In six fixed pairs different policy bundles added reasons in six and changed the handoff in four. A further 288 runs varied the facts near thresholds. | Change one fact when testing a single effect. Present related cases as variations of one proposal. |
| [Field scoring](../../treasury/field/README.md) | The first scorer agreed on 35 of 40 probes. Late handoffs could qualify and some incurred effort disappeared after a stop. The expanded set agreed on 56 of 56. | Keep all scored requests including failures. Treat a missing opportunity or unmeasured effort as unknown. |
| [Shipment comparison](../../chain/freight.md) and [tests](../../../tests/scope/test_freight.py) | The example preserves price and time when an emissions factor is absent. The method uses supplied mass, legs and one basis label. A declared common basis requires separate verification. | Distinguish zero from absent, track units and boundaries and check for overlapping emissions before comparing or adding amounts. |

## Checks repeated on the prior revision

Using Python 3.12.14 with bytecode writes disabled, the assessor ran the six freight tests, checked the ten saved treasury examples, rescored the treasury archives, checked the 300 mandate records and replayed the field scores. The six tests passed and the four checks reproduced the documented observations, including first failures. The examples and archive checks used recorded decisions. These checks did not rebuild Lean, rerun private workbooks, inspect original evidence or assess staff performance.

~~~sh
python3 -B -m unittest tests.scope.test_freight -v
python3 -B -m research.treasury.examples.check
python3 -B -m research.treasury.replication.verify
python3 -I -B research/treasury/mandates/verify.py
python3 -B research/treasury/field/score.py
~~~

[Earlier review constraints](../../../docs/review-legacy.md) also matter. A simulated template can carry assumed actors or dates. A stale answer can look plausible on the wrong history. A digest checked against a trusted copy can expose changed bytes. It cannot establish who signed, what they knew or which evidence is missing.
