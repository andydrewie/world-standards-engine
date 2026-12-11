# Fictional customer release packet

A [synthetic customer agreement](fictional-agreement.md) supplies two cumulative shipment prerequisites. The native record identifies the exact proposed configuration and claims its firmware digest. The XBRL report separately asserts supplier approval in the supported context. The agreement is fictional and independent of actual legislation or customer practice.

The [CycloneDX adapter](../../../adapters/native/) validates the native format and checks the product, revision, dependency, digest and date scope. A different scoped firmware hash defeats the digest proposition. Using an inventory for an unrelated revision leaves the requested proposition unknown. The [XBRL adapter](../../../adapters/xbrl/) validates the report. The mapping uses the entity, revision and period scope and requires a reviewed fictional approval record for the expected supplier, linked to the exact report digest and fact ID. Independent authentication of the supplier and attestation of installed firmware remain open.

```sh
python -m wse formosa-inspection-release --profile EU --action-date 2027-12-11
python -m wse formosa-inspection-release --profile EU --action-date 2027-12-11 --without-bom
python -m wse formosa-inspection-release --profile EU --action-date 2027-12-11 --without-report
```

Compare `contract.customer.release-evidence`. A product report from the wrong scope or an absent native record can make the contract finding unresolved independently of any regulatory blocker. The report can also contribute a remediation cost estimate to the commerce comparison under a distinct mapping. A lower cost cannot override an authorization blocker or missing prerequisite.
