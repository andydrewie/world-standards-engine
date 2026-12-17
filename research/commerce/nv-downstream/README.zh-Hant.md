# 誰能在何時確認 NVIDIA 設備的去向？

*截至 2026 年 12 月 17 日的下游商業關係、契約與證據摘要*

[英文研究全文](README.md) · [營收重分類的推導與反例](presentation.md) · [資料來源與重現方法](methods.md) · [中英對照紀錄](ecosystem.json)

**最值得驗證的用途，是在企業仍能改變決定時，找出哪一項承諾缺少足夠的證據。** 例如，訂單已簽，客戶集團的審查範圍卻有變動。又或雲端服務合約持續有效，機器已經更換。WSE 若能指出受影響的決定、所缺的文件和最後可採取行動的時間，可能有助於提前覆核。公開資料無法證明 NVIDIA 因此就能預知政府決定、阻止某次轉運、提早取得許可或減少已列帳的費用。

研究整理了 16 個發布主體的 83 份原始文件，共 108 項有日期的紀錄。每項都有英文、繁體中文、適用限制、出處與查找位置。紀錄證明的是公司曾經作出的陳述或公開契約所載條款。若公司表示有人遭起訴，法律責任仍須另行認定。出版日期、合約日期、會計期間、當事人實際收件時間及外界可查閱的時間，必須分開處理。

## 一、當時可以做甚麼？

| 時間 | 當時可知的事實 | 尚可採取的行動 |
|---|---|---|
| 2022 年 3 月 18 日 | NVIDIA 已指出，最初的帳單地址可能與最終客戶所在地不同。[DN-001] | 財務分析應把帳單地、收貨地、總部與最終用途分欄。 |
| 2022 年 8 月 26 日至 31 日 | NVIDIA 在 31 日披露，26 日收到涉及 A100、即將推出的 H100 等特定產品的即時許可要求。原先預期的中國銷售中，約 4 億美元受影響。[A22] | 收到通知者可立即核對未完成訂單與許可範圍。外界使用這份公告時已晚了五個日曆日。 |
| 2023 年 10 月 17 日至 24 日 | 公司先說明總部和最終母公司的適用問題，再於 24 日披露，23 日收到部分產品立即適用的通知。[A23] [B23] | 應查明個別通知及生效時點，不能僅依一般過渡期判斷。 |
| 2025 年 4 月 9 日至 15 日 | 依 NVIDIA 於 15 日的披露，公司在 9 日收到 H20 許可要求，14 日獲告知期限不定，預估相關費用最高約 55 億美元。[B25] | 分別核對產品、最終母公司、用途、許可及尚可變更的採購承諾。公開資料比首次通知晚六個日曆日。 |
| 2025 年 5 月至 8 月 | 2026 財年第一季相關費用為 45.38 億美元，第二季轉回 1.80 億美元，上半年淨額為 43.58 億美元。[C126] [C226] | 應核查存貨、超額採購、重用材料及現金流。預估額與實際費用的差額無法衡量系統節省了多少。 |

這些日數是公告時間差。企業原有的合規與財務團隊也可能在收件當日採取行動。不能把時間差當成 WSE 的偵測優勢。後來核發的許可、供應商的履行情況及應收款回收，亦須逐項核實。

## 二、同一批營收，可以有兩種地理分類

NVIDIA 在 2025 年 11 月 19 日公布的季報中，將地理分類依據從客戶帳單地改為客戶總部所在地，並重列比較數。[DN-009] 2026 年 2 月 25 日公布的年報，才提供這組資料中的 2025 財年全年比較。[DN-005] [DN-010]

下表單位為百萬美元。為了維持相同分類，原先單列的新加坡併入其餘地區。

| 2025 財年 | 依帳單地 | 依客戶總部 | 差額 |
|---|---:|---:|---:|
| 美國 | 61,257 | 77,482 | +16,225 |
| 臺灣 | 20,573 | 23,600 | +3,027 |
| 中國含香港 | 17,108 | 25,048 | +7,940 |
| 其餘地區 | 31,559 | 4,367 | −27,192 |
| 全球 | 130,497 | 130,497 | 0 |

若兩份表涵蓋同一批已認列營收，期間、幣別、認列與扣減方式一致，每一筆權重非負且固定，則至少有 **27,192 百萬美元，即 20.837%** 的營收改變了地理標籤。算法是將各列正差額相加，也等於絕對差額合計的一半。每列最多保留兩種分類中較小的金額，餘額必須重新分配。若各欄均四捨五入至百萬美元，估計下限的保守範圍為 27,190.5 至 27,193.5 百萬美元。實際變動可以更多。全球總額相同，本身不足以證明上述前提成立。

