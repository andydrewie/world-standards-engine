# Reading a name in a source

The 71 selected passages and role groups contain 280 literal mentions from 23 source bodies. A single passage can carry several roles, and the same announcement can appear on both companies’ sites. These counts measure indexing work. Use the parent observation and its overlap group to assess provenance.

Search the spelling in the original passage. **QCT** and **Quanta Cloud Technology (QCT)**, **Hon Hai** and **Hon Hai Precision Industry Co.**, **Samsung** and **Samsung Electronics** are separate tokens here. A partial match helps find a passage. It supplies no legal identity, affiliate relationship, authority, delivery or ownership. **JPMORGAN CHASE FUNDING, INC.** and **JPMORGAN CHASE BANK, N.A.** appear separately in M-059. Never roll these entries into one lender. Empty results are inconclusive. Some named entries are platforms or brands.

- M-001 to M-031 preserve NVIDIA's period-specific manufacturing disclosures. They list sample firms for common activities. They cannot allocate a step to a product or a lot. The memory passages in the FY2021–23 filings explicitly name Samsung Semiconductor, Inc. In FY2024–26 the paragraph defines Samsung as Samsung Electronics Co., Ltd. A change in reported wording cannot by itself show a change in contracting entity.
- M-032 to M-051 separate plans, work in progress, product availability, preview stages and statements about users. NVIDIA included ASUS in Grace plans in May 2022 and Blackwell plans in March 2024. An ASUS statement about a particular server is a different proposition.
- M-052 to M-061 separate lender and investment announcements, cloud relationships and signature blocks. A signature block supplies no current funded amount. The OpenAI financing round's two announcements give successive totals.
- M-062 to M-065 cover proposed infrastructure. UP-076 and UP-077 concern one project, as described by its two participants. They describe planned use of over 50,000 GPUs. They cannot establish the installed count. The March 2026 GTC account still describes plans. The separate Korean cloud plan has a 2027 target. Neither supplier status nor a design target proves a delivered unit.
- M-066 to M-071 distinguish Wistron's FY2021 design manufacturing role, plans for H100 systems and cloud instances in a March 2022 release, and H200 upgrade capability in November 2023. A server maker could support an upgrade without ever supplying that machine. Compare M-070 with the separate M-071 cloud outlook.

The first display day is the later of the list's known date and the parent observation's known date. Period may describe an earlier agreement or a future target. A parent is a pointer to the same source body, possibly to a different passage. Use the list's own locator. All entries are public context.

From the repository root, run the following, setting LISTS to the directory holding this file and the three source variables to local receipt directories. Without the three options this checks metadata and the graph only.

~~~sh
python "$LISTS/check_mentions.py" \
  --upstream "$UPSTREAM" --downstream "$DOWNSTREAM" --finance "$FINANCE"
~~~

The full check reads saved HTML by the basenames in `mention-ranges.json`. It decompresses upstream gzip files, compares SHA-256 of each source body, normalizes the selected UTF-8 HTML text with the standard-library parser, NFKC and whitespace folding, then checks half-open Unicode character offsets, UTF-8 passage SHA-256 and spellings in order. The ranges contain no source copies. A successful replay alone cannot validate publication times, interpretations or truth. Recheck source metadata and open the indicated passage if any of those is disputed.

## 如何查閱文獻中的名稱

這份索引從 23 份來源本文選出 71 組角色與段落，依原文拼法記錄 280 次名稱。同一段可以涵蓋數個角色，兩家公司也可能分別刊載同一項合作公告。這些數字只反映索引規模。查核時應回到原觀察項目及其來源重疊群組。

請保留原文名稱。QCT 與 Quanta Cloud Technology (QCT) 分別收錄。M-059 的 JPMORGAN CHASE FUNDING, INC. 與 JPMORGAN CHASE BANK, N.A. 也須分開查證。搜尋結果可能是平台或品牌。名稱相似無法證明法人身分、關係企業、授權、交貨或所有權。查無結果也無法排除關係。

- M-001 至 M-031 摘錄 NVIDIA 各財年的製造資訊。列舉業者未指明個別產品、批次或分工。記憶體段落在 2021 至 2023 財年明列 Samsung Semiconductor, Inc.，2024 至 2026 財年以 Samsung 指 Samsung Electronics Co., Ltd.。僅憑稱呼變化無法確認簽約主體曾經變更。
- M-032 至 M-051 區分計畫、開發、預覽、正式供應與使用者陳述。NVIDIA 在 2022 年 5 月和 2024 年 3 月公布的計畫都提到 ASUS。ASUS 自行公布特定機種應另行查證。
- M-052 至 M-061 分列融資公告、投資、雲端關係與貸款方簽署欄。簽署欄未列實際動撥餘額。OpenAI 同一輪募資的兩次公告不得相加。
- M-062 至 M-065 為規劃中的設施。UP-076 與 UP-077 是同一計畫的雙方公告。超過 5 萬顆 GPU 是規劃規模，未證實安裝數量。2026 年 3 月的 GTC 報導仍稱計畫。另一項韓國雲端設施計畫以 2027 年為目標。供應商身分與設計用途都無法證實交貨。
- M-066 至 M-071 區分 Wistron 在 2021 財年的原始設計製造角色、2022 年 3 月公告的 H100 伺服器與雲端計畫，以及 2023 年 11 月所述的 H200 升級能力。M-070 的升級能力和 M-071 的雲端部署展望皆未證實交機。

須等索引與原觀察項目都可查閱才能顯示。期間可能是先前的簽約日或未來的目標。原觀察項目只指向同一份來源，核對時請使用各組自己的段落定位。以上均為公開背景資料。

上方指令若未指定三個來源資料夾，只會核對圖譜與中繼資料。完整比對會查核原始本文、正規化段落的 SHA-256 與名稱順序。仍須另行查證公開時間、詮釋與真實性。
