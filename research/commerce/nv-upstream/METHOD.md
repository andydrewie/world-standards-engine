# Three tests of a supplier deadline

[Interpretation](README.md) · [繁體中文](zh-Hant.md) · [Evidence register](SOURCES.md)

These are **post-inspection fictional sensitivities**. Each specification was pinned before running its own enumerator. Expected counts in the specifications are arithmetic checks. They supply no evidence for the premises. Each test compares an intervention with a conventional alternative and a condition in which the intervention loses value.

The programs are independent research calculations in Python. They do not run the WSE merchant evaluator, implement export law, establish document authenticity, move goods or authorize payment. C and D model hypothetical evidence delivery conditions. Nothing establishes that those delivery times, approvals or networks existed. All amounts in this appendix are invented USD per portfolio unless explicitly described as totals.

## 1. A notice meets an expiring reservation

[Design](design.json) · [Calculation](options.py) · [Results](result.json)

A firm reviews four finished-goods order lines on **10 April 2025**, one day after a notice in the historical calendar. Separate reservations support *future* builds for the same demand. Each affected future reservation exposes $100,000. We ask about a possible $60,000 supplier credit. A credit on a future commitment cannot undo the decision about goods already built.

- Counsel supplies the fictional classification and the absence of a license. L1 requires one. L4 is clear of this one issue. L2 and L3 require headquarters findings. Exactly one of those two will require a license. This condition defines the worlds for scoring. No earlier reviewer picks the unknown line by elimination.
- An unresolved line stays pending at the review. A confirmed covered line stops. No result authorizes an export. Other facts are assumed satisfactory for this exercise.
- Four reservation closing dates are 7, 10, 12 and 16 April. Same-day work counts before the cutoff. Calendar days include the weekend by stipulation. Real terms would need exact time zones, receipt rules, holiday conventions and a named authorized recipient.
- The firm knows its mapping. Exactly two slots have a conditional opportunity. A signed, authorized offer and documented affected demand must both arrive in time. There is no unilateral cancellation. In the main case no tentative election preserves priority.

There are 2 possible second covered lines, 24 order-to-slot permutations and 6 possible pairs of offered slots. We enumerate all **288** combinations. Each comparison uses identical worlds. Equal weights express the symmetry of the exercise. They estimate no historical prevalence. With 1,152 line reviews per condition there are 576 covered and 576 unaffected. These are dependent repeats of an invented four-line portfolio.

### What arrives by when?

The firm receives the stipulated notice on April 9, day 0, in A, C and D. The first firm action can occur then. We vary only the arrival of correct headquarters evidence and the supplier's definitive letter. The letter for L1 can be used without waiting for L2 and L3.

| Evidence condition | HQ / supplier day | Confirmed stops at +1 | Pending at +1 | Unaffected pending | Total unaffected line-days | Credits across 288 | Mean credit | Mean residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A, also A plus public map | 5 / 5 | 288 | 576 | 288 | 1,152 | 72 | $15,000 | $185,000 |
| Faster HQ alone | 2 / 5 | 288 | 576 | 288 | 288 | 72 | $15,000 | $185,000 |
| Faster offer alone | 5 / 2 | 288 | 576 | 288 | 1,152 | 108 | $22,500 | $177,500 |
| C | 2 / 2 | 288 | 576 | 288 | 288 | 144 | $30,000 | $170,000 |
| D | 0 / 0 | 576 | 0 | 0 | 0 | 216 | $45,000 | $155,000 |

For a covered line, the chance under these weights of assignment to any particular slot **and** that slot having a conditional offer is 1/8. Each live slot therefore contributes $15,000 to the two covered lines' combined mean when both have eligibility evidence. This gives an independent check on the order-first calculation and a second, slot-first spreadsheet formula. In a row for a reservation, look up its linked order and the later of the two evidence dates. Count the credit only for a documented affected line with a valid offer by the cutoff. The comparator matches every world in all 12 timing profiles and all three preservation conditions.

The model assumes perfect findings upon arrival, so **zero misses and zero false adverse findings are built into the main case**. The cost of abstention is visible. By assumption each pending pair includes one unaffected line. The two additional information families interact. Faster HQ evidence alone saves three unaffected line-days but earns no credit. The faster letter alone earns $7,500 more. Obtaining both raises the mean another $7,500 beyond those separate effects.