**反例說明了誤判如何產生。** 只看全年總表，同時屬於「新加坡帳單」與「中國含香港總部」的營收可以從零到 23,684 百萬美元。再要求同時符合上半年、第三季和第四季的比較數，範圍縮為零至 23,113 百萬美元。假如分析者額外假定「實際變動剛好最少」，就會推算出至少 771 百萬美元的重疊。這個正下限來自額外假設。公開表格仍容許重疊為零，任何重疊額都不能證明貨物的運送路徑。[驗算程式](overlap.py)逐一建立符合各期邊際總額的反例。

何時可以算出結果也很重要。2026 財年上半年截至 2025 年 7 月 27 日，原列中國含香港帳單營收 8,291 百萬美元。[DN-008] 到 2025 年 11 月 19 日，才可以用首九個月總部數減第三季，算出 16,617 − 2,973 = 13,644，較帳單數多 5,353。當天仍無法拆分第一、二季。至 2026 年 5 月 20 日，新的第一季比較數讓外界可算出舊年第二季為 3,985。8 月 26 日的直接比較數再予確認。[DN-014] [DN-015] 不能讓 2025 年 4 月的決策人使用這些事後資料。

同樣地，2025 財年按新加坡帳單計算約佔全球營收 18%，實際運往當地的金額佔全球營收少於 2%。[DN-005] 次年第一季「超過 99% 與美國客戶訂單有關」只適用於開單至新加坡的特定受管制資料中心運算產品營收，不能套用到整列 9,017 百萬美元。[DN-007] 直接與間接客戶可能重疊，年度表格內的客戶代號也可能改變。不能依名稱代號、相同比例或雲端商的客戶名單推定 NVIDIA 未公開的客戶身分。[DN-003] [DN-004] [DN-011]

## 三、供應、所有權、保管及使用是不同關係

* **製造與整合。** 鴻海集團、工業富聯及 Big Innovation Company 在不同公告中扮演不同角色。規劃中的臺灣超級電腦、預計使用的研究團隊及驗收完成的設備需要各自的證據。[DN-016] [DN-023] [DN-032] [DN-033] 緯創 2025 年計畫中的 Dallas 與 2026 年報導的 Fort Worth D1 廠，需以廠址與專案文件核對。後者區分 GB300 現有生產和 Rubin 未來生產。[DN-031] [DN-036]
* **系統品牌與通路。** 廣達與雲達的現行公司資料可說明集團關係，無法倒推歷史訂單。[DN-040] [DN-041] 光寶的機櫃電源、技嘉系統、Giga Computing 的伺服器與華碩的 HGX 設計，各有不同範圍。[DN-027] [DN-020] [DN-039] [DN-022] 美超微（Supermicro）年報明列 NVIDIA 為供應商。Ingram Micro 亦列 NVIDIA 和美超微為供應商。兩個供應商名稱不足以串成一條轉售路徑。Arrow 和 TD SYNNEX 的通路獎項亦不能證明個別出貨。[DN-042] [DN-045] [DN-054] [DN-055] [DN-056] [DN-051] [DN-053]
* **雲端與資產。** CoreWeave 表示 NVIDIA 供應 GPU 並持有其股票。反方向也有合約，NVIDIA 在有關服務交付、可用性及終止條件下，承接尚未售出的剩餘容量，初始安排價值 63 億美元，期限至 2032 年 4 月 13 日。[DN-099] [DN-069] 2026 年 1 月另有 20 億美元股權投資。[DN-076] 這些金額不能相加當作設備銷售或預期損失。
* **服務與使用者。** Microsoft、Meta 及 OpenAI OpCo, LLC 的條款各異。Microsoft 的地區預設有例外，Meta 條款將服務設備所有權保留給 CoreWeave，OpenAI 的合約允許有限度的同類替換。[DN-068] [DN-075] [DN-073] Equinix 另有替客戶操作其自有 DGX 設備的服務。[DN-063] 營運商、所有人、承租戶和實際使用者可以不同。服務持續期間也可能更換機器。
* **場地與容量。** Core Scientific 與 CoreWeave 的合併提案在 2025 年 10 月 30 日終止，託管關係仍須另查。[DN-087] [DN-088] [DN-089] 2025 年底至 2026 年第三季，租用容量維持 590 MW，可計費容量依序為 120、225、395、485 MW。[DN-090] [DN-091] [DN-093] [DN-094] 可計費表示服務開始且正在收費。這些數字無法推算實際用電、裝機數或個別租戶的活動。

## 四、序號到底由誰持有？

2023 年 7 月 30 日的一份融資合約在 2025 年 3 月 3 日才見於本研究採用的申報文件，相隔 582 日。借款申請涉及適用的 GPU 伺服器序號、數量、採購單及預計契約現金流。通常須提前十四個營業日，首次延遲動用貸款另有五日規定。申請也可涉及未來採購。貸方的查核權及保密義務各有條件。[DN-095] [DN-096] [DN-097] [DN-098]

