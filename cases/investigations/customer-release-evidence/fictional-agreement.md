# Fictional Aurora customer release schedule v1

This example agreement concerns Formosa Inspection's proposed delivery to a fictional Aurora customer. It supplies facts for a synthetic decision. It has no real parties or legal effect.

## Release Schedule § 2.1

For an ordinary shipment covered by this schedule, the release packet shall contain a CycloneDX 1.6 inventory whose root identifies the proposed product and hardware revision and whose direct firmware component identifies the proposed version and SHA-256 digest. Formosa shall supply the expected firmware digest from its independently managed release specification.

## Release Schedule § 2.2

The packet shall also contain a validated World Standards Engine xBRL-JSON `SupplierApprovalPresent` assertion with value true and a reviewed approval record for the named supplier and exact product revision. Link the reviewed record to the report digest and fact ID. The assertion shall identify Formosa as the reporting entity, carry the release's product revision, and apply at the assessment's supported cutoff.

The two records are cumulative. Neither can substitute for the other. The schedule grants no regulatory approval.
