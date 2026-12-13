# CODEX NEXT: improve WSE, make the film, remove this handoff

Prepared at Andrew Fai's request on 13 December 2026 for the **one existing Codex thread**. This is a temporary execution brief. The user will activate it by asking that thread to read and run `CODEX_NEXT.md`.

## One task, one chief, two ordered deliverables

1. **Part 1 — finish the bounded product improvements below, verify them, publish through the existing permitted workflow, and pin the result.**
2. **Part 2 — use that verified product revision to produce and publish the complete one-minute film specified below.**
3. **Cleanup — retain the durable delivery evidence, then delete only this temporary `CODEX_NEXT.md` in a normal cleanup commit.**

Use the existing thread and working context. Do not ask the user to create another thread, transfer three attachments, choose between routine creative options, or repeatedly authorize the same work. Up to ten total agents including the chief may be used where actually available. Keep one integration owner and clear ownership of files. Independent preparation can overlap: research, geometry, and sound tests can begin while product fixes run. Final product capture must use the verified Part 1 revision.

Read applicable AGENTS instructions and current release records. Preserve newer and concurrent work. Reconcile the findings against current main once; do not repeat the entire exploratory audit. A finding that has already been corrected should receive a precise evidence link and be closed without duplicating its fix.

### Scope and authorization when the user activates this brief

The activation message authorizes the bounded product changes in Part 1, the film and its presentation in Part 2, normal commits and pushes, required checks, merge and publication through the repository's existing permitted workflow, and final removal of this temporary brief. It supersedes earlier candidate-stage instructions to stop before publishing **these two work packages**. It does not authorize changing branch protections, security settings, repository visibility, operational business approvals, new paid infrastructure, license agreements, a project-wide code license, or outreach to other people.

Do not interpret `permissions.execute=false` or `permissions.publish=false` inside a fictional business assessment as a prohibition on publishing WSE software or this film. Preserve those business permission fields. Do not rewrite historical evidence to manufacture permission. Read an old candidate's stop instruction in its historical scope alongside the user's active instruction.

Use staged gates: local/source/semantic checks → commit/push and required CI → merge/deploy → inspect the actual deployed result. Live deployment checks cannot be a precondition for authorization to deploy. Respect actual access controls and automatic approval review. If a real action is rejected, record the exact reason, finish independent authorized work, and identify the remaining dependency; never bypass the rejection or falsely mark its gate passed.

## Part 1 — bounded product work

### Audit baseline and interpretation

The review examined main `7a2bbc23c629547feb7b601fb29bb534e3b055cc`, merged PR #9. The reviewed publication source is `1e930c04de22703aeeda657b428f73a540ef0ef6`, with the same tree as reviewed main. Use current verified HEAD after checking for later work.

The review inspected code, public UI, primary sources, retained CI logs, targeted pure Python/projection checks, and selected validation paths. It did not independently run the full native Lean/Arelle suite. Preserve that distinction. Embedded diagnostic code below is review evidence, not a new production evaluator or an instruction to preserve a defect.

The product's strongest current job is: **for a proposed business change, identify which prior support still applies, which questions need reconsideration, and the next action for the responsible role.** The fictional A1/A2 adhesive example, shared executive/team/audit/agent views, and retained dated reviews support this job. Keep the global charter and selected-model boundaries. Do not claim actual company adoption or measured savings.

### A1. Correct fallback guidance for the condition that actually failed

Observed at the brief-projection layer: when only the processor changes and a new adverse origin finding concerns the unchanged material lot, the answer correctly remains No but the fallback says to retain the qualified processor. The origin problem affects the same lot under either processor. Merely retaining the old processor does not resolve it.

Inspect `wse/chain.py` and `wse/brief.py`. Reproduce with the real native path in the configured environment before fixing. Baseline native reproducer:

```python
from research.chain.scenarios import CASE, baseline, change, event
from wse import chain

initial = chain.start(CASE, baseline())
step = change("source")
step.update(cutoff="2027-01-16", add=[event("origin", "no", "2027-01-16")])
review = chain.review(initial["packet"], step)
print(review["brief"]["reason"], review["brief"]["fallback"])
```

Make guidance respond to the failed or unresolved condition and simultaneous findings. Keep affected material on hold when origin or custody support is adverse or missing. Test both languages, negative and withdrawn origin, combined adverse findings, required versus optional conditions, and historical cutoff handling where affected. Preserve the native business result and earlier assessment identities if the correction changes only the presentation. The audit observed no false Ready or execution permission in this case; do not report a broader failure than was demonstrated.

### A2. Make the decision-history contract explicit and consistent

The supply path binds results to predecessors. The decision path in `wse/decision.py` validates drafts separately, cumulative evidence, and an unsigned outer checksum. In the review, removing an economic-only middle revision from `runs/decision/offer.json` and recomputing the outer checksum passed the actual history validator while the final draft and assessment digest stayed unchanged.

The diagnostic substituted only `decision.assess` with exact retained-digest lookup and still called actual `decision.validate`; it isolated the history validator and did not freshly run native evaluation. Reproduce through the native path here.

If the user-facing contract promises complete revision history, implement predecessor binding for the decision format with versioned compatibility and tests for removal/reordering of quote-only revisions. Preserve legacy records and their original identities; label their weaker history guarantee rather than silently rewriting them. Ensure current readers, exports, examples and regression expectations agree. Do not describe unsigned files as authenticated, tamper-proof, or signed. A trusted original checksum still detects wholesale alteration.