2026 年另三份合約的借款主體各異，約定在借款或提款後六十日內向貸方提交適用的機櫃序號。單顆 GPU 清單須視是否收到指定來源的資料而定，借款人負有以商業上合理的努力提供副本的義務。[DN-103] [DN-104] [DN-105] 機櫃、伺服器與單顆 GPU 是三個不同層級。未屆期、尚不明是否觸發、無權提供及已逾期未交，應分開處理。製造商不能據此假定自己有查閱權。

## 五、四種條件下的決策

| 條件 | 最早合理介入時點 | 能做的事與仍缺的證據 |
|---|---|---|
| A　既有合規與財務團隊 | 審單、承諾前及收到適用的新通知時 | 核對產品、當事人、母公司、用途及許可，評估尚可避免的成本。試算表和現有系統已能完成上述公開數字的計算。 |
| B　僅用公開資料的 WSE | 經核實的資料公開時 | 可追溯版本與日期，修正錯誤的風險模型，提出覆核。尚無證據顯示可比同樣掌握資料的 A 更早發現個案。 |
| C　另有授權的交易證據 | 取得可核對的真實訂單、變更、設備或許可資料時 | 若仍能調整承諾，可針對矛盾暫緩受影響的決定。需證明讀取權限、可信度與可採取行動的時間。 |
| D　假設已成熟的多機構授權網絡 | 獨立紀錄首次能對應同一資產、當事人與期間，或更正送達有權覆核者時 | 可限制揭露範圍，重新檢查受影響的決定。資料缺漏、共同來源、延遲或串通仍可能導致誤判。目前沒有歷史部署證據。 |

美超微 2026 年 3 月的聲明涉及三名相關人士遭起訴，公司表示自身未被列為該案被告。8 月披露的董事會主導調查有特定範圍。公司表示，調查沒有發現現任高階主管知悉所指事件的證據，也未發現直接銷售給已知受限制對象或地區的情形。政府調查仍在進行。11 月申報文件另述及傳票及持續提供文件的情形。[DN-047] [DN-048] [DN-049] [DN-050] 應保留證據並覆核相關風險。不能據此判定特定 NVIDIA 交易、當事人意圖或法律責任。

NVIDIA 的 Fleet Intelligence 技術文章於 2026 年 5 月刊出，所查版本在 8 月更新。該版本區分 Hopper、Blackwell、Vera Rubin 的支援範圍，以及只列後兩者的硬體驗證功能。[CT-015] 公司在 11 月 30 日表示已涵蓋超過十萬顆 GPU，並說明擬對美國以外的新型雲端商提出的要求和持續的出貨後現場核查。[CT-021] 目前沒有足夠分母計算覆蓋率，也不能假設某家業者已參與。一次硬體驗證無法同時證明所在地、所有權與後續遠端使用者。

**建議先做小範圍、具權限的對照評估。** 用相同資料比較現有工具與 WSE，之後再分別加入額外文件，量度在最後可行動時點前的有效預警、漏判、誤停、額外延誤、拒絕提供資料、人工成本與保密負擔。結果不明者另列。這批公開資料不足以估計真實比率、所節省的金額或交易對手的提供意願。如果同一批人員使用現有工具便能更低成本地及時作出同樣決定，就缺乏擴大蒐集資料的理由。

