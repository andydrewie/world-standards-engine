# Two audited consolidated balance sheets in annual Form 10-K

An ordinary U.S. domestic operating registrant following Regulation S-X Article 3 must include audited consolidated balance sheets dated at the end of each of its two latest completed fiscal years. The March 2026 joint reporting scenario evaluates whether the planned filing includes both statements and a corresponding audit report. The annual filing and the facility greenhouse gas report have distinct obligations and calendars.

## Operative record

The official annual CFR edition revised 1 April 2025 establishes the rule. The relevant language matches the March and December 2026 eCFR snapshots. The historical SEC final rules establish Form 10-K Item 8(a) and the smaller reporting company election in Item 8(b) before the modeled decision. The current SEC PDF provides a wording cross-check and has a later metadata modification date. Acquisition timestamps, exact bytes' digests, source roles, and permitted use are in [the source record](source.json). [Official CFR](https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xml/CFR-2025-title17-vol3-sec210-3-01.xml) · [Dated eCFR](https://www.ecfr.gov/on/2026-03-31/title-17/section-210.3-01) · [SEC 2020 Item 8(a) amendment](https://www.sec.gov/files/rules/final/2020/33-10786.pdf) · [SEC 2007 Item 8(b) amendment](https://www.sec.gov/files/rules/final/2007/33-8876.pdf)

17 CFR § 210.3-01(a) begins with the following sentence.

> There must be filed, for the registrant and its subsidiaries consolidated and for its predecessors, audited balance sheets as of the end of each of the two most recent fiscal years.

The first sentence is the operative requirement used here. The second sentence addresses a registrant in existence for less than one fiscal year and refers to the date of a registration statement. This package assesses a reviewed ordinary annual filing with two completed years and no separate predecessor scope. Paragraphs (b) and (c) exclude Form 10-K from the older-statement substitutions they describe. A supplied Item 8(b) election switches an eligible smaller reporting company to Article 8, which needs a separate assessment. [17 CFR § 210.3-01(a)–(c), (g)–(h)](https://www.ecfr.gov/on/2026-03-31/title-17/section-210.3-01) · [Form 10-K, Part II Item 8](https://www.sec.gov/files/form10-k.pdf)

## Evidence and decisions

The [interpretation](interpretations.json) defines seven facts and separates a reviewed legal classification from the filing evidence. The [rule](rules.json) applies that classification, Form 10-K scope, the two completed years, and any established Article 8 election before checking the required statements and audit scope.

| Evidence | What it supports |
| --- | --- |
| Form identification and FY end from validated SEC DEI concepts | A link between the XBRL report, its issuer and fiscal year. The prescribed annual filing and Article 3 scope remain reviewed inputs. |
| Two consolidated fiscal year-end statements | Inclusion evidence from an independently reviewed filing inventory, corroborated by issued-taxonomy facts where supported. Evidence must belong to the specific package and consolidated entity. |
| Corresponding audit scope | Separate review of whether the final audit report covers both dated consolidated statements of that issuer in the proposed package. XBRL supplies facts about the report. |

An explicitly missing comparative statement or uncovered period is an unmet prerequisite. Unresolved evidence for a required statement or audit leads to review. A known Article 8 election makes this specific route inapplicable, with the alternative route outside this release. The rule's earliest supported date is the pinned CFR edition date. Earlier editions, later substantive amendments, Form 10-K deadlines, Form 12b-25, detailed recognition and measurement, the remaining financial statements, and audit sufficiency remain separate work.

The joint scenario uses fictional issuer and facility records. Source research and machine review support a scoped investigation. Practitioner review and operational authorization are pending. The source package distributes citation and acquisition metadata, interpretation, and the limited federal text excerpt above. [GovInfo government works and copyright policy](https://www.govinfo.gov/about/policies#copyright)

## Reproduce

Install the pinned dependencies, provision the issued taxonomy cache, and build the evaluator from the repository root. The first command runs the joined annual reporting decision through the real adapter and evaluator. The second scores the expanded frozen suite, including the independently reasoned SEC cases. [Issued taxonomy setup and terms](../../../adapters/issued_reporting/README.md)

```sh
python -m wse formosa-us-annual-reporting --scoped-question
python tests/benchmark/run.py --lock research/benchmark/reporting-expansion-lock-v1.json
```

The normal scoped run returned a conditional result for the draft and recommended completion. The comparative period was explicitly absent from the draft. Completion satisfied both the financial and greenhouse-gas checks. The meter recheck alternative left the environmental threshold unresolved while satisfying the financial check.

An independent integration probe substituted the validator-accepted parent-only comparative fixture for the completion report and updated its linked digest. The processor still accepted the report. The financial finding became unresolved because the comparative facts used a parent-only dimension, while the environmental finding remained satisfied. The report identity uses an explicit synthetic CIK placeholder checked against the SEC submissions endpoint. [Parent-only comparative fixture](../../../tests/issued_reporting/fixtures/valid-parent-only-prior.json)