Do not turn this into PKI, account authentication, distributed ledgers, or a new history platform. Resolve the specific format and behavior contract.

### A3. Replace the bilingual error-message heuristic

The shared local server's short-message heuristic accepts a space followed by a CJK character as a bilingual application error. A duplicate JSON key can therefore echo input text:

```json
{"PRIVATE 財務":0,"PRIVATE 財務":1}
```

The review observed HTTP 400 with `{"error":["Duplicate JSON member 'PRIVATE","財務'"]}` using the exact decoder and handler in memory. English-only duplicate keys received the intended generic error. The CLI already suppressed both inputs. This code is inherited from the Scope 1 baseline; no remote disclosure, cross-origin bypass or HTML execution was observed.

Inspect `apps/scope/server.py` and `wse/records.py`. Use explicit application-error types or a known-error allowlist rather than inferring trust from text. Add the bilingual case beside the English-only private-error check using the full supported server path where available. Keep the correction focused.

### A4. Give readers one usable map of current decisions

Add one clear task-based chooser/index shared or consistently linked from the public root and local workspace. A reader should understand what they can try and where fresh inputs run without navigating release history.

Cover the existing supply change, buyer/electricity, equipment, design-input and trial-date profiles, plus links to the retained Scope 1, board/proposal, production and portfolio readers. Reuse existing routes. For each entry state the question, essential inputs, whether it is a prepared example or accepts fresh local inputs, and its launch path. Avoid implying that static Pages accepts private evidence or executes fresh local reviews.

Repair concrete guide seams: `--decision` currently prints URLs while the local root remains Scope 1; CHAIN labels retained an older “Test a change” name where the current control is “Order details”; DECISION says three policies despite four profiles; BOARD contains historical PR #4 checkout guidance. Verify against current code before changing each. Preserve historical URLs and runnable examples.

Make a small intake clarity pass: explicit labels, concise explanations of why a scope field matters, useful existing defaults/copy-from-current behavior, and clear unknown states. Preserve all required bindings and validation. A new progressive-intake architecture or a broad app redesign is outside this task.

### A5. Keep the README and release identity coherent

Keep the current decision-first opening and a static takeaway visible without clicking a link or playing a film. Consolidate repetitive release-era navigation behind the chooser while preserving source, scope, verification and setup paths. Keep English and Traditional Chinese content aligned. Named issuers remain public research subjects, not customers.

Add or update one concise current release/delivery record linking the accepted work, source commit, artifact, verification and publication. Preserve frozen acceptance records, with an explicit pointer explaining when a later publication instruction superseded a candidate-stage stop. Do not erase history or append new controlling instructions to old evidence.

Where existing permissions allow, set the already-working public app as the repository's website and use relevant descriptive topics. A metadata permission denial is a bounded administrator action and does not block either package. Do not repeatedly retry a denied action or select a project-wide license.

### Part 1 completion gate

- Findings A1–A3 are reproduced and corrected, or shown with evidence to be already corrected/not applicable at current HEAD. Do not silently waive a confirmed problem.
- Relevant native replays, boundary/regression checks and English/Traditional Chinese presentation checks pass. Use the required existing repository verification gate; record what actually ran.
- A newcomer can find a prepared example, identify where fresh inputs run, and navigate retained workflows. Launch instructions and real controls agree.
- Actual assessment semantics, source distinctions and prior records remain preserved. Document any intentionally versioned change.
- Commit/push, required final-change CI, merge/deployment and live checks complete through the authorized workflow. Record the product revision for film capture.

Do not wait for practitioner recruitment, a real customer trial, source rights for unrelated standards, Taiwan T4 endorsement evidence, broader jurisdiction coverage, a project license, or all 17 domains to be complete. Those remain separately recorded boundaries. No new model families, arbitrary contract extraction, QMS/ERP integration, user accounts, or automated external messaging are required here. The existing first-user pilot is a next step for the owner, not a prerequisite to finish this work.

## Part 2 — make the finished film from the verified product

The detailed production brief follows. Its ten roles and clip counts are guidance for productive coverage, not quotas. Reuse any earlier film assets that fit. The chief chooses a coherent direction and completes both aspect ratios; a storyboard, code-only animation, or render test is not delivery.

The technical findings above are handled in Part 1 of **this same thread**. The film must accurately reflect the resulting revision and must not claim broader guarantees than were established.


### Mission and authority

Act as the chief director, editor, and integration owner for a finished 60-second World Standards Engine film. Use the current model in this Codex thread. Direct a team of up to **ten total agents, including you**. Discover the actual available concurrency before dispatching work; if fewer seats are available, run the same roles in waves.

Repository: https://github.com/andydrewie/world-standards-engine

This is a production task. Deliver the rendered film, sound, captions, editable sources, verification, and its public presentation. A script, storyboard, animation code, screenshots, or a successful render test alone does not complete the task.

