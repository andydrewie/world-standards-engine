# Conditional GDPR Article 83(5) statutory ceiling

Article 83 distinguishes the lower tier, including Article 28 obligations in Article 83(4)(a), from Articles 83(5) and 83(6). For a relevant undertaking and an established applicable tier, the maximum is the greater of a fixed euro amount and a percentage of the total worldwide annual turnover of the preceding financial year. Article 83(3) limits the combined fine in its stated same-or-linked-processing conditions. Article 83(2) sets considerations relevant to an actual authority decision. Article 83(7) separately addresses public authorities and bodies. [Official Journal text](https://publications.europa.eu/resource/celex/32016R0679)

For a hypothetical €1 billion applicable turnover, the lower-tier conditional ceiling is max(€10 million, 2% × €1 billion) = €20 million. The upper-tier formula under its own assumptions gives max(€20 million, 4% × €1 billion) = €40 million. These are illustrative arithmetic, subject to the relevant statutory conditions. The processor-instrument scenario supplies no established infringement, undertaking, turnover, or authority case.

The Lean runtime's Art 83(5) mode accepts independent yes/no/unknown/conflict determinations for qualifying infringement, undertaking scope, preceding financial year and aggregation. It accepts nonnegative euro turnover as an integer minor-unit string and returns a rational minor-unit ceiling, preserving precision even when 4% is a fraction of one cent. The output contains the formula and reasons for unresolved inputs. Lower-tier arithmetic is discovery context. Actual enforcement, lower tiers, non-undertaking cases, multi-infringement aggregation, currency conversion, and operative-date validation remain outside this narrow calculator.

```sh
python3 engine/check_cap.py
python3 -c 'import json; print(json.dumps({**json.load(open("engine/cap-benchmark.json"))["base"], "id": "one-billion-eur-turnover"}))' |
  .lake/build/bin/wse-eval --gdpr-cap
```

The first command uses the frozen independent expected outcomes. For the second, the fixture supplies hypothetical qualifying facts, yielding €40 million. The result is a conditional ceiling. The application does not infer those qualifying facts from the product release or Article 28 outcomes.
