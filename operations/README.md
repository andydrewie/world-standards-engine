# Assessment incident journal

The journal records which previously issued assessments need review after a defect or version change. It uses explicit versioned dependencies and two dates. The effective interval selects affected actions. The recorded date determines when a previously issued assessment comes under review. Historical reads preserve the original payload and the reliance state then visible.

## Run the recovery drill

From the repository root, after building the Lean evaluator and installing the Python requirements, run:

```sh
python -m operations.drill --journal /tmp/wse-withdrawal.jsonl
python -m operations.source_drill
python -m unittest discover -s tests/operations -v
```

Choose a new path when exporting a journal. The drill withdraws a fictional evidence association for the proposed inspection-device configuration. The decision service runs the same evaluator used by the CLI and explorer. The drill checks the impact on three issued assessments, reproduces the revised result, and checks that earlier and unrelated assessments keep their original results. The report and event times describe the simulated incident. The machine review covers this synthetic scenario.

The source drill injects an interpretation that omits the scoped FCC exemption. The actual evaluator makes the stipulated false block. The frozen, independently adjudicated case detects the discrepancy. The journal records the interpretation correction and verifies the replay against the same benchmark. The original block remains inspectable.

## Integrate the journal

1. Call `record_assessment` with the structured assessment, original inputs, and a timezone-aware recording instant. Retain its returned content hash.
2. Call `detect` with an incident identity, reproducer, and version replacement. Record the effective interval and the date the change became known. Include declared transitive edges from each dependent artifact to its source when needed.
3. Call `contain` to suspend affected reliance and `correct` to record the repair. Call `replay` with the revised inputs and a callback to the same authoritative decision service.
4. Call `restore` only after all impacted assessments have replayed and the reproducer regression, independent review, and replay checks have passed with evidence.
5. Use `assessment` to inspect a preserved result and `current_state` to inspect its incident status. Pass `as_of` to inspect the history known at a particular UTC instant.

The journal blocks issuance of assessments using an obsolete version within the corrected interval. It holds replacement versions while their checks are pending. An active journal state means the assessment has cleared its incident holds. The assessment still carries its own scope, evaluation, and review state.

This implementation stores events in process. Export and reload via newline-delimited JSON. Use a separately retained expected head to verify the imported chain against a trusted checkpoint. The caller controls durable storage, concurrent writers, admission of review artifacts, and operational authorization. Impact analysis can follow the dependency paths supplied by the assessment and change records.