I authorize creation and revision of the film assets, their documentation, a focused README presentation, and the existing site's film player. Commit and push reviewable work as needed. After the prepublication semantic, local playback, and relevant regression checks pass, and required CI passes on the final change, I authorize merging the media-focused change through the repository's existing permitted workflow and publishing it to the existing GitHub Pages site. Then verify the deployed player and repair any specific publication defects. **For this film and its presentation only, this instruction supersedes earlier candidate-stage instructions to stop before merging or deployment.** It does not change branch protections, access controls, or any operational business authorization. Preserve unrelated concurrent work. Do not create paid infrastructure, buy assets, enter new license agreements, change repository visibility, or choose a project-wide code license.

The false execution/publication permission fields inside WSE's fictional business assessments concern the modeled business action. They are not instructions against publishing this authorized film. If an actual permission or automatic approval review blocks a publication action, do not bypass it: record the exact rejection, finish all independent authorized deliverables, and identify the remaining owner action. Do not repeatedly request authorization already given here or reinterpret a preserved historical acceptance record as a fresh prohibition.

Make routine creative and implementation decisions yourself. The chief can commission additional shots, replace weak takes, and change the cut when that makes the story clearer. Keep the final promise, evidence boundaries, and delivery gates intact.

### 1. Establish the current truth before designing the film

The audit baseline is merged PR #9 at `7a2bbc23c629547feb7b601fb29bb534e3b055cc`. Its publication source `1e930c04de22703aeeda657b428f73a540ef0ef6` has the same tree. Inspect current main and any newer work first, then pin the actual revision shown in the film. Do not silently discard later improvements or reconstruct an obsolete UI. If earlier film work is already underway, inventory its footage, scripts, scenes, and active ownership. Reuse suitable work and update the existing production; do not create a competing duplicate or throw away useful assets merely because this brief is newer.

Read the current README in both languages, `docs/EXECUTIVE.md`, `docs/CHAIN.md`, `docs/DECISION.md`, `research/executive/README.md`, `research/chain/product.md`, the actual scenario definitions, and relevant release records. Open the current public page and run the local supported workflow where needed. Read applicable AGENTS instructions and use available media/capture skills when they fit this task.

The current strongest story is a fictional qualified phone-box order. A proposed adhesive changes from **A1 to A2**. New tests support A2. The old buyer consent covers A1. The selected review distinguishes these **alternative responses** to the tested change:

| Buyer evidence | Selected supported checks | Actual presentation and action |
| --- | ---: | --- |
| Existing consent still covers A1 | 15/16 | Open · Hold for evidence; account lead obtains consent for A2 |
| Buyer explicitly refuses A2 | 15/16 | No · Hold the proposal |
| Written consent covers A2 | 16/16 | Yes to human review; production authorization remains separate |

These are alternative branches from the tested proposal. The written-consent branch does not override a refusal recorded on the same day. A supported-check count is neither a probability nor a compliance score.

The model's order is fictional: `example:works`, `example:retailer`, `Handset 9 · 256 GB`, site `TW-41`, RFQ 21, and fictional terms using published Apple requirements by analogy. The simulated 2027 dates are not evidence of real future events. Named companies elsewhere in the repo are public research subjects, not WSE customers or endorsers.

The operating mechanism is: proposed action and declared commitments → explicit scope and rule mappings → dated review findings → a scoped answer, specific work list, and reproducible earlier review. People still establish applicability, authenticity, and authority. The app evaluates supplied findings; it does not automatically read arbitrary contracts, perform laboratory tests, obtain buyer consent, or stop a production line.

The new executive work reuses existing Lean semantics. It does not formally prove every Python mapping, calculation, or sentence. XBRL is operational in selected reporting workflows. The new MP Materials filing facts support research context and do not drive the adhesive or buyer gate. Keep those distinctions if either technology appears in the film.

### 2. The audience, promise, and story

Make this relatable to someone who has never heard of Lean, XBRL, assurance standards, or supplier qualification. A person should understand the problem from an ordinary object and one changed detail.

**Audience takeaway:** “When something changes, WSE helps show what is still supported, what needs another look, and the next question for the responsible person.”

**Creative premise:** a small change can leave an important approval attached to the wrong version. Show the change, the mismatch, the consequence, and the useful next action.

Taiwan should be a meaningful setting. Show a recognizable, accurately shaped island and a restrained sense of manufacturing connected to the world. Then make a clear visual transition into the fictional order. Do not depict a tracked phone journey, imply that every component was made in Taiwan, place fictional packaging work inside TSMC, or use customer logos as endorsements. The broader ambition should remain apparent: the mechanism concerns business decisions, with Taiwan as the starting context.

Tell one complete story. The minute does not need to enumerate the entire repository. Additional capabilities can appear in a short, accurate closing glimpse and the companion page. Do not substitute feature-count graphics, famous-company logos, or historical fines for a useful demonstrated mechanism.

### 3. Editorial baseline: sixty seconds

Use the following as a complete starting screenplay. The chief may improve wording and shot boundaries after a timed animatic, without adding unsupported claims. Keep approximately 115–135 spoken English words and enough silence for the decisive visual to register. Measure the generated narration, including the spoken forms of A1/A2 and fractions; do not solve a crowded cut by speeding it unnaturally.

#### Voiceover draft

