# Review a transaction before committing resources

[繁體中文](COMMERCE.zh-Hant.md) · [What the NVIDIA evidence supports](../research/commerce/NVIDIA.md) · [Study index](../research/commerce/README.md) · [Verify the edition](../research/commerce/VERIFY.md)

**Private research edition · 17 December 2026.** A decision model for reviewing an action on specific terms. People supply the evidence, interpretations, authority and objectives. The result is an internal report. No payment, export, signature, allocation or publication is possible here. Use fictional records only.

## Five minutes with the product

Start with the local **Transaction → Shared balance** example or run the first command below after setup. Two teams each see room for their order. Combining the proposals reveals that neither reviewer has seen the whole commitment.

~~~sh
python -m wse.commerce batch shared --brief en
python -m wse.commerce batch returned --brief en
python -m wse.commerce batch released --brief en
~~~

<picture>
  <source media="(max-width:760px)" srcset="atlas/commerce/balance-en-small.svg">
  <img width="100%" src="atlas/commerce/balance-en.svg" alt="The two teams request 801 devices against room for 800. The batch goes on hold.">
</picture>

This [fictional policy](../research/commerce/record/balance.md) permits no overage. A physical return has no automatic effect on this limit. Independently canceling a reserved but unshipped unit can free space. Examples compare different histories. The model makes no choice of priority. A qualifying file can still change before action. Reconcile again with the live holder and apply separate controls that prevent simultaneous draws.

**Inspect the amount behind the total.** In **Transaction → Amounts**, compare *Offsetting errors* with *Reconciled*. The same $10,000 appears in both. One movement on the source says $6,001 while the ledger says $6,000. The other has the opposite $1 error. Check each amount against its own independently supplied movement before relying on the total.

~~~sh
python -m wse.commerce values offset --brief en
python -m wse.commerce values matched --brief en
python -m wse.commerce mentions --date 2022-05-23 --party ASUS --brief en
~~~

For the last command the supplier appeared in an outlook. A literal mention is public context. In the browser use **NVIDIA → Ecosystem → Names in the sources**. The separate [name index](../research/commerce/mentions/mentions.md) recovers firms inside collective lists. It never fills a missing transaction link. See the [protocol guide](COMMERCE-PROTOCOL.md) for the wire rules.

## Set up a private copy

Use the supplied checkout or unpack the private archive and [clone its local `WSE.git` folder](../research/commerce/VERIFY.md). Public main does not contain this edition. The archive preserves every Phase II commit required by the comparisons. No earlier history needs to be fetched. Keep this copy private.

