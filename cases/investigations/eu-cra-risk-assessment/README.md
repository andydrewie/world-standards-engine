# EU technical documentation for first placement

A fictional Taiwan manufacturer plans to first supply Revision B of a connected industrial inspection product to the Union market. Formosa supplies the manufacturer and product scope classifications. The decision checks whether the exact configuration's cybersecurity risk assessment is included in its technical documentation.

The ordinary date for Article 13 of Regulation (EU) 2024/2847 is 11 December 2027. Article 3(21) identifies first making available as placement. Articles 13(3) and 13(4) establish the documented assessment and the inclusion check. Article 69(2) addresses products placed before the ordinary date and changed substantially on or after it. The model requires an independent placement determination for the revised product even when the prior-placement branch is evaluated. Article 69(3) and Article 71(2) preserve earlier Article 14 reporting duties outside this package. [Official Journal text](https://publications.europa.eu/resource/celex/32024R2847)

For this question, planning a transition from 10 to 11 December 2027 changes the Article 13(4) finding while the product facts are fixed. A matching risk assessment included in the documentation resolves the modeled prerequisite. Another Union law's assessment can contain the CRA assessment in the circumstances described by Article 12. The model does not infer risk assessment adequacy from a BOM. It does not decide the justification for non-applicable essential requirements, Article 31 documentation completeness, or actual legal materiality of a modification.

```sh
python -m wse formosa-inspection-release --profile EU --action-date 2027-12-10
python -m wse formosa-inspection-release --profile EU --action-date 2027-12-11
```

Compare the proposed option's finding for `eu.cra.article13.4.risk-assessment` and the scoped qualification alternative. The broad release question still has omitted product, trade and materials areas. The portal's market date change cannot establish total permission to ship.