B has no orders, roles or private notice. The H20 policy watch is public from January 30. NVIDIA reported the requirement on April 15, five calendar days after the fictional review. We cannot score a competent public-only system as clearing or failing lines it never saw. As misuse bounds, treating silence as clearance at review would miss all 576 affected lines and treating uncertainty as a universal restriction would falsely flag all 576 unaffected lines.

### When the advantage disappears

- C earns the same credit as A in 216 worlds and one more in 72. D earns the same as A in 152, one more in 128 and two more in 8. Even D earns **zero** credits in 96 worlds.
- If a free conditional request at notice preserves every then-live opportunity until eligibility is verified, A, C and D each obtain 216 credits. If all slots already closed, all get zero. Unaffected delays remain different.
- With D's letter on day 0 and HQ evidence falling back to +5, mean credit is $30,000 and unaffected delay is four days. With immediate HQ but the letter at +5, the credit is $15,000 and unaffected delay is zero. With both falling back to +5, the results match A. Waiting exclusively for both until +6 adds an unaffected delay day versus A. Start the ordinary route in parallel where permissible. If neither route resolves a real case, keep the affected actions unresolved.
- In an additional identification check, even if the public observer somehow knows two slots are affected, each pair remains possible. For a selection of size k the maximum misses are min(2, 4−k) and maximum extra flags are min(2, k). These maxima are over the six possibilities. No deterministic subset removes both errors.

### Cost threshold

Illustrative extra preparation before a possible shock costs $0, $2,100 and $7,500 for A, C and D. Processing in the shock costs $1,600, $1,200 and $800. Each unaffected line-day costs $350. Conditional benefits after processing and delay are $12,000, $28,450 and $44,200, before preparation. Compare a single planning period with at most one such shock and no other benefits.

| Change | Extra preparation | Conditional gain | Break-even shock weight |
| --- | ---: | ---: | ---: |
| A to C | $2,100 | $16,450 | 6/47 ≈ 12.8% |
| A to D | $7,500 | $32,200 | 75/322 ≈ 23.3% |
| C to D | $5,400 | $15,750 | 12/35 ≈ 34.3% |

The ratio divides fixed cost by conditional gain. These costs are assumptions about alternative workflows, with no evidence of lower software costs. Under equal processing costs and equal timing the incremental gain is zero. With free provisional preservation, A to C saves only $1,450 conditional on a shock and A to D only $2,200. Neither covers the assumed preparation cost even at certainty.

If failed consent always restores the base case at no additional cost, and the conditional world mix stays unchanged, the threshold applies to the **joint** weight of a shock and usable early evidence. Additional legal, technical and privacy burdens raise it. Selective participation can change the mix itself. The test provides no estimated shock rate, consent rate, coverage fraction or recommendation to buy a network.

## 2. Is the early claim usable?

[Design](stress-design.json) · [Visible-file and audit functions](stress.py) · [All cells](stress.json)

The timing assumptions above give perfect answers on arrival. Challenge them with seven headquarters histories, nine reservation histories, three reliance policies and the same 288 worlds per cell. At day 0 a reviewer sees only a file. A new signature may arrive on day 2. The auditor later sees the actual covered set and any unobserved withdrawal. Correct ordinary findings and definitive letters by day 5 can still recover surviving opportunities. That free recovery assumption favors earlier experimentation. Mistakes count when made and are never erased from the scores.

**Face** trusts the first answer and printed letter. This deliberately weak comparison illustrates misuse. **Terms** checks the active revision, order and booking, contracting entity, authority ceiling and dates, fresh signature and effective deadline. It also requires a current, uncontradicted HQ answer. **Separate** additionally demands two agreeing findings with disjoint declared upstream dependencies for the uncertain HQ questions. This threshold is a hypothetical policy choice. A conventional reviewer can perform all of these checks.