> Before a product reaches your hands, someone has to decide what can change.
>
> Here in Taiwan, those decisions connect to the world.
>
> In this fictional order, a new glue passes testing. But the buyer's letter approves A1. The proposal is A2.
>
> World Standards Engine links the change to requirements and dated evidence.
>
> It shows what still holds, what needs review, and who should act.
>
> Fifteen of sixteen checks are supported. Keep A1. Ask the buyer for consent.
>
> Two possible replies. A refusal: same count, hold the change. Matching consent: ready for human review.
>
> An authorized person still decides.
>
> When a proposal changes, review its support again. The earlier review remains available.
>
> World Standards Engine. Know what supports a decision, and what would change it.

#### Shot and sound plan

| Time | Picture and action | Meaning and sound |
| --- | --- | --- |
| 00:00–00:05 | A well-composed 3D Taiwan coastline/environment establishes the point of view. Restrained abstract connections imply exchange without claiming measured routes. | Taiwan is the setting, the world is the context. No company pins, traced shipments, or lengthy opening logo. |
| 00:05–00:09 | Cut to a neutral tabletop and an original generic phone box. Introduce “Fictional order · TW-41.” The map disappears before the fictional order begins. | A familiar object enters an explicitly illustrative story. Paper movement and a restrained workshop texture establish physical reality. No object crosses the cut as if traced from a real factory. |
| 00:09–00:18 | Macro A1/A2 material comparison. A2's testing is supported; the old consent's scope remains visibly A1. The camera settles so the mismatch is readable. | The viewer understands the problem before being asked to trust software. Use an abstract evidence card or genuine review field, not a fabricated corporate consent letter. The music briefly makes room for the reveal. |
| 00:18–00:29 | Transition into a genuine WSE screen. Show proposal, decisive finding, and “Open · Hold for evidence.” Connect the exact proposed change to the relevant evidence. The product plane becomes frontal and readable. | A concrete answer grounded in selected requirements and evidence. Preserve the question “Ready for human review?” when the answer is cropped. |
| 00:29–00:34 | Focus on the account lead's request. Retaining A1 and obtaining A2 consent are explicit. | The next action comes BEFORE the possible replies. Show preparation of a request, not a sent notification or manufacturing authorization. |
| 00:34–00:44 | The same tested proposal visibly branches into “Two possible replies”: refusal and matching written consent. Use actual output labels and the 15/16 versus 16/16 values when readable. Keep the earlier Open 15/16 visible as the common parent if the composition allows it. | An explicit refusal differs from missing consent even at the same count. Never play refusal followed by consent as one chronology. “Yes to human review” stays together. |
| 00:44–00:52 | Label the view “Original order / Proposed change.” Compare the retained original A1 review with the tested A2 proposal. Show the earlier review, the mismatched consent, and an unchanged supported finding. | This compares existing evaluated records. It does not continue either possible buyer reply or invent a new event. No “tamper-proof” seal, erased history, or auto-sent message. |
| 00:52–01:00 | A concise brief and generic human review surface resolve into a stable WSE wordmark, short promise, and one useful destination. The final frame also works as a poster. | Musical resolution and breathing room. The tool supports a human decision. Give the title and takeaway enough time to read. |

Preserve the current app's wording where it appears. Traditional Chinese localization must preserve “可送人工審查” rather than imply “已核准.” Use clear Traditional Chinese captions reviewed for Taiwan usage, not a mechanically converted Simplified Chinese track.

Do not splice the existing processor-withdrawal fixture into the adhesive chronology: that withdrawal starts from the baseline and concerns a different evidence stream. The default film uses the already-preserved original/tested reviews, so it does not depend on creating another scenario. An optional consent-withdrawal pickup is acceptable only if it is separately modeled and actually replayed from the written-consent branch on a later date, with that relationship clearly labeled. It must replace an equivalent beat and narration, not expand the minute or become a new completion dependency.

### 4. Visual direction and exploration

Create cinematic depth through camera placement, lighting, materials, parallax, occlusion, and motivated transitions. Use true 3D for the island/product world where the selected renderer supports it. Do not deliver a website scroll, a flat slide deck with zooms, or a continuous orbit around floating browser screenshots.

Start from a restrained material system: warm paper, deep teal, soft industrial light, one warm accent, and explicit status words. Unknown, refused, and ready-for-human-review need distinct words and shapes as well as color. Use readable typography and tactile geometry. Avoid generic neon dashboards, endless glowing network spheres, unnecessary code rain, and visual density that hides the decision.

The chief should test **three inexpensive treatments**, each as an 8–10 second rough opening plus a complete minute's beat outline:

1. **Small change, wider consequence:** glue seam → evidence mismatch → WSE next action.
2. **The island of decisions:** Taiwan → ordinary object → one change → review.
3. **The approval attached to yesterday:** the proposed product changes while the approval stays attached to A1.

Choose one coherent direction based on immediate comprehension, emotional interest, truthfulness, readable product evidence, and feasibility. Record a short reason. Do not finish three separate films and attempt to join incompatible styles. Lock one creative bible and shared asset kit before expensive rendering. Additional B-roll must belong to that same world.

Use the actual current UI for the key product beats. Capture it with supported tools or render verified local pages; keep a source revision and scenario identifier for each capture. Motion graphics may explain a result, but must not invent controls or functionality. Avoid keeping text on skewed 3D planes while the audience needs to read it.

