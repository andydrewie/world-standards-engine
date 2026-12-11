# Taiwan 20 author contract v1

One cases/tw20/issuers/2330.json per ticker. Bilingual fields are **two nonempty strings** [English,Traditional Chinese]. No field below is optional except extra (defaults {}), site (as part of scope), mode (defaults require), scale (defaults "1") and note on an extra source. Every public screen must use an actual numeric fact from cases/tw20/public/{code}.json facts or a primary source extra with exact provenance. No estimates as public facts. Use each fact's actual period, boundary and units. Do not use unknown public values. Match as a numeric Decimal (string with no thousands separators). Prefer different metrics, mechanisms, roles, problems and authorities for each package. Minimum one and maximum four meaningful public tests per package. Avoid artificial tests like positive capital or having a disclosure.

    {"version":"1.0","code":"2330","name":"TSMC","sector":["...","..."],
     "extra":{"key":{"value":"42","unit":"...","period":"2025","scope":"...","boundaryZh":"...","asOf":"2026-09-01","field":"...","source":"some-id","url":"https://...","sha256":"...","version":"FY2025","locator":"p. 2 ...","rights":"..."}},
     "packages":[
       {"id":"2330-abc","family":"reporting","title":["Short question?","..."],
        "scope":["exact entity/boundary, subject and exclusions","..."],
        "authority":["Fictional committee policy or named public authority plus fictional decision rule, who must act and why","..."],
        "interpretation":["What the evidence supports and why the rule and comparison apply, limitations","..."],
        "assumptions":["Precise synthetic terms including any basis for thresholds","..."],
        "proposal":["Action label","..."],"fallback":["Distinct alternative safe to take e.g. restrict to desk study, specific rescoping","..."],
        "screens":[{"fact":"capital","op":"ge","threshold":"100","scale":"1","mode":"require","label":["Meaningful test","..."],"reason":["implication of the test and what to do if short","..."]}],
        "control":["A concrete approval, deliverable or other scoped evidence distinct from the screens","..."],
        "owner":["Specific responsible role","..."],"initial":"no","changed":"yes","effect":"condition",
        "next":["what would resolve missing or negative control evidence","..."],
        "limit":["Material unassessed risk, cost or other unknown","..."]},
        ...]}

IDs are code plus hyphen and lower-case ASCII slug. Choose two DIFFERENT families from reporting, supplier, equipment, investment, cyber, operations. Screens compare the exact published number times scale to threshold using lt, le, eq, ge, gt. Example scale "0.02" of actual capital for a hypothetical cap. Require mode means the criterion must PASS for proposal eligibility. Failure gives condition-unmet. Use trigger mode on at most one screen. A TRUE trigger activates the separate control. False trigger would exempt it. Every trigger MUST be true on published value, to make the dated replay meaningful. A require can legitimately fail. Give the reasons. For a separate evidence control initial and changed are distinct values among yes/no/unknown/conflict. Use varied challenges. No fake collaboration or approvals. Control applies to the proposed action only, effect condition or block when no. On 2026-12-12 see initial evidence, 2026-12-19 changed, 2026-12-23 withdrawal becomes unknown, action 2027-01-15. Fictional controls and limits. Fallback only authorizes deferring or narrowing the proposal with no commitment, no spending and no independent permission assumed. No invented costs or implied real policy. Dated TWSE facts form the default authority for public figures only. External normative authority if used must be separately located and verified. Focus on actual activities. Exact source mapping and substantive business consequences matter.