| Change from ready, all other inputs favorable | What happens across 288 worlds |
| --- | --- |
| Reassigned reservation, group affiliate without a mandate, revoked signer or $30,000 ceiling on an indivisible $60,000 offer | Each history produces 216 invalid early requests under Face. Terms and Separate avoid all 216. Day 5 fallback obtains 72 credits. A lower ceiling does not automatically create a smaller enforceable offer. |
| Mandate starts on day 2 | A fresh signature then recovers 144 credits, compared with 216 at day 0. Acting on the premature letter gives no priority. |
| Earlier expiry visible in an amendment | Terms and Separate avoid invalid requests. Nothing remains recoverable. |
| Withdrawal before day 0 omitted from the file | Every policy makes 216 invalid early requests. No opportunity remains. The file is identical to the ready case in every matched comparison. |
| Two wrong HQ confirmations both derived from one stale register | Terms misses 288 covered lines and marks 288 unaffected lines adverse. Separate defers 576, including 288 unaffected. It preserves 144 credits including fallback. |
| The common source was actually correct | Separate still defers the pair. Compared with Terms it loses 72 credits and adds four days of delay to each of 288 unaffected lines. |
| Disjoint declared sources agree but both err | Every policy misses 288 covered lines and marks 288 unaffected lines adverse. In each case the visible file matches a world with the opposite coverage of L2 and L3 and correct answers. |

The last comparison is an identification problem. No rule can give a different answer on the same visible input without another observation or a choice to abstain. An authoritative confirmation of **current** terms and a separately established source for the disputed fact are more valuable than another copy. Record conflicting statements and the party responsible for resolving them. A cryptographic digest can preserve a particular mistaken assertion.

The base model's day 5 recovery is optimistic. A mistaken request could have an irreversible effect or undermine negotiations. The cells are conditional counts, never frequencies to pool as if equally likely.


## 3. What could a January watch actually buy?

[Design](advance-design.json) · [Advance calendar test](advance.py) · [All 96 timing cases and costs](advance.json)

This sensitivity considers **only the first reservation**, which expires on April 7. It would already be lost in every main case by April 9. Assume the firm knows the booking calendar in January and the supplier can agree to an extension through April 14 if a qualification dossier clears by the original cutoff. No buyer has to claim that an export restriction exists to ask for this contingency. Neither the reservation nor the right is established historically.

The January 30 public posting leaves 67 calendar days to the cutoff, compared with 40 at the February 26 annual filing. An April 9 company response is two days late. Public confirmation on April 15 is eight days late. The company's eventual notice date is used only to score the consequence. The filing is a comparison anchor. An earlier conventional review could have started even before January 30.

We cross four start dates, eight work lengths and three additional waits. The response in the precheck case is assumed accurate about supplier willingness alone. It arrives **before** qualification work starts. The 67-day window fits 65 days of work and a two-day answer. With 66 days of work, starting immediately remains feasible, while first waiting for the same answer would lose the opportunity. For a known infeasible duration, the tested strategy does nothing. A competent buyer can switch to immediate work, or work in parallel at its own cost.

The following rows apply when timely. A dossier costs $1,500 even if the supplier ultimately declines or the shock never comes. An early answer costs $200 per inquiry. The selective method fixes a two-line commercial watchlist before the event and asks only if the early slot belongs to it. All six watchlists are reported. The code gives the planner no knowledge of the eventual legal labels.

| Approach | Queries | Dossiers | Dossiers without a credit in shock worlds | Usable credits | Mean cost per portfolio | Mean additional gross credit in shock worlds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Public only, no booking access | 0 | 0 | 0 | 0 | $0 | $0 |
| Start from the calendar | 0 | 288 | 216 | 72 | $1,500 | $15,000 |
| Check willingness first | 288 | 144 | 72 | 72 | $950 | $15,000 |
| Preselected pair, then check | 144 | 72 | 18–54 | 18–54 | $475 | $3,750–11,250 |

A timely supplier answer saves $550 per portfolio over routine full preparation, with **no extra credit**. The break-even shock weight falls from 10% to 19/300, about 6.3%, against doing nothing. Repeating a successful analysis only on the best watchlist would hide as many as 54 missed credits in another. The offered slot must be both tied to affected demand and independently available for extension. If no such right exists or no shock occurs, the gross return is zero. Consent may be too slow, expensive or selective. Do not combine these assumed costs with the main scenario as an observed saving.

The response can come from a bilateral call supported by a current written confirmation. C or D could be useful only on demonstrably better timing, completeness or cost. No additional commercial right follows from a WSE implementation.

## Reproduction, dating and limits

Run from the repository root. The first command checks the entire included package offline with the Python standard library. The others print projections or result files to standard output.

