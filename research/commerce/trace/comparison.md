# Will two endpoints catch a gap?

This engineering experiment tests one narrow claim. Given a fixed expected range 30101…30900 and a received list of synthetic object URIs for one product and lot, does a reconciliation detect each missing unit? Can it tolerate reading the same objects in a different order? A warehouse needs a decision before committing or taking collateral. Treat unresolved input, contradictory evidence and malformed input separately.

## Before scoring

Take one instance of each of 800 single deletions. Take another 800 lists that replace one position by its successor cyclically, leaving one missing and one repeated identifier. Finally rotate all intact lists by each possible offset, including zero. No event timestamps, people, lot IDs or ownership claims change. These groups are deliberately related. They are neither a random sample nor 2,400 independent trades.

Use three readings of the same supplied strings.

1. Check the endpoints only. This should catch exactly two deletions and two substitutions. Removing an interior item leaves extrema intact.
2. A more capable mechanical inventory checklist compares the full set against independently generated expected URI strings and checks its size and multiplicity. It should catch 800 deletions and reject all 800 repeats.
3. Run the actual adapter's object extraction, then the merchant's physical chain check on that line. Expect 800 conflicts and 800 invalid repeated-identifier inputs. Expect both this and the disciplined checklist to support all 800 permutations on this limited dimension. Compare each outcome separately.

The trial isolates the serial check. It excludes file parsing, schema and signature checks, custody attestation, the Lean handoff and any comparison of professional effort. The [integration tests](../../../tests/commerce/test_epcis.py) exercise full pathways separately. A matching inventory can still consist entirely of copied labels. No observation in this trial distinguishes that world.

The expected incremental detection benefit relative to the disciplined comparator is zero. Report any contrary outcome, keep the first result and investigate. Do not turn invalid input into a successful assessment.