Use an accurate coastline source, such as Natural Earth's public-domain physical coastline data, with the acquired version and processing recorded. Check the resulting orientation and recognizable shape. Existing decorative Taiwan art is a reference, not surveyed geography. Fact-based city labels need supported coordinates. Terrain is either verified data or clearly stylized. Keep major factual evidence in the source ledger, not in tiny unreadable disclaimers.

### 5. Ten roles, one chief

Ten is a coordination budget, not an instruction to saturate ten expensive rendering jobs. Assign distinct outputs and ownership. Start ready work immediately; reassign idle roles to specific missing shots or repairs.

| Seat | Role | Owned deliverable |
| --- | --- | --- |
| 1 | **Chief director/editor** | Final script, creative bible, accepted shot list, edit decisions, final timeline, publication and completion report |
| 2 | **Story and animatic director** | Timed script, treatment prototypes, legibility/comprehension pass, editorial pickups |
| 3 | **Taiwan world artist** | Island/coastline/environment, contextual connections, opening and closing camera variants |
| 4 | **Product and macro artist** | Generic phone box, A1/A2 material change, glue seam, tactile object transitions |
| 5 | **Evidence and decision motion artist** | Correct A1/A2 binding, alternative-response branches, selective reopening and dated-review visualization |
| 6 | **Product capture specialist** | Genuine English and Traditional Chinese UI states, precise interactions, source/scenario capture receipts |
| 7 | **Alternative-take and B-roll director** | Distinct cutaways, transition bridges, second opening, reaction/hold shots under the locked bible |
| 8 | **Sound and localization producer** | Timed narration, original or usable licensed music, foley/SFX, sound mix, EN and Traditional Chinese captions |
| 9 | **Render and finishing producer** | Shared render queue, scene compatibility, color and codec consistency, vertical recomposition, validated exports |
| 10 | **Independent truth and viewing reviewer** | Claims ledger, UI/state checks, source/rights checks, semantic and phone-viewing defects; cannot self-approve their own authored shot |

The chief is responsible for integration. Workers do not edit the shared master timeline or independently change the voiceover. Use role-owned directories or isolated branches/worktrees where appropriate. Each handoff states what changed, the evidence state shown, render settings, and any unresolved problem.

### 6. Coverage: enough choices for an actual edit

Plan approximately **22 useful candidate clips**: ten main shot assets, eight B-roll/transition options, and four alternative hero takes. A clip is a selectable visual unit, not a required insertion. The chief may consolidate these when the coverage is already sufficient or commission targeted replacements. Never pad the final minute to include everyone's work.

Useful options include:

- Two Taiwan camera approaches with different pacing and the same geography.
- A phone-box macro with the material seam, plus a wider alternative establishing the ordinary object.
- Two ways to reveal that the letter still names A1.
- A quiet hold on the exact evidence request and role.
- A version-binding close-up linking A1 to its old consent.
- A branch split that remains readable in portrait composition.
- A material-change cutaway that bridges the physical object and the real UI.
- The preserved original and proposed-order reviews in a clean depth composition; a withdrawal shot is optional only under the explicit scenario rule.
- A restrained work-list-to-reviewer handoff.
- One strong ending and a simpler alternative that holds the final takeaway longer.

Give key shots approximately one second of usable handles before and after the editorial action where practical. Render high-resolution only after the animatic and representative look test are accepted by the chief and truth reviewer. Reuse objects, materials, cameras, source captures, and approved textures.

Each asset manifest must identify `shot_id`, owner, creative-bible version, source commit, claim IDs, scenario/branch, aspect ratio, frame rate, frame count, action in/out, available handles, files, rights/source record, and file digests. Include a low-resolution preview and a still contact sheet. Include alpha/depth/mattes only where the edit needs them. Preserve source scenes/scripts and all accepted generated assets so the film can be recut without asking a model to recreate them.

### 7. Tools, timing, sound, and resource use

Choose the best renderer and workflow actually available. Blender, Three.js, another capable 3D renderer, or a mixed pipeline may work. C++ is welcome only if it solves a real production need; it is not a quality requirement. Inspect available versions and make a short scene/capture/encode test before committing to a pipeline. A tool being installed is not proof that hardware acceleration, fonts, codecs, or a render path work.

Use one managed render queue. Default to one heavy render, or two only after measuring memory and throughput. Parallelize story, source checking, geometry, UI capture, sound, and QA while renders run. Checkpoint at accepted scene and edit milestones. If a renderer fails, try a materially different supported implementation without compromising the agreed story; do not spend the whole task repeating a broken command.

Master timeline: **60.000 seconds, 30 fps, 1,800 frames**. Deliver a **1920×1080 landscape** composition and a deliberately recomposed **1080×1920 portrait** composition. Portrait is not a center crop of unreadable desktop screens. Keep the same story and narration, while changing framing, label placement, and UI crop.

Use a natural, intelligible English narration voice available through authorized tools. Record the tool and voice accurately; do not imitate an identifiable person's voice. A Traditional Chinese voice version is a useful optional extension only after the required masters pass and a suitable voice path is available. It is not a reason to leave the English masters unfinished.

Deliver 48 kHz audio, a measured mix targeting approximately -16 LUFS integrated and a true peak no higher than -1 dBTP. These are chosen delivery targets, not claims about platform requirements. Preserve narration, music, and effects stems. Duck music around the A1/A2 reveal and key product action. Sound should connect scenes: paper, a restrained machine texture, an evidence-card sound, then a human-scale resolution. Avoid generic dramatic alarms or constant whooshes.