[A22]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581022000146/nvda-20220826.htm>
[A23]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581023000217/nvda-20231017.htm>
[B23]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581023000221/nvda-20231023.htm>
[B25]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm>
[C126]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000115/q1fy26cfocommentary.htm>
[C226]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000207/q2fy26cfocommentary.htm>
[CT-015]: <https://developer.nvidia.com/blog/introducing-nvidia-fleet-intelligence-for-real-time-gpu-fleet-visibility-and-optimization/>
[CT-021]: <https://nvidianews.nvidia.com/news/nvidia-announces-expanded-national-security-and-export-controls-compliance-programs>
[DN-001]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581022000036/nvda-20220130.htm>
[DN-003]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm>
[DN-004]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm>
[DN-005]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm>
[DN-007]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000116/nvda-20250427.htm>
[DN-008]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm>
[DN-009]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000230/nvda-20251026.htm>
[DN-010]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm>
[DN-011]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm>
[DN-014]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581026000052/nvda-20260426.htm>
[DN-015]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm>
[DN-016]: <https://nvidianews.nvidia.com/news/taiwans-tech-titans-adopt-worlds-first-nvidia-grace-cpu-powered-system-designs>
[DN-020]: <https://nvidianews.nvidia.com/news/nvidia-hopper-gpus-expand-reach-as-demand-for-ai-grows>
[DN-022]: <https://press.asus.com/news/press-releases/asus-unveils-escn8-e11-an-hgx-h100-eight-gpu-server>
[DN-023]: <https://nvidianews.nvidia.com/news/nvidia-partners-with-foxconn-to-build-factories-and-systemsfor-the-ai-industrial-revolution>
[DN-027]: <https://www.qct.io/Press-Releases/index/PR/Corporation/QCT-Teams-Up-with-LITEON-to-Showcase-NVIDIA-GB200-NVL72-Cabinet-Power-Solution-at-COMPUTEX-2024/4/0>
[DN-031]: <https://blogs.nvidia.com/blog/nvidia-manufacture-american-made-ai-supercomputers-us/>
[DN-032]: <https://nvidianews.nvidia.com/news/foxconn-ai-factory-tsmc-taiwan-nvidia>
[DN-033]: <https://nvidianews.nvidia.com/news/foxconn-ai-factory-tsmc-taiwan-nvidia>
[DN-036]: <https://blogs.nvidia.com/blog/wistron-manufacturing-texas/>
[DN-039]: <https://www.gigabyte.com/press/news/2474>
[DN-040]: <https://www.qct.io/Company-AboutQCT/index>
[DN-041]: <https://www.quantatw.com/Quanta/english/Default.aspx>
[DN-042]: <https://www.sec.gov/Archives/edgar/data/1375365/000137536522000103/smci-20220630.htm>
[DN-045]: <https://www.sec.gov/Archives/edgar/data/1375365/000137536525000004/smci-20240630.htm>
[DN-047]: <https://www.sec.gov/Archives/edgar/data/1375365/000137536526000011/a991.htm>
[DN-048]: <https://www.sec.gov/Archives/edgar/data/1375365/000137536526000022/smci-20260630.htm>
[DN-049]: <https://www.sec.gov/Archives/edgar/data/1375365/000137536526000022/smci-20260630.htm>
[DN-050]: <https://www.sec.gov/Archives/edgar/data/1375365/000137536526000027/smci-20260930.htm>
[DN-051]: <https://blogs.nvidia.com/blog/nvidia-partner-network-awards/>
[DN-053]: <https://blogs.nvidia.com/blog/partner-network-awards-2025/>
[DN-054]: <https://www.sec.gov/Archives/edgar/data/1897762/000162828025010298/ingm-20241228.htm>
[DN-055]: <https://www.sec.gov/Archives/edgar/data/1897762/000162828026013588/ingm-20251227.htm>
[DN-056]: <https://www.sec.gov/Archives/edgar/data/1897762/000162828026013588/ingm-20251227.htm>
[DN-063]: <https://newsroom.equinix.com/2024-01-24-Equinix-Announces-Fully-Managed-Service-for-NVIDIA-DGX-AI-Supercomputing>
[DN-068]: <https://www.sec.gov/Archives/edgar/data/1769628/000119312525044231/d899798dex1023.htm>
[DN-069]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962825000047/crwv-20250909.htm>
[DN-073]: <https://www.sec.gov/Archives/edgar/data/1769628/000119312525216497/d17274dex101.htm>
[DN-075]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962825000050/redactedmetamsa929finald.htm>
[DN-076]: <https://nvidianews.nvidia.com/news/nvidia-and-coreweave-strengthen-collaboration-to-accelerate-buildout-of-ai-factories>
[DN-087]: <https://www.sec.gov/Archives/edgar/data/1839341/000119312525156266/d945892d8k.htm>
[DN-088]: <https://www.sec.gov/Archives/edgar/data/1839341/000114036125039808/ef20057995_8k.htm>
[DN-089]: <https://www.sec.gov/Archives/edgar/data/1769628/000095010325014006/dp236631_8k.htm>
[DN-090]: <https://www.sec.gov/Archives/edgar/data/1839341/000162828026013305/core-20251231.htm>
[DN-091]: <https://www.sec.gov/Archives/edgar/data/1839341/000162828026031396/core-20260331.htm>
[DN-093]: <https://www.sec.gov/Archives/edgar/data/1839341/000183934126000014/core-20260630.htm>
[DN-094]: <https://www.sec.gov/Archives/edgar/data/1839341/000183934126000030/core-20260930.htm>
[DN-095]: <https://www.sec.gov/Archives/edgar/data/1769628/000119312525044231/d899798dex108.htm>
[DN-096]: <https://www.sec.gov/Archives/edgar/data/1769628/000119312525044231/d899798dex108.htm>
[DN-097]: <https://www.sec.gov/Archives/edgar/data/1769628/000119312525044231/d899798dex108.htm>
[DN-098]: <https://www.sec.gov/Archives/edgar/data/1769628/000119312525044231/d899798dex109.htm>
[DN-099]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962825000047/crwv-20250909.htm>
[DN-103]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm>
[DN-104]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962826000357/ex101creditagreement.htm>
[DN-105]: <https://www.sec.gov/Archives/edgar/data/1769628/000176962826000496/ex101ca.htm>
