# Register contract v1

Write one UTF-8 JSON list per research lane in incidents/{env,labor,banks,rights}.json. Each object has all keys below. Use null for unknown dates, amounts or statuses. Dates are YYYY-MM-DD when known. Preserve partial dates or ranges as strings. Fields in brackets are arrays. The short title, finding, intervention and limit use pairs [English, Traditional Chinese]. Other text may be English or original source labels.

~~~json
{"id":"lane-key","code":"2330","entity":"Exact legal name","relationship":"who this is relative to listed issuer","agency":"authority","jurisdiction":"TW","title":["",""],"order":"identifier or null","conduct":"date range","decision":null,"publication":null,"penaltyDate":null,"edition":"legal edition or precise gap","finding":["",""],"penalty":{"amount":null,"currency":null},"appeal":null,"reversal":null,"payment":null,"remediation":null,"sources":[{"url":"","locator":"","retrieved":"date","sha256":"","rights":""}],"before":"demonstrably available inputs","private":"then-internal","later":"later-only","reconstruction":"hypothetical exercise or none","prerequisite":"failure","intervention":["",""],"evidence":"what is needed","limit":["",""],"current":"current applicability limits"}
~~~

Record supplemental research, directions, controls, source attempts, selection, search coverage, deduplication and exceptions in {env,labor,banks,rights}.md. Historical outcomes alone never confer current applicability. For a grouped order use one entry and identify subcounts. Never duplicate a total across related orders.

For current legal authorities add authorities/{lane}.json, a JSON list. Each record has id (short ASCII), title, rule and limit (each a bilingual pair), url, locator, retrieved, sha256, rights, edition, effective (date scoped to operative provision or null with caveat). May include other fields. Each rule identifies authority, applicable actor and conditions, exceptions and edition. Send integration owner concrete proposed IDs and conditions before writing.