Use original assets or assets with clear reuse terms. Save licenses and attribution requirements with the production record. Do not use corporate logos, private documents, a real person's likeness, or commercial music to manufacture credibility. Public UI captures must show only the published fictional demo or authorized sanitized material.

### 8. Claims and editing rules

Create a claim ledger before final rendering. Every spoken, written, numerical, and visually implied claim receives a source or is identified as illustration. The truth reviewer must inspect the final frames, not only the script.

Hard boundaries:

1. The Taiwan shot is context; the order is explicitly fictional. Show the fiction label clearly when the order begins, not only in end credits.
2. The research map is not an individual device's chain of custody. No aircraft, ship, or glowing token should imply a verified route across its heterogeneous records.
3. The consent covers A1 while the proposal is A2. Do not substitute a different fact just because it makes a prettier shot.
4. Missing consent and refusal have different meanings even at the same 15/16 count. If that number cannot be explained legibly, omit the editorial enlargement while preserving the actual UI accurately.
5. Display refusal and matching consent as possible alternative replies. No fabricated chronological reversal or same-day override.
6. “Yes to human review” is not authorization to manufacture, ship, certify compliance, or publish a customer claim. No automated factory stop/start or automated buyer message is shown.
7. A role is not an assigned real employee. A generated work list is not proof a notification was sent or a task completed.
8. Earlier reviews remain reproducible within the declared model. Do not describe all histories as signed, tamper-proof, complete, or immutable. Withdrawing support must not erase the prior assessment.
9. Selected-check support is not proof that every law, standard, contract, or consequence was considered.
10. Lean verifies specified modeled properties. XBRL validates selected structured reporting inputs. Do not show either making an unverified document authentic or automatically establishing the adhesive decision.
11. No claim of actual customer adoption, prevented fines, measured savings, universal legal assurance, or demonstrated productivity gains is supported by this release.
12. Current capability and future ambition need distinct wording. Keep the film confident about the demonstrated mechanism without pretending the full World Standards Engine vision is already deployed.

If a current output differs from the audit baseline, inspect the change and revise the film to the verified current behavior. Do not alter the evaluator, weaken a test, or fabricate evidence to fit the screenplay. The processor-fallback and decision-history findings are addressed in Part 1 of this same task; depict only the guarantees actually established by the verified result.

### 9. Completion gates

#### Story and product comprehension

After one viewing, a fresh reviewer should be able to answer: what changed, why the old approval is insufficient, what WSE contributes, who needs to act, and what still requires human approval. Run a blind machine review if no human viewer is available and label it honestly. Do not invent audience-study results.

The core problem must be understandable within the first 18 seconds. Give important UI text a stable frontal hold. Test silent viewing with captions and listening without the picture. The main story should survive both. Test the portrait cut at phone display size, not only on a large render monitor.

#### Semantic fidelity

Reproduce the particular scenarios being captured through the supported current path. Check that the actual labels, counts, selected checks, roles, branch relationships, dates, and handoff states match. Retain the inputs and assessment identities. Check the preserved-review comparison against the real original/tested records. If an optional withdrawal shot is selected, verify its exact parent, later date, evidence stream and native transition; otherwise no new withdrawal scenario is required. Do not equate a successful video encode with factual correctness.

#### Technical and aesthetic delivery

Verify frame count, duration, dimensions, frame rate, playable streams, audio rate, loudness, peak, caption timing, and output digests. Inspect the complete films at normal speed and selected key frames. Resolve unexpected black or frozen frames, clipped labels, broken font fallbacks, illegible evidence, asset style changes, music masking speech, and abrupt cuts. Check captions for names, units, A1/A2, negation, and “human review.”

The chief selects the best shots. Reject technically valid but dull or misleading footage. The deliverable should contain a coherent 3D world, a strong physical reveal, readable real product behavior, and a deliberate sound mix. A sequence of screenshots with transitions fails the creative brief.

#### Repository and publication

Use staged publication gates: first complete the source/semantic checks, rendered-file checks, local player checks, and relevant local regressions; then commit/push, inspect required final-change CI, and merge/deploy through the authorized workflow; finally inspect the actual deployed revision and player. Do not require a live deployment to pass as a precondition for permission to deploy it. Check the published poster, captions, source links, and fallback on desktop and phone-sized viewports. Caption tracks must load and be discoverable, with Traditional Chinese selected appropriately on the Chinese page. Preserve existing readers, routes, keyboard behavior, and static takeaway. Do not leave the release on a temporary signed-in preview when the existing authorized public Pages path can host it.

### 10. Deliverables and placement

Organize a self-contained media-production directory using the repository's conventions. Avoid cluttering the root. Separate editable sources, low-resolution working previews, final distributions, and receipts. Large render intermediates should not bloat the Git history. Use existing repository/release hosting permitted by the owner; no new paid hosting.

Required outputs:

