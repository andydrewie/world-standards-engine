# UMC parent electricity and Scope 2 · xBRL-JSON

WSE transformed six published numbers and derived two sums. The issuer supplied sustainability reports in PDF. **This research ZIP is a WSE export.** It carries no issuer filing status, assurance or decision authority. The [case analysis](../value/README.md) distinguishes the five-company foundry group from UMC alone. The XBRL report covers **UMC alone**, business number 47217677.

本研究壓縮檔由 WSE 依據聯電公開的永續報告書轉換而成。僅列聯電母公司兩個年度的用電量及市場基礎法範疇二排放量。未經確信，無發行人申報或授權效力。

## Reproduce

From the repository root with its pinned dependencies installed, including Arelle 2.48.1, run the following.

```sh
python tests/replay/xbrl.py
python -m wse.replay_xbrl /tmp/umc-parent-xbrl.zip
unzip /tmp/umc-parent-xbrl.zip -d /tmp/umc-parent-check
cd /tmp/umc-parent-check
arelleCmdLine --internetConnectivity offline --file report.json --validate --utr --disablePersistentConfig
```

Arelle loads the [schema](electricity-1.0.0.xsd) with the XBRL Data Types Registry 2024-01-31 and Unit Type Registry. The standalone command checks the instance. The WSE exporter also matches **every fact** to a fresh projection of the pinned [source index](../value/sources.json). A valid numeric type cannot establish that the right company, period or organizational boundary was chosen.

| WSE concept | Unit | FY2024 | FY2025 |
|---|---|---:|---:|
| PurchasedElectricityExcludingRenewables | MWh | 2,781,600 | 2,871,662 |
| RenewableElectricity | MWh | 122,407 | 245,042 |
| ReconstructedElectricityUse | MWh | 2,904,007 | 3,116,704 |
| Scope2MarketBasedEmissions | tCO₂e | 1,334,802 | 1,280,964 |

The annual duration ends at the following January 1, midnight, exclusive. Values retain whole-unit precision. For electricity, each total adds the two electricity rows in the corresponding year's UMC column. Fuel is excluded. Renewables already include the issuer's recognized self-use. Scope 2 is a separate disclosed value. Both market-based amounts come from the UMC segments of the FY25 chart. This is the **full retrospective**, including later evidence, and cannot be used as a time-frozen FY24 input.

The bundle's `mapping.json` records addends, source pointers and PDF page links per fact. `sources.json` retains edition and receipt dates, file checksums, boundaries and usage limits. The issuer PDFs stay at source. `validation.json` binds the report, mapping and taxonomy checksums to the processor result. The ZIP supports unpacking and inspection. WSE makes no formal XBRL Report Package conformance claim.