```sh
python research/commerce/nv-upstream/verify.py
python research/commerce/nv-upstream/observations.py
python research/commerce/nv-upstream/source_index.py
python research/commerce/nv-upstream/options.py
python research/commerce/nv-upstream/stress.py
python research/commerce/nv-upstream/advance.py
```

The verifier checks pinned bytes, duplicate fields, chronology, 82 receipt records, map bindings, searchable spans, annual units and qualifiers, numerical reconciliations, 105 map entries, all timing worlds, 189 reliance cells and 96 calendar cases. It separately varies authority amount, party, line, slot, revision and dates. UP-100 through UP-105 were inserted into the chronological projection after the first extract. The earlier 99 observations have a separate content check. Offline verification does not authenticate a publisher or interpret a regulation.

**Optional original-body replay.** The additional command was tested with retained public originals, Python 3.12.14, lxml 6.2.1, Poppler pdftotext and pdfinfo 25.03.0 and dpkg-deb 1.22.22. Set `NVRAW` to a directory of the original local receipt pairs.

```sh
python research/commerce/nv-upstream/verify.py --raw-dir "$NVRAW"
```

[Acquisition helpers](intake.py) describe the capture format for a locally authorized public retrieval. Each key uses a JSON request receipt and a gzip-compressed response body. [Extraction](harvest.py) validates hashes of the uncompressed response bytes, rechecks SEC submissions by issuer and accession, follows the parent link for Form SD exhibits, compares each overlapping prior-year shipment figure and reconstructs the data series. The verifier checks the pinned byte fingerprints before invoking document parsers. For packages it inspects only the named HTML member in memory without installing or executing driver software.

No source originals are redistributed. A fresh retrieval can change navigation, timestamps, package availability, indices or byte layout. Keep a new edition separate and review any changes. Readers without retained originals can follow the [primary links and specific locations](SOURCES.md), inspect the [receipts](sources.json) and use the offline numerical replication. Metadata and offsets alone cannot reconstruct the original wording or establish that a modern rendering was public on an earlier date.

For the [stored series](series.json), HTML is decoded as UTF-8 through lxml's HTML parser. Script, style, noscript and identified inline XBRL headers are removed, text nodes joined and whitespace collapsed. Offsets count Python characters from zero up to the exclusive stop. Span hashes use UTF-8. The manufacturing section runs from the preceding heading through the start of Competition. The annual token probe searches the full resulting filing text case-insensitively for `\bH[ -]?20\b`. Driver rows separately require the exact device and subdevice pattern against the count of literal H20 tokens. PDF page numbers count the cover.

The [source register](sources.json) distinguishes the date of a measurement, filing, speech, product version and acquisition. For SEC disclosures we use the later calendar day of filing and UTC acceptance, preserving both. The technical appendices use reconstructed release dates. Call evidence uses attributed management statements on the public call even if the edited transcript came later.

**Article revisions.** We used the later of the issuer dateline and the UTC days of identified article publication or modification timestamps. Nine of 24 announcements have such fields. For the others, the dateline supports attributed statements subject to revision risk. Navigation, current summaries, HTTP delivery times and unrelated articles carry no retrospective weight. A [date correction](revision.json) moved UP-075 to June 1, 2026. UP-067–069 have a common article whose publication and modification both fall on April 14, 2025. A second capture for the downstream study produced the same digest over the whitespace-normalized text of the main article paragraphs despite differing page bytes. Neither constitutes independent corroboration of the claim.

**House posting.** We date a publication event, using no revised summary as earlier text. The linked PDF has January 29, 2025 creation and modification metadata and a January 30 HTTP last-modified header. The [letter index](SOURCES.md#us-jan-date) shows a January 30 dateline and a publication stamp of 14:04:58 US Eastern that day. It was modified on September 9, 2026. The separate [controls evidence for CT-037](../nv-controls/sources.json) checks the same letter and another January 30 publication. These support using January 30 as a reconstructed watch date. They cannot prove a specific reader saw the same bytes then. If this anchor is rejected, the advance grid separately shows the 40 days available at the February annual filing. The April notice and the supplier timing results in tests 1 and 2 are unaffected.

The 105 observations reference 59 documents grouped under 56 provenance labels. Common labels flag dependence. Different labels do not guarantee independence. No access to private evidence, customer identities, practitioner sign-off or assurance over actual transaction outcomes is claimed.
