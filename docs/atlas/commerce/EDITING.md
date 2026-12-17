# Editing and checking the commerce diagrams

[English index](README.md) · [繁體中文目錄](README.zh-Hant.md) · [編輯說明](#zh)

## From a decision to a drawing

1. Choose one action-changing fact. Read its source links in the index and replay the example in [claims.py](claims.py) or the [ecosystem crosswalk](relationships.py). Distinguish invented transactions, dated issuer disclosures and the technical capabilities described for a particular version. Keep the date of a new input visible.
2. Edit the paired `-en.mmd` and `-zh.mmd` sources. Keep the same node identifiers and links across languages. Use `accTitle` for the question and `accDescr` for the accessible summary. Use `<br/>` to separate label lines and `%% title` to set the phone heading. Other named comments supply section captions or line breaks. Keep link captions and their printed counterparts aligned.
3. [catalog.py](catalog.py) reads the Mermaid labels and holds status, source paths and notes. [plates.py](plates.py), [timing.py](timing.py) and [ecosystem.py](ecosystem.py) place the relationships, quantities and labels. [canvas.py](canvas.py) draws the type, lines and symbols as named SVG groups. A new relationship, quantity scale or result can require a new drawing. Check both layouts. Mermaid renders the underlying logic independently.
4. Regenerate the indexes, [catalog](catalog.json) and SVGs together. The primary SVGs keep live text, a title and a description. You can open a copy in a vector editor. Transfer lasting edits to the sources because regeneration replaces the SVG files.

## Local replay

Run at the repository root. Rendering and byte comparison use the Python standard library. The example checks use the project's local commerce kernel. The browser check uses Playwright, Chromium, Latin and Traditional Chinese fonts, and a trusted local Mermaid browser bundle. Set `MERMAID` to that file. Set `WSE_CHROMIUM_BIN` to the browser executable if needed. Neither the index nor the drawings load Mermaid when viewed.

```sh
python -B -m docs.atlas.commerce.build
python -B -m docs.atlas.commerce.build --check
python -B -m docs.atlas.commerce.claims -v
python -B -m docs.atlas.commerce.relationships
python -B -m docs.atlas.commerce.verify --mermaid "$MERMAID"
```

To inspect printed text independently, choose a temporary directory outside the repository as `PROOFS`. The last command uses PyMuPDF. The two PDFs are temporary proofs for checking the editable SVGs.

```sh
python -B -m docs.atlas.commerce.verify --mermaid "$MERMAID" --proof-dir "$PROOFS"
python -B -m docs.atlas.commerce.proof_text "$PROOFS"
```

## What the checks cover

The [browser test](verify.py) uses the index picture markup with 33 CSS pixels of space on each side and a maximum content width of 1,012. The phone layout has its own 350-unit canvas. The 1,060-unit wide drawing takes over above a viewport width of 760. Chromium measures text boxes at the native size and scales the minimum type size to the rendered width. The test checks text overlaps, outer padding and contrast at three horizontal positions per label. Confirm arrows and meaning by eye. The [print check](proof_text.py) matches normalized strings on each page, inspects text bounds and checks for image objects.

| Local check | Observed result |
| --- | --- |
| Case replay | 13 of 13 plates including 12 example checks and one map checked against 13 dated rows |
| Editable graphs | 26 of 26 Mermaid renders with equal node and link counts across languages |
| SVG text | 52 drawings, 1,595 labels per font stack. Primary Liberation Sans and Serif, alternate DejaVu Sans and Serif. Both used Noto CJK for Traditional Chinese. Lowest sampled contrast 5.56 to 1. |
| Picture selection | 104 of 104 at 320, 390, 768 and 1,440 CSS px. Smallest type 13.06 CSS px at a content width of 254. |
| A4 portrait | 26 pages. All 807 label strings present. Smallest text span 12.37 pt. |
| A4 landscape | 26 pages. All 788 label strings present. Smallest text span 12.49 pt. |

In an early fallback-font pass, 16 of 36 drawings had a margin or text-box warning. In the later set of 12 drawings, two mobile diagrams also needed shorter English labels or adjusted column positions. Shorter wording and wider gaps resolved the warnings. Mermaid initially used HTML for link labels even with the global HTML option disabled. The test now also disables HTML in the flowchart settings. This setting affects the offline source test only.

The timing checks distinguish the earlier CSIS analysis from the House publication that starts the 69-day interval. They also compare the exporter’s delivery and permission dates and replay six common response times against the amendment deadline.

The map uses ten role examples and three observations about one credit agreement. [relationships.py](relationships.py) checks party names, dates, source IDs, declared overlap, diagram branches and labels. Keep the facility separate and the role links undirected. A dated corporate statement cannot satisfy an order-level check.

Local check environment included Python 3.12, Playwright 1.62.0, Chromium 156.0.8078.79, PyMuPDF 1.26.6 and a local Mermaid bundle with SHA-256 `d0830a6c05546e9edb8fe20a8f545f3e0dc7c4c3134d584bad9c13a99d7a71e0`. Results describe these local renders. Other fonts or viewers can change metrics. Understanding time, legal sufficiency and reader behavior remain unmeasured.

<a name="zh"></a>

## 編輯與驗證圖解

1. 先選一項會影響決策的事實。由[目錄](README.zh-Hant.md)查閱依據，並以 [claims.py](claims.py) 重現案例，或以 [relationships.py](relationships.py) 核對生態系圖。分開核對虛構交易、實際公開紀錄與特定日期的服務功能，更動原始資料時須註明日期。
2. 成對編輯 `-en.mmd` 與 `-zh.mmd`，節點代號和連線應一致。問題寫入 `accTitle`，無障礙摘要寫入 `accDescr`。用 `<br/>` 分行，`%% title` 指定手機標題的換行位置。其他具名註解提供標示和換行。確認箭頭說明與圖上文字一致。
3. [catalog.py](catalog.py) 讀取 Mermaid 標示，並記載實作狀態、出處和補充說明。[plates.py](plates.py)、[timing.py](timing.py) 與 [ecosystem.py](ecosystem.py) 分別安排手機版與寬版的關係、數值與文字。[canvas.py](canvas.py) 以可編輯的 SVG 群組繪製線條和圖示。若更改關係、比例或結果，兩種版面都須重查。Mermaid 可另行繪製邏輯關係。
4. 在專案根目錄依照上方指令重新產生圖檔、目錄和 [catalog.json](catalog.json)。產生的 SVG 保留文字、標題和描述，可另存副本供向量軟體編輯。要保留的變更請回寫原始檔，重新產生時會覆蓋圖檔。

產圖與比對位元組只用 Python 標準函式庫。重現案例需要專案本機的交易判定核心。瀏覽器測試使用 Playwright、Chromium、英文字型與繁體中文字型。將 `MERMAID` 設為可信任的本機程式檔路徑。若需指定瀏覽器，設定 `WSE_CHROMIUM_BIN`。另做列印檢查時，將 `PROOFS` 設為專案外的暫存目錄，再以 PyMuPDF 核對兩份 PDF。

本次本機驗證涵蓋 13 項圖解、26 份 Mermaid、52 張 SVG。初測替代字型時，原有 36 張圖有 16 張出現邊界或文字框重疊警示，後來新增的 12 張圖也有兩張英文手機版需要調整。縮短文字、調整間距後，兩套字型各通過 1,595 個文字標示的檢查。Mermaid 最初以 HTML 繪製連線標示，加上流程圖專用設定後改用 SVG 文字。

時間軸的檢查分開核對較早的 CSIS 分析和眾院公布信函的日期，69 天由後者起算。程式也核對出口商收到紀錄及獲准使用的日期，逐一重現六種回應天數，查明能否趕上改約申請期限。

生態系圖包含十個角色範例，以及同一份融資協議的三項紀錄。程式核對當事人、日期、來源代號、紀錄重疊關係、圖中分支及文字。公司角色分支不標方向，融資協議另列。即使公司公告有明確日期，仍不能代替特定訂單查核。

四種螢幕寬度共 104 次選圖皆符合預期，兩側各留 33 像素。最小字級為 13.06 CSS 像素，取樣所得最低文字對比為 5.56 比 1。A4 直式與橫式各 26 頁，分別找回 807 與 788 個文字標示，最小字級為 12.37 與 12.49 點。其他裝置或字型可能改變排版。箭頭位置和語意仍須目視確認。這些檢查未量測讀者理解速度、法律效力或實際採用情形。
