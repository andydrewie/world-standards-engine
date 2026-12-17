# Independent private review of NVIDIA Phase II

17 December 2026. Local tree `799d64994b53ebef20b19a8a875a3dc1a9650b92`, references relative to `research/commerce/` at that revision. This report refers to the earlier draft. This is a machine review with original calculations and selected public-source checks. It provides no independent practitioner opinion, legal conclusion or validation of a deployment.

**Judgment.** Keep the conditional answer. The filings support early stress testing, substantial existing awareness and real mitigation by NVIDIA. They do not identify a better order-level action attributable to WSE. Public data cannot tie a discrepancy to a particular buyer, diversion or avoidable amount. Neither a past licensing determination nor an internal review response establishes authority for a later activity.

## Findings by consequence

1. **Keep the tax and reporting bases separate.** The August 2025 CFO exhibit shows H1 FY26 pretax H20 +4,358, income-tax adjustment −805 and difference between non-GAAP income figures +3,553, all in USD millions. Q2 contributes −188, including a further −8 tax entry. The FY27 comparative changed the treatment of stock compensation. Mixing its 43,855 with the old adjusted 49,230 gives a fictitious 5,375 difference, 1,822 too high. On the updated basis two alternative calculations each imply 43,857. Their 2 excess over the printed H1 resides entirely in two pretax adjustments. The constructed component rounding example reproduces it without implying a misstatement. None of this measures savings or cash taxes. See the standalone [calculation](../after-tax/README.md).
2. **Separate retained successes and fee relief.** At ASSESSMENT.md:56,69 and ASSESSMENT.zh-Hant.md:60,73, the fictional $150 match requires both earlier permission and earlier receipt at unchanged cost. The original C check first held on 8 December, D on the 4th. Also, adding D while keeping the desk’s 250 successes and receiving no fee credit gives −$111.68 to +$138.32 per request. In the original draft the replacement example in net-benefit/README.md and zh-Hant.md also needs a condition. Let r count earlier unique successes outside D’s 400 that survive the switch and k be actual USD fee relief per request. With the same false-stop charge, the change per request is 400 + r − 250 − 230 − 31.68 + k. A pool capped at 500 permits 0–100 retained unique successes. If the earlier check is the sole source and disappears, r = 0. With k = 150 the change is exactly +$38.32. With k = 80 at least 32 surviving unique successes are needed. None of the inputs are observed NVIDIA frequencies.
3. **Count at the deadline.** At NVIDIA.md:270–285 the raw D referral count of 26 exceeds C’s 25 and A’s 24. Among the 73 groups marked available at submission, A/B/C/D actually refer 24/0/25/24. Seven A referrals become D holds and seven open A cases become D referrals. Of the other eight groups, six have elapsed and two lack a known deadline. Only K055 and K081 change route there, both elapsed. The methods agree throughout. Repeated dates weigh the same packet several times. A referral is neither a benefit nor an authorization. No inference here changes the 471 packet-day follow-up. B has zero eligible controls, so only the rate conditioned on eligibility lacks a denominator.
4. **State the precise service promise.** NVIDIA.md:210 and NVIDIA.zh-Hant.md:288 refer to 60 unresolved worlds. Twelve have A throughout, 20 fail solely because some capacity is unallocated, and 28 contain an idle B grant. No B activity occurs in any of these 60. If the question bans other grants but allows gaps, the same observations leave 135 allocations open, 72 compliant with that narrower promise and 63 inconsistent. The original example permits a single holder per cell and cannot demonstrate two simultaneous grants on that same cell. A promise of exclusivity and a contradictory unused grant remain possible. At JUDGMENT.zh-Hant.md:36 clarify that the other party received the unused grant. Suggested text is 「若約定由甲方專用，另授權乙方使用同一份額，即使乙方從未使用，仍可能違反專屬約定。」
5. **Correct the H20 M9 citation.** NVIDIA.md:85 and NVIDIA.zh-Hant.md:103 should point to nv-critique/README.md:105 and nv-critique/zh-Hant.md:46. The earlier nvidia/README.md link covers a nine-month H200 amount and geography. The November 2026 FY26 comparative prints H20 $4.3 billion and calls the quarterly impact insignificant. That disclosure cannot establish an exact quarterly amount.

