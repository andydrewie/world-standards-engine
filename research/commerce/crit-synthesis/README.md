# What changed before the deadline?

**Independent machine review · private · 17 December 2026** · [繁體中文](#提前覆核會改變什麼)

I would decline a claim of measured loss prevention. I would also challenge the suggestion that just one synthetic file could have benefited from earlier review. The original comparison samples some packets only at expiry. Checking every day changes the timing result. What happened after a first referral remains unknown.

## How much historical variation is there?

The [historical replay](../replay/) tests information boundaries. In edition 8 the 7,536 cells contain 1,884 date-by-role comparisons. **None** gives authorized bilateral review C or network review D different information from the conventional desk A. The reconstruction deliberately grants no undocumented sharing. Agreement is built into the design. Historical superiority and equivalence both remain untested.

[Counting the public records](history_check.py) gives 175 distinct public digests, or 180 combinations when adding direct notices still unpublished at each cutoff. This count ignores role and prior receipt timing after publication. It measures neither independent observations nor commercial opportunities. By April 8, 2025, the public view contained 19 chronology events and 165 of the final 382 map rows. The April notice and estimate, July SEC response and 2026 proxy contingency enter the public view on April 15, 2025, January 13, 2026 and May 12, 2026 respectively. Those three boundary checks passed.

The [December analyst discussion](../precursor/) and January letter were selected with the later H20 outcome known. The 118- and 69-day intervals cannot measure warning accuracy. A test needs the other warnings a desk would have pursued, including costly preparations for changes that never happened. The [later correspondence](../edgar-clock/) and proxy challenge a baseline that assumes management did nothing. They identify no transaction that remained reversible.

## One sampled early difference, five under daily review

The [original count](../nv-critique/opportunities.json) is correct for its sampling times. I changed only the evaluation date in the [frozen fictional trial](../counterfactual-test/), leaving submitted records untouched. Of 81 valid groups, five concern other actors and two lack a deadline. The remaining 74 exporter groups yield 59 distinct packet hashes. Both methods agreed through **471 packet-days** from the revision date through expiry, assuming the file stays open and every dated record can be checked daily.

| Packet | First C → D difference | What D changes before June 8 |
|---|---|---|
| K007 | June 2 | Human review becomes a hold over the serial |
| K015, K070, K076 | June 2 | Three evidence requests become human referrals |
| K058–K066, one packet | June 4 | Human review becomes a hold over the recipient. Both hold by June 7 |

Thus **five** packets can differ before expiry, **four** differ at expiry and **two** have an additional hold at some point. The original dates caught one early difference at the packet level. In K058–K066 both desks could already refer the file on June 2 and 3. With one extra network day, both new holds follow an earlier common referral. With seven extra days all differences disappear by expiry. [Daily results](calendar.json) include separate delay stresses. None of these routes grants permission to act.

## The sole extra hold at expiry depends on a retained pause

In the **separate** [developer exercise](../experiments/), D held four of five histories labeled adverse at their deadlines and C held three. All five first reached human review in both arms. Earlier review does not prove an earlier error or an executed commitment.

Only `withdrawal` separates C from D at expiry. D sees a discrepancy June 4. Access ends June 5. A separately supplied internal pause, available only through D from June 5, survives. [Removing only that pause](pause.json) leaves C and D each holding three of five at expiry. Keeping the pause while omitting the discrepancy still yields three versus four. Giving C the same pause gives both four. These synthetic controls isolate the decision input. They cannot show that a pause would have existed without the alert. The June 4 signal may matter if somebody can still intervene.

## Who responds changes the sign

Keep the [illustrative assumptions](../experiments/observations.json), including 1% adverse prevalence, 80% overall timely access, 50% effectiveness, USD 100,000 conditional upside, a USD 230 fee and 1% false alarms among timely legitimate checks costing USD 4,000 each. Let *x* be the fraction of adverse requests answered in time. Expected net per request is **USD 500.40 × x − USD 262**. Break-even requires 52.36% timely access among adverse requests.

| Of 100,000 fictional requests | Timely adverse | Timely legitimate | Net USD per request |
|---|---:|---:|---:|
| Equal response rates | 800 | 79,200 | +138.32 |
| Same total timely, 300 replies reallocated | 500 | 79,500 | −11.80 |

These are constructed stresses. No prevalence or response rate was observed. Measure timeliness separately for adverse and legitimate files using independent follow-up of a sample of unanswered and apparently clean cases. Compare the best authorized bilateral process with the proposed service on the same deadlines. Track reopening after referral, last reversible action, false holds, remedies exercised and total burden. Equal access can give a competent worksheet the same answer.

### Reproduction

Run from the repository root using Python 3.12, the local project dependencies and built commerce executable. Historical counts follow the local replay edition. The daily comparison uses the pinned commitment evaluator. Omit `--both` to check the frozen worksheet alone. All checks are post hoc and leave earlier records intact.

~~~sh
study=research/commerce/crit-synthesis
python -B "$study/history_check.py"
python -B "$study/calendar_check.py" --both --check
python -B "$study/pause_check.py" --check
python -B "$study/selection.py"
~~~

## 提前覆核會改變什麼？

**2026 年 12 月 17 日，內部獨立機器審查。** 現有資料不足以證明避免了損失。另一方面，把原測試中提早出現差異的一案，當成只有一案有機會提早處理，也低估了資料的作用。

**歷史比較。** 第八版有 7,536 個檢查結果。按日期與角色分為 1,884 組，每組傳統流程 A、雙邊查核 C 和授權網路 D 的資訊都相同。這是設計上的限制，無法由此判斷實務效果相同或孰優。2025 年 4 月 8 日，公開資料只有 19 項時序事件及最後 382 筆關係紀錄中的 165 筆。4 月的通知與費用估計、7 月給證管人員的回覆，以及委託書披露的應變條件，分別在 2025 年 4 月 15 日、2026 年 1 月 13 日及 5 月 12 日進入公開檔案。三處日期檢查均通過。事後挑出提前 118 天及 69 天的訊號，仍須考慮其他警訊落空時耗費的成本。

**重算時點。** 在原有 81 組合格測試中，排除五組非出口商及兩組未訂期限的案例。74 組資料去除重複後有 59 份不同的完整檔案。假設案件仍開放，從修訂日至截止日逐日檢查，兩種方法在 471 個檔案日的結果一致。按原抽樣日期，只有一份檔案提早出現 C、D 分流差異。改為逐日檢查後共有五份，三份由補件轉送人工覆核，兩份由人工覆核轉為暫停。到期時仍有四份不同。網路多等一天，兩件新增暫停之前都已有兩邊皆可送審的日期。是否能在送審後重啟審查，以及當時能否改變承諾，均未確定。

**另一次測試。** 以截止日為準，五組被設定為有問題的情境中，C 暫停三組，D 暫停四組。五組都曾先送審。唯一差異來自 `withdrawal`。D 在 6 月 4 日看到收貨紀錄不符，查閱權至 5 日止，另有一筆從 5 日起生效而只供 D 使用的內部暫停指示。只移除暫停指示，兩邊到期時都停三組。只保留指示而移除收貨異議，仍是三組對四組。讓 C 也取得指示，兩邊都停四組。實驗只能分辨程式採用哪一筆輸入，無法證明未收到警訊仍會發出指示。

**誰會及時回覆？** 沿用假設的十萬次查核，其中一千次有問題，總共八萬次能及時取得資料。若有問題的案件有八百次及時取得資料，平均每次查核淨值為正 138.32 美元。若改為五百次，其餘三百次及時回覆落在正常案件，平均便轉為負 11.80 美元。其他假設不變時，有問題案件的及時取得率須達約 52.36% 才能打平。這些數字來自假設。應獨立追查未回覆及表面正常的樣本，對照同樣有權限且能力足夠的雙邊流程，記錄送審後重啟、最後可調整時間、誤停、實際行動與總成本。

以上均為揭題後另做的敏感度檢查，保留原始得分。請從儲存庫根目錄使用上列指令重現。