- Finished 60-second landscape and portrait MP4 masters with English narration.
- English and Traditional Chinese timed SRT and WebVTT captions. Supply directly playable English-captioned and Traditional-Chinese-captioned sharing copies in **both** aspect ratios, retaining the clean masters. These are caption/encode derivatives of the same two edits, not additional scene productions.
- A poster for each aspect ratio, with an immediate takeaway rather than a decorative title alone.
- Editable scenes/scripts, accepted source captures, fonts/assets with rights records, narration text, sound stems, and a machine-readable timeline or edit decision list.
- A complete shot/contact sheet, source-and-claim ledger, render manifest, reproducible commands, and verification record. Distinguish inspected, executed, inferred, and still unavailable checks.
- A focused README addition in both languages and a public film player on the existing site. Keep the README's working example and takeaway visible without a click. Add one optional watch link/poster; do not turn the repository into a conversion funnel or force video to understand the tool.

The companion description may explain the supporting technology in plain language: “Lean checks specified modeled logic. Selected reporting workflows validate structured XBRL assertions. People establish the applicability and truth of the evidence.” Do not crowd the voiceover with this architecture.

Choose the poster after reviewing the final cut. A strong option is the A2 proposal beside A1 consent and one visible next action. Avoid a 2018 date as the thumbnail's largest text. Use the current release identity in the description and keep simulated scenario dates clearly labeled.

### 11. Work through to completion

Maintain a concise task queue with owner, dependency, current artifact, and concrete acceptance condition. A finished clip unlocks editing; a failed frame creates a specific repair task. When the chief discovers missing coverage, commission a precise pickup rather than reopening the whole concept.

Do not stop after the first animatic, the first passing test, or the first polished shot. Finish the complete sequence, sound, alternate composition, captions, and authorized publication. If one external capability is unavailable, finish everything independent and state the exact remaining step. Never label an unfinished required gate as passed.

The final response should lead with playable public links and a short account of what the viewer will understand. Include the landscape and portrait files, source/edit package, exact source and publication commits, CI/verification, and any genuine outstanding dependency. Report the actual models/tools used. Do not inflate agent count, claim that a model is a practitioner, or call a plan a completed film.

Start by inspecting the current release and available production capabilities. Then delegate the ready work, choose the strongest visual treatment, and make the film.


## Final cleanup and handoff

After both required packages have been delivered and live verification has passed:

1. Retain a concise durable delivery record with product and media revisions, artifact/player links, checks actually run, corrections and genuine remaining boundaries. Keep the regression tests, migration documentation, source records, film assets, editable production files, captions and verification receipts.
2. Remove **only `CODEX_NEXT.md`**, commit and push the deletion, and merge it if working on a branch through the normal permitted workflow. Verify that `CODEX_NEXT.md` is absent from the final default-branch revision. Do not delete other instructions, audit/correction evidence or final deliverables. Do not rewrite Git history.
3. Inspect checks required for the cleanup commit and verify that the existing delivery links still work. If cleanup is documentation-only, do not rerender the film or recreate all production work merely to change a revision label. Distinguish the film's source revision, published artifact and subsequent cleanup commit.
4. Finish with one concise report and playable links: what was fixed, where the completed films are, the final repository/publication identity, and whether the temporary brief was removed. Do not ask the user to coordinate separate threads.

If a real external dependency prevents a required action, retain this handoff or a durable resumable record until the outstanding work is handled. Finish all independent authorized work and state the exact missing capability. Do not call the complete task finished merely because the plan or one package is done.

## Appendix — original diagnostic logic for the engineering review

The following Python is an audit aid for the pinned baseline. Run from the repository root after the supported environment is prepared. The default path uses retained native snapshots and marked projection contexts; it does **not** constitute a new native evaluation. `--native-fallback` calls the actual compiled path. Its old-output assertions intentionally describe the observed pre-fix behavior; write meaningful corrected regression tests rather than keeping a defect so this diagnostic continues to pass. The code's documentation path is normalized for portability; its executable logic is unchanged.