## Further checks

* The 314 sampled dates collapse to 175 distinct sets of public IDs and 178 paired sets of public and direct identifiers. Eight sampled dates have not-yet-public recipient knowledge, four notices in three episodes. The 118, 69, 75, 166 and 139 day intervals agree. The April 15 EDGAR acceptance corresponds to April 16 in Taipei. I checked the selected event public dates against the linked source register, not against all possible earlier disclosures. The private correspondence release date uses the study’s archival evidence. I did not re-download the complete EDGAR dissemination index.
* The July 31 answer describes minimal alternative uses. The approximately $650 million outside-China H20 sale was reported for a quarter ending four days earlier. This challenges a claim of zero sales. It establishes neither a repeatable market nor a knowingly false statement. Approximately $50 million and $60 million licensed sales observations overlap. The two $0.4 billion H200 disclosures also overlap. The proxy supports the March contingency. It cannot establish procurement flexibility or March publication of the detailed targets.
* The $27,192 million minimum change of geographic label and zero feasible Singapore-billing / China-HK headquarters overlap survive the independent subperiod calculation. A $771 million floor arises only under the artificial minimum-change restriction. Q1 and Q2 FY27 geography totals sum $1 million below H1 in Other and World, an ordinary printed-precision caveat unrelated to the FY26 $2 million non-GAAP comparative difference.
* The comparison of the old and revised role files reproduces 39 newly held role packets and 38 newly held principal packets. The former include 21 former referrals. The sole additional D stop across the five adverse exporter histories at their cutoffs is withdrawal. The surviving internal restriction and the ability to reopen a file matter. The test uses assigned evidence, not a live institution. No broader validation of implementation security or permissions is implied.

## Reproduction

Run in `research/commerce/referee/` with Python 3.11 or later. All four commands are offline. The first two use read-only Git access to the pinned local commit. Raw public-source comparison is optional as described in the tax study.

```sh
python3 -B referee.py
python3 -B audit_amounts.py
python3 -B rights.py
python3 -B ../after-tax/check.py
```

[source_checks.tsv](source_checks.tsv) records the original public EDGAR addresses, expected file digests, and UTC minute of my review. Nine filings or correspondence documents and eleven results exhibits matched the pinned bodies. The exhibits come from one issuer, with repeated figures. Matching digests establish the selected versions only. I did not independently retrieve every enforcement record, technical manual, intermediary contract or policy instrument. These checks did not change any blind key or rerun the original study as a new experiment.

## 判斷期間會改變比較結果

本次以機器獨立覆核指定版本，另核對二十份公開文件的檔案指紋。不是會計師查核或法律意見。

* 若把已過期限及不明期限分開，送審當天仍有選項的 73 組中，A 與 D 各有 24 件轉交人工決策。七件 A 的送審案變成暫緩，另七件原本待查者可送審。D 相較 A 在全部 81 組中多出的兩件送審，都已來不及行動。
* 財務口徑不能跨版本相減。輝達 2025 年 8 月對上半財年的兩個非公認會計原則口徑，稅後差額為 35.53 億美元。若拿隔年已改口徑的比較數相減，差額會多出 18.22 億美元。這是調節表差異，不能當成 WSE 可能省下的錢。
* 專屬配置可能表示每一份額都必須分給甲，也可能只禁止乙持有，允許部分空置。相同 625 種情境與相同證據，在兩種契約下分別還有 60 種及 135 種無法判定。
* 換掉舊查核時，必須分開計算省了多少費用，以及舊方法原先獨有的補救中，還能保留多少件。假設最多能補救 500 件，每筆省下 80 美元時，仍須保住至少 32 件新查核本來無法補救的案件，才有正效益。
