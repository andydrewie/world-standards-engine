# When can the project team rely on a later date?

**A lower-cost shutdown depends on an approval the team cannot verify.** Keep a February fallback priced until both decision records arrive. If a reviewer later withdraws a record, reopen the schedule before releasing the outage budget.

**低成本停機方案仍缺一項可核實的核准紀錄。** 保留二月方案的報價，直到兩項核准都經確認。若紀錄嗣後撤回，在動支停機預算前重審時程。

[Exercise](../../cases/board/environment.json) · [Legal sources and interpretations](authorities/env.json) · [Event register](incidents/env.json) · [Public records and download receipts](env-sources.json)

## Hoping • a developer's capital decision

**Real activity.** The TWSE [1101 issuer](../../cases/tw20/public/1101.json) is 臺灣水泥股份有限公司, business ID 11913502. MOENV [EIA_P_13](https://data.gov.tw/dataset/151836) record 368 names that developer for the fourth difference analysis, Hoping Cement Plant in Hualien, file 1090013P. It lists 花蓮縣, 花蓮縣政府觀光處 and status 審核修正通過. The 2020-01-08 field is a fee payment date. [EIA_P_03](https://data.gov.tw/dataset/151829) record 9 lists a fifth analysis, 1140013P, document date 2025-06-30, as under review in that record. Obtain the latest instruments before using either. Neither index proves a binding milestone.

**Check the party.** MOEA IDA registry 11510.csv record 95274 lists 台灣水泥股份有限公司和平分公司和平廠 as producing under branch identifier 70749465, registration 99666610. The scenario asks the named **developer** to commit capital. A branch production record cannot evidence developer approval. TCC's [2025 report](../../cases/tw20/research/1101.md) pp. 112 and 116 discusses Hoping operations and continuous emissions monitoring across cement operations. Keep the separate Ho-Ping Power Company and its control claims outside this facility decision.

**Exercise only.** HOPING-1 supposes a signed, effective environmental statement, a definite commitment to commission dust containment by **28 February 2027 inclusive**, and a reviewed change limited to that date. This is a fixed physical milestone, with no business-day adjustment assumed. The equipment, dates, available crews, outages, commercial preferences, authority decisions, decision owner and internal routing are synthetic. No hearing, actual company project, legal delegation or permit is asserted.

| Plan from 15 January | Completion | Incremental TWD estimate at 12 December 2026 | What changes the choice |
| --- | --- | --- | --- |
| Bundle with March work | 20 March, day 64 | 3.4–4.9m | Needs a later deadline. Assume industry approval for 31 March. Environmental approval is unknown. |
| Separate outage | 22 February, day 38 | 6.1–7.9m | Six days in reserve. Lowest upper estimate among supported plans. |
| Parallel crews | 10 February, day 26 | 8.2–10.9m | Adds twelve days of buffer. A speed preference favors this route. |

The estimates cover incremental deployment only. Production loss, safety, financing, crew availability, contract change costs and permit conditions require separate evidence. The TWD 3.0m difference between the March and separate-outage upper estimates is a sensitivity to the assumed ranges. No realized saving is known. Before execution obtain the complete signed plan, delegated authority, approved engineering and safe shutdown path. After execution obtain commissioning results and verify any continuing obligations. Reopen on changed scope, delayed delivery, refusal, expiry, supersession or contradictory evidence.

### Recheck one changed record

Run from the repository root after building both Lean executables. Every new record below is simulated. These are independent branches from the same starting proposal.

~~~python
from copy import deepcopy
from wse.board import assess, evidence, example

initial = example("environment")
for state in (None, "yes", "no", "withdrawn"):
    p = deepcopy(initial)
    if state:
        p["cutoff"] = "2026-12-13"
        p["records"].append(evidence(p, "bundle", "agency", state, "SIM/agency"))
    a = assess(p)
    print(state, [(o["id"], o["status"]) for o in a["alternatives"]],
          a["recommendation"]["alternativeId"])
~~~

Observed with the local evaluator, missing or withdrawn support leaves March in review. Refusal blocks that plan. Matching affirmative records move the cost preference to March. The two February assessments remain eligible in all four branches. Check [independently authored probes](challenge/BASIS.md) for adverse changes outside this exercise.

### Supplemental timing matrix

[The timing probes](../../tests/board/test_environment.py) keep a separate engineering check outside the independent benchmark. The environmental research author generated 618 expected outcomes before the first supplemental run, after seeing the screen and its specification. The test pins the expectations by SHA-256 `c15cefc7f0bbc887a3419e49ebcd85f0302b8e9ebccefa4b974f2063fd7c765e`. These probes supply no independent legal review or new benchmark points.

The first 600 cross 25 pairs of approval states with four choices of proposed date and six completion dates. When approvals are uncertain, the expected result depends on whether every possible effective date gives the same conclusion. The remaining 18 vary each of three records across wrong actor, site, period, scope and future receipt, then remove a date or schedule completion before commitment. The compact run covers 80 cases. The full run groups up to four options per call, with separate records for each.

~~~sh
python -m unittest tests.board.test_environment -v
WSE_ENV_FULL=1 python -m unittest tests.board.test_environment -v
~~~

On the integration build, the 618 single-option and grouped assessments agreed with all expectations. There were 270 supported schedules, 270 blocked schedules and 78 requiring review. The grouped run also checked eligibility against each expected state and that no assessment authorizes execution.

**Separate display regression.** At `0699eab`, five investigation findings still labelled dates operative despite a missing baseline, excluded scope or absent original date. All five affected options remained in review. The supplemental matrix checked status and eligibility, so it did not expose this field-level error. The retained `test_no_operative_date_without_applicable_baseline` exercises those displays and `test_operative_date_tracks_effective_approval` checks that valid support still shows the original or amended date.

## Legal boundary adopted for the screen

These are human interpretations of [EIA Act O0090001](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=O0090001) and [Enforcement Rules O0090002](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=O0090002). They require a qualified reviewer to establish scope. The program cannot make that classification from an enterprise identifier.

1. **Identify the effective obligation.** Under Article 17 the developer implements the statement or assessment report and review conclusions. Record the exact approved version, project, developer, precise action and date. Review validity under Articles 16-1 and 16-2. Delayed commencement over three years can require current-condition analysis and completed review. Revocation of the development permit by the industry authority defeats the review conclusion. Refer expired instruments, correction orders and suspended projects outside this path.
2. **Screen the change.** Rule 36(1) identifies content under Article 6(2) items 1, 4, 5, 8 or Article 11(2) items 1, 4, 5, 8, 10–12. The example assumes a date integral to Article 6(2)(8) environmental measures. A planning estimate alone does not qualify. Rule 36(2) calls for forwarding for record through the industry authority in seven situations. These cover limited on-site relocation of non-protection facilities, imminent disaster or restoration, another law's tolerance, specified amended monitoring or test methods, on-site reductions of scale or capacity, improved treatment level or efficiency, and authority determinations of no environmental involvement or no adverse quality impact. Do not infer the last determination from management's opinion.
3. **Exclude fresh assessments.** Rule 38 covers increases of at least 10% in capacity, scale or route length, specified sensitive land-use changes, reduced treatment, potential worsening of impacts, adverse environmental quality effects and other authority findings. Dual consent can except the first two triggers only. Assess all independent triggers. Expansion after completion and operating permission returns to Article 5 screening. Set `ordinary` to false or unknown for exceptions, unclassified cases and out-of-model decisions.
4. **Verify the route.** Article 16 and Rules 37 and 37-1 require industry approval followed by environmental approval for this path. A difference analysis is usual. Qualifying minor or specified changes may use a comparison table, still with both approvals. Check signatures, jurisdiction, validity, effective sequence, conditions and the exact same revision. The two roles may sit within a local government. Under Act Article 2 and Rule 12 the competent authority depends on project and location. Verify today's remit before routing.
5. **Test the schedule.** Treat `baseline` as the checked current instrument before this proposed amendment. A recorded refusal or still-pending decision cannot support a later date. Missing information calls for review when the choice of date matters. A plan that meets either possible deadline needs no reliance on an extension. A miss under both fails. This is a timing check only. Site inspection, emissions, procurement, EIA classification, air permits and actual performance remain separate.

Article 23(1)(1) lists an initial TWD 300,000–1,500,000 range and correction for an Article 17 violation. A continuing failure can attract daily sanctions, with suspension possible in serious cases. Article 23(3) concerns force majeure and resumption of a correction period. It supplies no automatic extension of the original commitment. Restart after a stop can require verified improvements. The evaluator neither predicts sanctions nor treats a future miss as an infringement already committed.

**Version check.** The Act's [history](https://law.moj.gov.tw/LawClass/LawHistory.aspx?pcode=O0090001) traces Articles 16 and 17 to 30 December 1994 and the relevant Article 23 amendment to 8 January 2003. The 3 May 2023 amendment added Article 16-2. Central EPA functions transferred to MOENV effective 22 August 2023. The 28 November 2025 amendment changed Article 5. [Rules history](https://law.moj.gov.tw/LawClass/LawHistory.aspx?pcode=O0090002) dates the current Articles 36 and 37 text to 11 April 2018, with Article 37-1 added in 2015 and Article 38 last changed in 2005. The January 2025 and February 2026 revisions left this group intact. Effective fields refer to these scoped provisions, using Act Article 32, Rule 53 and [Central Regulation Standard Act Article 13](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=A0030133) for third-day commencement.

MOJ's 12 December 2026 retrieval reports consolidation through 4 December. Cross-check of the [ministry's recent notices](https://oaout.moenv.gov.tw/law/), [statutes](https://oaout.moenv.gov.tw/law/index.aspx?LawType=04) and [regulations](https://oaout.moenv.gov.tw/law/index.aspx?LawType=07) found no later change to this screen. The newest dated notice observed was 10 December. Recheck promulgations, local delegations and the actual project file before reliance, especially for 2027 projections.

## Mailiao • documented chronology, no strict historical replay

[MOENV's dated account](https://enews.moenv.gov.tw/moenv-news/zh-tw/News/2344) names FPCC. [EIA_P_10](https://data.gov.tw/dataset/151834) record 543, 1060811A, lists 台塑石化股份有限公司等15家公司, Yunlin, Ministry of Environment and Ministry of Economic Affairs. It covers fifteen developers together. Keep the disposition attributed to the company the ministry identifies. The issuer ID 86522210 comes from [TWSE](../../cases/tw20/public/6505.json), independently corroborated for Mailiao operations by three MOEA factory rows. No plant row alone allocates joint duties.

| When | What can be established | Evidence boundary |
| --- | --- | --- |
| 2 August 2019 to October 2024 | Construction started with a three-year build and trial commitment. Two extensions moved the date to 31 October 2024. | Later ministry summary. Original approvals and service dates needed for historical replay. |
| 27 June 2023 and 25 June 2024 | [Supervision minutes](https://data.gov.tw/dataset/34913) 91 p. 5 ask about October 2024 and further slippage. Minutes 95 p. 6 seek supplier documents and ask about EIA consequences. | Real contemporaneous warning questions. No proof the board saw them, that a supplier breached, or that a violation was then established. |
| September and 31 October 2024 | A third application was unsuccessful. Trials were incomplete at the operative deadline. | Later ministry finding. No verified date of refusal, internal go-ahead or notice. |
| 25 December 2024 | Minutes 97 p. 14 cite 30 September 2025 as expected completion in an extension **application**. | Post-deadline opinion. No approval established. |
| 8 April and 23 June 2025 | MOENV imposed TWD 300,000 and required correction by 30 September 2025. Its June release discusses award, installation, safety and complexity. | That correction date has a different function even though it matches the December reference. Order number, service, payment, appeal and verified closure remain open. |
| December 2025 onward | FPCC's 2025 sustainability report, issued August 2026, records a December operating permit, formal production on 29 December and an EIA penalty of TWD 300,000. Minutes 101 of 24 March 2026 discuss actual production. | Count the amount once. Formal production cannot date a trial or prove when correction was accepted. |

FPCC reports total emissions controls, stationary-source permits and EIA emissions standard controls on PDF p. 69. Project supervision was already asking about schedule risk. A dated approval check could put the unresolved milestone beside budget alternatives and keep a recovery plan active. It cannot accelerate equipment, verify safe operation or establish that a sanction was preventable. Minutes 101 pp. 13–14 also ask about displacement of water use and life-cycle GHG timing, citing p. 8-7 of an underlying plan. Obtain that signed version and measured records before treating these questions as enforceable obligations or quantified benefits.

**Other applications.** The [EIA_P_14 comparison-table index](https://data.gov.tw/dataset/151837) lists 1110504A for FPCC alone on a T504 storage change. TSMC's Zhunan advanced packaging project appears as 1080051F in EIA_P_10 and as 1130034F in EIA_P_14. The recorded industry authority differs between these files. Confirm the actual revision and authority chain. Nearby MOEA factory records establish business activity only. These anchors permit scoped hypothetical proposals. They supply no current site deadline.

## Screening, exceptions and independent reproduction

Search covered Taiwan's environmental agency series, the 20 retained issuers and three named banks, using legal names and eight-digit IDs from [the actor register](entities.json). Match exact business ID first. For names, normalize Unicode NFKC, whitespace and 臺/台. Review a contained name stem after removing 股份有限公司 as a candidate only. No automatic transfer from project titles, nearby plants, affiliates or trade names.

- [EMS_P_46](https://data.moenv.gov.tw/dataset/detail/ems_p_46), [public CSV](https://data.gov.tw/dataset/34101) returned 1,000 records with penalty dates from 1 July to 20 November 2026. These are bounds of the sample, with no completeness claim even inside that range. Record 594 matches China Steel by ID and name. A separate guest request for offset 1,000 returned HTTP 200 with the error `api_key 不存在。` No additional page was obtained. Resume with an authorized paginated export or agency archive. No key is included.
- [DOC_P_15](https://data.gov.tw/dataset/34106), Environmental Management Administration and former inspectorate, returned 195 records dated 23 March 2015 to 12 December 2023. Three exact FPCC names and one short form. Preserve record 103, 台塑石化公司, as unresolved for identity pending a legal ID or full order. P5805146 on records 65, 97 and 156 is a control identifier shared by several proceedings. Retain the revoked disposition and subsequent entry separately. No unobserved interval or null match implies compliance.
- **Citation discrepancy.** The Kaohsiung MS5 record cites [Air Pollution Control Act](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=O0020001) Articles 23(1) and 62(1)(4) for gas collection and the sanction. The statutory industrial range is distinct from the imposed TWD 330,000. For two hours of training the summary cites 環境教育法第23條第2款. The [2010 text](https://law.moj.gov.tw/LawClass/LawOldVer.aspx?pcode=O0120001&lnndate=20100605&lser=001) contained that item. The [2017 amendment](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=O0120001) uses a single paragraph with a TWD 5,000 trigger and one to eight hours. The broad duty fits. Obtain the actual order and calculation basis before resolving the citation or deriving hours.

The [receipts](env-sources.json) retain SHA-256 digests for original downloads, selected public corporate fields and one-based record numbers after CSV parsing. Download original CSV resources through the listed national dataset records. Save them under their table names, e.g. `EIA_P_13.csv`, and the MOEA registry archive as `MOEA_6569.zip`. Releases rotate. A digest mismatch requires a new snapshot and reviewed change. No original issuer PDF, meeting transcript or unfiltered enforcement export is redistributed.

~~~sh
python research/board/verify_env.py
python research/board/verify_env.py --archive /path/to/official-downloads
~~~

The first check reconciles the retained company, project, penalty and reversal records. The second additionally verifies all seven complete downloads, selected projections and the two penalty searches across all 23 names and IDs. These checks establish consistency with a snapshot. Authentication of private documents and legal sign-off remain external.

**Use terms.** Corporate data selections credit Taiwan MOENV, Environmental Management Administration and MOEA Industrial Development Administration under [Government Open Data License 1.0](https://data.gov.tw/license). The [MOENV declaration](https://www.moenv.gov.tw/announcement/publicdeclare/913.html) specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) where applicable with third-party limitations. The article summaries, analysis and translations are WSE's. Issuer rights remain with FPCC and TCC. No representations of endorsement, rights to third-party materials or permission to redistribute private evidence are made.
