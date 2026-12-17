# Can cheaper reading compensate for cheaper claims?

Prospective developer study · 17 December 2026. Freeze this plan and [all labels](assertions.json) before coding or computing results. The material is authored for this exercise, with the repository implementation visible. It is neither a blind test nor a sample of real commerce. No external model, realistic document, private correspondence or outside reader is involved.

## Questions

1. Does a local statistical reader extract a stipulated assertion correctly? How many individual readings could be deferred or avoided when a reviewer resolves uncertain predictions? Does copying text increase confidence without adding evidence?
2. At the same access level, does the current merchant engine improve on a capable docket for this question? Do conclusions change when we improve source independence, or merely multiply documents? What if apparent independence or an apparently qualified observation is wrong?
3. Under what explicitly hypothetical review costs, error consequences, source reliability or document volumes could the intervention be worth buying? Use counts and thresholds. No field productivity, dollar loss or adoption estimates.

## Corpus, predictors and scoring

Use only the locked synthetic English end-user comparisons. The three columns of each triple mean match, different and unresolved on the **current** order. Train only on the eight training triples. Report the 12 evaluation triples overall and by the four equally sized groups. Never feed row order, group, label or provenance to a model.

Fit two multinomial naive Bayes classifiers locally with equal priors, one using lowercase English word counts and the second adding adjacent word pairs. Keep alphabetic runs only. Count adjacent words within one statement. Use add-one smoothing with each model's training vocabulary. Ignore unknown features. On a tied maximum output unresolved. Use exact score ratios. This deliberately small model tests a mechanism. It gives no estimate of a modern generative model's capabilities.

For each statement present 1, 4 or 16 identical copies. A pooled reader treats repeated features as repeated evidence. A source-aware reader counts one. Compare the highest-score label with the authored label. Also adjudicate all predictions below a normalized highest score of 0.90 using the exact authored answer. Treat scores as uncalibrated. Report errors, requests for adjudication, errors after adjudication and mistaken high-score readings. Count directly from the finite rows. Use a constant unresolved guess as a weak comparator. A perfect reader of the stipulated labels and a structured field supplied correctly at source are stronger comparators. Neither represents a measured human error rate.

## Merchant comparison

Use the actual local AC-8 `library.case("export")` with unchanged terms, dates, powers and other evidence. Only the end-user question varies. The claimant continues to assert a match. Run `engine.evaluate` for each distinct constructed evidence pattern. Give the same evidence to a separately written docket. No engine output may authorize action. No text is admitted as proof in a live or saved business file.

The test maps a comparison into a hypothetical reviewed field. Challenge the unsafe assumption that a model reading can fill this field without checking. For each multiplicity and each possible comparison use either a separate origin or a reviewer relying on the claimant's input. All copies of that comparison share the same origin. Include a no-check control with the claim alone repeated. This yields 21 merchant patterns, preserving a separate reviewer and the prescribed method. The docket holds on a contradiction, asks on an unresolved result, a missing check or dependent support, and refers a separately supported match for human decision.

Map the model and adjudicated labels onto those same decisions. Measure all changes to the authored reference handoff, including excess referrals and unnecessary holds. Keep extraction errors distinct from changes to the decision. Compare disclosed dependence with an omitted common origin and an apparently independent but wrong favorable check, keeping the visible records identical to a genuine match in the latter two controls. Stipulate hidden facts only for scoring. Never attribute the acquisition of a new observation to faster processing.

## Sensitivity

Normalize the cost of reading one unique statement correctly to one unit. Count statements, words and copied inputs separately. Vary the assumed cost of model processing per statement over 0, 0.01, 0.10 and 0.50 units. Charge one unit per adjudication. Show room left to cover errors and implementation costs against a capable reader who already groups exact copies. Include an explicit break-even consequence per wrong extraction. Treat costs of routing mistakes as alternatives to extraction costs, avoiding double counting. Explore imperfect adjudication or lower review effort and a structured alternative. Show separately how volume growth can absorb a gain per document.

For a genuinely new independent check compare the cost of leaving a legitimate file open with that of mistakenly referring an adverse file or holding a legitimate one. State all hypothetical weights, including unavailable and inaccurate responses. Give a competent reviewer equal access. Include a no-incremental-information control. Keep synthetic test fractions out of empirical priors.