```python
"""Read-only audit probes for WSE commit 7a2bbc23.

Run from the audited repository:
  PYTHONDONTWRITEBYTECODE=1 python /tmp/wse_audit_probe.py

No native Lean execution is claimed. Projection probes use retained snapshots
or clearly marked synthetic internal contexts. The history probe substitutes
only assess() with exact retained-digest lookup and calls actual validate().
The optional --native-fallback probe requires the real compiled executables.
"""
from copy import deepcopy
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))

from research.chain.publish import local_data
from wse import brief, chain, decision
from wse.records import canonical, decode_json, digest, load


DATA = decode_json(local_data())


def report(name):
    saved = deepcopy(DATA["examples"][name])
    return dict(saved, model=deepcopy(DATA["policy"]),
                sources=deepcopy(DATA["research"]["sources"]),
                history=[deepcopy(DATA["snapshots"][r["digest"]])
                         for r in saved["packet"]["steps"]])


def context(name):
    return brief._order_context(report(name), -1)


def history_probe():
    saved = load("runs/decision/offer.json")
    known = {canonical(r["draft"]): r["digest"] for r in saved["history"]}

    def retained_assessment(draft):
        decision.validate(draft)
        return {"digest": known[canonical(draft)]}

    shortened = deepcopy(saved)
    removed = shortened["history"].pop(3)
    shortened["checksum"] = digest(canonical({k: v for k, v in shortened.items() if k != "checksum"}))
    with patch.object(decision, "assess", side_effect=retained_assessment):
        original = decision.reopen(saved)
        accepted = decision.reopen(shortened)
    assert original["results"][-1]["digest"] == accepted["results"][-1]["digest"]
    assert canonical(saved["history"][-1]["draft"]) == canonical(shortened["history"][-1]["draft"])
    return {
        "boundary": "Actual reopen and validate; assess replaced by retained-digest lookup; no native evaluation",
        "originalRevisions": len(original["results"]),
        "shortenedRevisionsAccepted": len(accepted["results"]),
        "deletedRevisionOfferBps": removed["draft"]["bid"]["offerBps"],
        "unchangedFinalAssessmentDigest": original["results"][-1]["digest"],
        "outerChecksumChanged": saved["checksum"] != shortened["checksum"],
    }


def mark_check(ctx, key, state, fit):
    ctx["assessment"] = "PROJECTION-PROBE-NOT-NATIVE"
    row = next(c for c in ctx["checks"] if c["id"] == key)
    row.update(state=state, fit=fit, refs=["PROJECTION-PROBE-" + key])
    for commitment in row["affects"]:
        item = ctx["commitments"][commitment]
        item["evaluation"] = "blocked" if state == "no" else "unresolved"
        if key not in item["gaps"]:
            item["gaps"].append(key)


def fallback_probe():
    ctx = context("source")
    mark_check(ctx, "origin", "no", "matched")
    ctx["status"] = ctx["requiredStatus"] = "blocked-under-assessed-rules"
    view = brief.project(ctx)
    assert view["answer"] == "no" and view["primary"] == "origin"
    assert set(ctx["proposalDelta"]) == {"processor"}
    assert view["fallback"][0] == "Retain the qualified processor while reviewing the proposed processor for this lot."
    return {
        "boundary": "Actual project on adversarial internal context derived from retained processor-switch snapshot; no native evaluation",
        "answer": view["answer"], "primary": view["primary"],
        "reason": view["reason"], "fallback": view["fallback"],
        "tasks": [r["id"] for r in view["tasks"]],
        "permissions": view["permissions"],
    }


def projection_controls():
    # Negative consent must stay primary when an independent origin support is withdrawn.
    multiple = context("refused")
    mark_check(multiple, "origin", "unknown", "withdrawn")
    held = brief.project(multiple)
    assert held["answer"] == "no" and held["primary"] == "consent"
    assert {t["id"] for t in held["tasks"]} == {"origin", "consent"}
    assert held["fallback"][0] == "Defer the change. Resolve every open condition before reconsidering it."

    # Adding an optional failed returns check must not overwrite the mandatory result.
    base = context("base")
    expanded = deepcopy(base)
    expanded["assessment"] = "PROJECTION-PROBE-OPTIONAL"
    expanded["status"] = "blocked-under-assessed-rules"
    expanded["checks"].append(dict(chain.CHECKS["collection"], state="no", fit="matched",
        scope="PROJECTION-PROBE", refs=["PROJECTION-PROBE"], required=False, affects=["returns"]))
    expanded["commitments"]["returns"] = dict(name=chain.PROMISES["returns"]["name"],
        required=False, evaluation="blocked", gaps=["collection"], triggeredBy=["custom"],
        alternative=chain.PROMISES["returns"]["alternative"])
    expanded["outside"].remove("returns")
    optional = brief.project(expanded, base)
    assert (optional["answer"], optional["requiredAnswer"]) == ("no", "yes")
    narrowed = brief.project(base, expanded)
    assert narrowed["changes"]["removed"] == ["collection"]
    assert narrowed["changes"]["closed"] == []

    # Rewinding into a supported past with a later withdrawal excluded is historical only.
    historical = deepcopy(base)
    historical["excludedCount"] = 1
    historical["assessment"] = "PROJECTION-PROBE-HISTORICAL"
    past = brief.project(historical, context("withdraw"))
    assert past["answer"] == "yes" and past["handoff"] == "reassess"
    assert past["historicalOnly"] is True
    assert past["changes"]["earlierCutoff"] is True
    assert past["changes"]["closed"] == []
    assert past["changes"]["removed"] == ["processor"]
    return {
        "boundary": "Projection-only internal-context controls; no new native evaluation",
        "negativeConsentPlusOriginWithdrawal": {k: held[k] for k in ("answer", "primary", "fallback", "taskCount")},
        "optionalFailure": {k: optional[k] for k in ("answer", "requiredAnswer", "handoff")},
        "narrowedTasks": narrowed["changes"],
        "historicalRewind": {k: past[k] for k in ("answer", "handoff", "historicalOnly", "changes")},
    }


def native_fallback():
    from research.chain.scenarios import CASE, baseline, change, event
    initial = chain.start(CASE, baseline())
    step = change("source")
    step.update(cutoff="2027-01-16", add=[event("origin", "no", "2027-01-16")])
    changed = chain.review(initial["packet"], step)
    view = changed["brief"]
    return {k: view[k] for k in ("answer", "primary", "reason", "fallback", "permissions")}


if __name__ == "__main__":
    if "--native-fallback" in sys.argv:
        result = {"nativeFallback": native_fallback()}
    else:
        result = {"historyIntegrity": history_probe(), "processorOriginFallback": fallback_probe(),
                  "projectionControls": projection_controls()}
    print(json.dumps(result, ensure_ascii=False, indent=2))

```
