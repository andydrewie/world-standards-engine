# Trial evidence and mapping

**All records in this directory are synthetic.** The WSE taxonomy reports use the fictitious identifiers `tsmc-trial` and `umc-trial`. Both profiles price the same choices. No issuer reported these approvals or estimates. No equipment vendor supplied these inventories.

The [bridge](../../../wse/change_inputs.py) maps one trial entity and one material revision at a time. The evidence snapshot starts on 12 December 2026 and the action date is 15 January 2027. Earlier snapshots are outside this package. Each assessment keeps relative file paths, original-byte SHA-256 digests and mapping identifiers. Missing evidence has no fabricated digest. The [tests](../../../tests/integration/test_change_inputs.py) exercise the actual processors.

## XBRL assertions

The [WSE 1.0.0 taxonomy](../../../adapters/xbrl/README.md) and Arelle 2.48.1 handle both input and output offline. A cached input is reusable only for the same report and local taxonomy digests. A failed validation prevents evaluation.

### Supplier approval

The relevant `SupplierApprovalPresent` assertion must match the trial entity, the exact instant on 12 December and the typed revision. The [current snapshot](approval-current.json) asserts approval. The [previous snapshot](approval-old.json) concerns R0 only. The [negative snapshot](approval-denied.json) explicitly reports no approval. A missing or inapplicable assertion leaves the approval unknown. The snapshot addresses the report at that instant. Review the original signed record, continuing effect, supplier identity and authority separately before operational use.

### Remediation estimate

Each [scope record](estimate-scope.json) binds an entire report by digest to one option and revision because `RemediationCostEstimate` has no revision axis. The estimate must be a single nonnegative whole TWD amount for the trial entity from 15 January to 15 February 2027, ending at midnight exclusive. A missing, duplicate, stale or incommensurate estimate prevents use of this package. The `decimals` value of zero records unit accuracy. Forecast uncertainty remains unknown.

| Hypothetical option | Revision | Uncalibrated remediation estimate |
| --- | --- | ---: |
| [Switch](estimate-switch.json) | R2 | NT$160,000 |
| [Retain](estimate-retain.json) | R1 | NT$220,000 |
| [Backup](estimate-backup.json) | B1 | NT$310,000 |

The amounts are scenario assumptions made on 12 December. They cover the first month of remediation only and exclude financing, production losses and statutory consequences. The assessment export carries the status and distinct rule count with the action date, synthetic entity and decision identifier. Retain the rich assessment alongside it for source links, gaps, costs and assumptions.

## Controller inventory

The [qualification reference](qualified-controller.json) independently specifies a hypothetical DC-7 H2 dosing controller, firmware 3.2.1 and the expected SHA-256. The two trial profiles share this control. Each alternative selects a separate equipment evidence scenario. The [CycloneDX 1.6 adapter](../../../adapters/native/README.md) validates the document and matches the root device, hardware revision, dependency edge and firmware version. The firmware hash is a separate claim.

| Inventory | Configuration match | Artifact digest match |
| --- | --- | --- |
| [Current](controller-current.cdx.json) | Yes | Yes |
| [Changed](controller-changed.cdx.json) | Yes | No |
| [Conflicting hashes](controller-conflict.cdx.json) | Yes | Conflict |
| Withheld | Unknown | Unknown |

The dated R2 case records the changed inventory on 18 December. Before that date the prior inventory applies. R1 and B1 keep their original controller configurations. The selected plan supplies the entity, option and material revision attached to the controller evidence. A bill of materials alone cannot establish that relationship or prove deployment. An explicit challenge can supply the same bytes at the earlier cutoff. The native timestamp records creation separately from the time the review receives the document.

The mapper preserves the original inventory, the dependency graph, the reference and the reason codes. These two facts omit manufacturer claims and unrelated dependencies. Real deployments need independent proof of provenance, installed bytes, completeness and safety. The fixture hashes describe simulated builds.

Run from the repository root after installing the [Python requirements](../../../requirements.txt).

```sh
python -m unittest discover -s tests/integration -p test_change_inputs.py -v
```