Run these commands from the cloned repository root with Python 3.12, Bash and Git. Install [Elan](https://lean-lang.org/install/), the toolchain in [lean-toolchain](../lean-toolchain) and Python dependencies before going offline.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install jsonschema==4.26.0 referencing==0.37.0
lake build wse-commerce Wse.CommerceProofs
python -m wse.commerce list --brief en
python -m wse.commerce serve --port 8781
~~~

Open the printed loopback address on the same machine. Stop with Ctrl+C. Use the language switch for Traditional Chinese. The service checks host, origin and a page token. It offers no user accounts, secure vault, persistent ledger or production isolation. Keep it on a trusted local computer. Do not expose its port. All covered examples are synthetic. Never paste data belonging to an actual transaction into the reader. Do not open untrusted PDFs, screen captures or media.

**Without a build**, open the supplied saved reader in a current browser with JavaScript and gzip decompression. It shows precomputed responses to selected queries. No backend or credential is required. If a file viewer disables scripts, the supplied reading edition and vector PDFs work without the interactive controls. The approved film links still point to the earlier public release. A live evaluator is needed for free-form changes.

## Change the evidence

Here is a reproducible two-file comparison. The second proposal changes the ultimate user. Classification and physical custody can retain support. Identity, ownership, screening and license scope need fresh records. A review of the earlier user cannot resolve the later proposal.

~~~sh
d=$(mktemp -d)
python -m wse.commerce example export > "$d/v1.json"
python -m wse.commerce example changed-user > "$d/v2.json"
python -m wse.commerce evaluate "$d/v1.json" > "$d/report.json"
python -m wse.commerce compare "$d/v1.json" "$d/v2.json" > "$d/change.json"
python -m wse.commerce replay "$d/v1.json" "$d/report.json"
python -m wse.commerce pair changed-user --brief en
~~~

For a new amount, change only the proposed term. Keep the originals and recheck evidence bound to the old amount. Never rewrite its scope to make the file pass.

~~~sh
python -m wse.commerce example advance > "$d/base.json"
printf '%s\n' '{"proposal.amountMinor":3500001}' > "$d/edit.json"
python -m wse.commerce amend "$d/base.json" "$d/edit.json" > "$d/next.json"
python -m wse.commerce compare "$d/base.json" "$d/next.json" --brief en
~~~

In the live reader select **Transaction → Order review**, choose a case and use the change form or the complete JSON editor. Editing invalidates the previous result. Compare the new report with the old one. Download the request and result while the tab is open.

### Interpret the outer answer

| Field | What to check |
| --- | --- |
| `handoff` | `hold-proposal` means a restriction or conflict requires attention. `seek-evidence` means something remains unresolved. `reassess` calls for fresh review. `human-review` lets a person consider the case. |
| `previous` and `current` | The two reports within a comparison. Start with the outer result. Prior unresolved issues can survive a positive current file. |
| `reconsidered` and `retainedSupport` | Check which inputs, evidence or interpretations changed. The same status can have a different basis. |
| `checks`, `observations`, `relationships` | Trace each reason to the relevant links, source limitations, dates, permissions and assigned examiner. A missing item differs from contrary evidence. |
| `calculations`, `questions`, `worklist` | Read conditional numbers alongside the blocking and open findings. A cash ceiling cannot grant a license or settle a dispute. |
| `permissions`, `disclosure`, `digest` | Operational permissions remain false. Keep internal packets private. An external trusted digest can reveal file substitution. Anyone who controls both copies can replace both. |

Use UTF-8 JSON with unique keys, printable normalized strings, integer minor units, whole quantities and explicit calendar dates. Pass `-` instead of one input path to read standard input. A malformed file yields no decision and a nonzero exit. A **valid hold returns exit zero**. Read the result, never authorize based on a process code. Use `--brief zh` for Chinese terminal summaries. Omit `--brief` for machine JSON.

### Keep the record independent

~~~sh
python -m wse.commerce sequence gap --brief en
python -m wse.commerce sequence-example gap > "$d/sequence.json"
python -m wse.commerce sequence-register gap > "$d/index.json"
python -m wse.commerce reconcile "$d/sequence.json" "$d/index.json" --brief en
python -m wse.commerce batch-example shared > "$d/orders.json"
python -m wse.commerce batch-register shared > "$d/receipt.json"
python -m wse.commerce balance "$d/orders.json" "$d/receipt.json" --brief en
~~~

The register commands return **demonstration fixtures only**. A real process needs a separately controlled complete register, verified grant, value basis, cutoffs, issue history and controlled updates. For one proposal, `reconcile` compares every submitted prior version to the current one. For multiple proposals, `balance` checks whole devices and independently reviewed USD values across one stipulated line. A commercial invoice can differ from the amount charged to the line. These are different questions. See [history review](../research/commerce/history-trial/), [batch test](../research/commerce/balance-test/assessment.md) and [the wire protocol](COMMERCE-PROTOCOL.md).

## Ask a different question

| Run after `python -m wse.commerce` | Question |
| --- | --- |
| `history --date 2025-04-09 --actor exporter --mode A` | What could a receiving exporter reconsider then? Switch to B and forward to April 15. The financial estimate arrives separately. |
| `map --date 2025-04-15 --party TSMC` | Which published relationships could a reviewer examine? No particular order is verified. |
| `trial withdrawal --date 2025-06-04` | What does a discrepancy add while the authorized record is visible? Compare June 8. These are synthetic dates. |
| `inspection --at 2026-11-16T21:15:11Z` | What could a US public inspection filing justify checking before the printed edition? Check commencement separately. |
| `principal purchase` | Why can a 40% service share coexist with a concern about an indirect purchaser? |
| `queue shared` | Compare both orders of arrival. Can a reliable balance still leave an economically poor allocation? |
| `borrowing partial` | Can a $900,000 cost ceiling satisfy a $1 million ordinary minimum? Check the separate exception. |
| `borrowing unconfirmed` | Do we know the $600,000 cluster is still awaiting acceptance, or is the record missing? The supported ceiling is the same, the remaining opportunity differs. |
| `wire minute-after --at 12:01` | Repeat at `13:10`. When did the desk learn that the funds had gone? |
| `roles minority` | What if a 1% shareholder is **also the processor**? Compare `tier` with `below`. An order-level summary may omit the participant. Use the [full role review](../research/commerce/role-join/README.md). |
| `service permitted`, `service idle-right` | Did a prior customer hold an unused right to the same capacity? Compare `service interested` to see who corroborated the claim. [Rights and use](../research/commerce/record/service.md). |
| `continuation withdrawn`, `continuation continuing`, `continuation cleared` | A provider disabled new launches. What happened to prior allocations and to running instances that could join later? [Check the interval](../research/commerce/continuation/README.md) |
| `objection removed`, `objection pending`, `objection resolved`, `objection reopened` | Can the order return to review when a report disappears? Follow one [retained objection](../research/commerce/objection/README.md) on an unchanged current file. |
| `roles address` | Was the processor's address omitted when only names were checked? |
| `trace corrected` | Does a correction change the apparent custody link? See [EPCIS tests](../research/commerce/trace/). |
| `notice hidden` | Which unreported concern can both parties miss? |
| `demo ordinary`, `demo stress`, `demo advance`, `demo cent`, `demo delay` | How do the cash ceiling, one cent and another recovery day differ? |
| `joint change`, `joint amendment`, `joint restored` | Can the sale, lender response and bank presentation follow separate paths under one shock? |
| `lease --credits-end 2029-11-01` | Can one assumed day move the first principal payment? An actual indenture, hypothetical milestones. |
| `option receipt` | When could earlier receipt matter after fees, delays and a choice deadline? |
| `registry` and `schema request` | Which selected conditions run? What fields, references and interpretations do they require? |

### Read the original before accepting a draft

~~~sh
python -m wse.commerce intake "$d/base.json" --text "Pay USD 35,000 to affiliate ACCOUNT-9." > "$d/draft.json"
~~~

In the live editor, compare proposed terms with the referenced passages. Record a reason and explicitly confirm the intended terms. Confirmation changes a proposal. The beneficiary still needs verification. The [capture study](../research/commerce/capture/) includes synthetic documents, images, speech and video. Two readers can agree on the wrong number. Automatic screen access, an Astra integration and autonomous approvals are absent. The [signed exchange](../research/commerce/receiver/) and [privacy study](../research/commerce/privacy/) require optional dependencies and synthetic keys. Never exchange raw filings or customer data through this demo.

**Next** · [Independent Node reader](../research/commerce/consumer/) · [Audit and bounds](../research/commerce/record/acceptance.md) · [Reproduction](../research/commerce/VERIFY.md) · [Visual Atlas](atlas/commerce/README.md)
