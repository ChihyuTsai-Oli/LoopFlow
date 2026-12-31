# LoopFlow 2 — Rhino 指令與按鈕巨集

本文件記錄**開發按鈕**（ScriptEditor 指向 repo）與**正式無底線指令**的對照。使用者安裝的是 yak 裡的 `LoopFlow.rui`。指令 ID 的正式契約在 `資料契約.md`。日後要統一調整指令名稱，先改這份與 `指令名稱.txt`，再同步契約、入口檔名與程式。

規則：

- 入口檔名即開發期指令 ID。入口只轉交 command，不放業務邏輯。
- 巨集路徑指向這台開發機的 repo 位置；換機只改路徑，不改指令名稱。程式與契約不得寫死任何電腦的絕對路徑。
- 改程式後須**完全關掉 Rhino 再開**。
- 不要按 1.x 工具列上的同名按鈕。
- **不要改入口檔名。** 正式指令已登錄成無底線名稱（見下方對照）。

開發與驗收時貼下面的巨集，路徑一律是 `E:\_GitHub\LoopFlow\v2\src\entrypoints\`；改過程式後完全關 Rhino 再開。日常使用已裝的 Package Manager 工具列即可。舊的 `wip\` 資料夾已於 2026-12-21 刪除，本機若還有指向 `wip\src\entrypoints\` 的舊開發按鈕，按下去會找不到檔案，可直接移除或改成上述路徑。

## 正式指令名稱

使用者在 Rhino 命令列輸入的是**無底線**名稱。開發期 ID、入口檔名與契約維持底線。純名稱清單見 `指令名稱.txt`。打包方式見 `發布與建置.md`。

| 開發期 ID | 正式指令 |
|---|---|
| `LF_Open_Dictionary` | `LFOpenDictionary` |
| `LF_Open_Dictionary_Export` | `LFOpenDictExport` |
| `LF_Nexus` | `LFNexus` |
| `LF_Export_Type_Layers` | `LFExportTypeLayers` |
| `LF_Publish_Exchange` | `LFPublishExchange` |
| `LF_Data_Viewer` | `LFDataViewer` |
| `LF_Tagger_Grab` | `LFTaggerGrab` |
| `LF_Tagger_Laser` | `LFTaggerLaser` |
| `LF_Tagger_Index` | `LFTaggerIndex` |
| `LF_Tagger_Layout_ID` | `LFTaggerLayoutID` |
| `LF_Anchor_Frame` | `LFAnchorFrame` |
| `LF_Anchor_Update` | `LFAnchorUpdate` |
| `LF_Catalog` | `LFCatalog` |
| `LF_Infuser_Part` | `LFInfuserPart` |
| `LF_Infuser_All` | `LFInfuserAll` |
| `LF_TAG-O` | `LFTagO` |
| `LF_Extract_CP` | `LFExtractCP` |
| `LF_Duplicate_Layout` | `LFDuplicateLayout` |
| `LF_Sync_Worksession` | `LFSyncWorksession` |
| `LF_Document` | `LFDocument` |
| `LF_Language` | `LFLanguage` |

## 正式工具列（`LoopFlow.rui`）

來源：`v2/docs/toolbar/LoopFlow.rui`。產品按鈕都是左鍵；Document 右鍵為 `LFLanguage`。兩顆字典各自獨立左鍵，不是同一顆的右鍵。Section 仍是 Rhino 內建巨集。不含 D08 migrate、Cabinet／2D、開發輔助。

| 按鈕 | 左鍵 | 右鍵 |
|---|---|---|
| Sync Worksession | `! _LFSyncWorksession` | — |
| 開原字典 | `! _LFOpenDictionary` | — |
| 開匯出字典 | `! _LFOpenDictExport` | — |
| 匯出 Type Layers | `! _LFExportTypeLayers` | — |
| Nexus | `! _LFNexus` | — |
| 發布 | `! _LFPublishExchange` | — |
| 檢視 | `! _LFDataViewer` | — |
| Section | `! _ClippingSections` | — |
| Clipping Drawings | `! _ClippingDrawings` | — |
| Clear Sections | `! _ClearClippingSections` | — |
| Align Drawings | `! _AlignClippingDrawings` | — |
| Update Drawings | `! _UpdateClippingDrawings` | — |
| 註冊 View | `! _LFAnchorFrame` | — |
| Anchor Update | `! _LFAnchorUpdate` | — |
| Extract | `! _LFExtractCP` | — |
| Duplicate Layout | `! _LFDuplicateLayout` | — |
| Layout ID | `! _LFTaggerLayoutID` | — |
| 圖目錄 | `! _LFCatalog` | — |
| Laser | `! _LFTaggerLaser` | — |
| Grab | `! _LFTaggerGrab` | — |
| Index | `! _LFTaggerIndex` | — |
| Infuser Part | `! _LFInfuserPart` | — |
| Infuser All | `! _LFInfuserAll` | — |
| TAG-O | `! _LFTagO` | — |
| Document | `! _LFDocument` | `! _LFLanguage` |

## 各指令操作

操作順序與介入點見 `工作流程.md`，實機檢查見 `回歸測試清單.md`。以下「D08 Tag」指官方 Tag 圖塊，見 `Tag圖塊維護.md`。

### Grab

- 在 **Layout** 先選 Tag 圖塊，再在目標 Detail 內點一下進入模型空間，然後選來源（剖面 2D 線、3D 物件或家具圖塊）。
- Height／Finish 綁物件 `_07_UUID`；圖 B 已清掉 UUID 時改讀 `lf_source_object_ids`（恰好一個 UUID 或一個 3D 物件才綁；兩個以上停止、不猜測）。
- 家具 Item 綁 Block 名稱（`FF-01__Chair-1`）**以及該實例**，之後 Infuser／TAG-O 才能跟改名與刪除。
- **`TAG_ITEM` 與要抓的家具圖塊必須在同一個 `.3dm`**：Grab 有兩條流程：點 2D 檔裡定義的家具圖塊，吸取圖塊名稱當 Tag 名稱；或點 2D 檔中由 3D 模型生成的剖面線（Height／Finish）。2D／3D 分成兩個檔再用 `.rws` 連結時，連結檔家具不支援。無法確認來源屬於目前檔案時停止，保留原綁定。
- Esc、點在 Detail 外、鎖定（`lf_00_lock_state=true`／`1`，或鎖定欄寫 `x`／`X`）、`TAG_DW`、Laser／Index／圖框圖塊都不寫入。
- 結束後回到 Layout。
- 不填 Infuser 顯示欄。
- 來源沒有 UUID 且索引也解不出時不猜測。

### Laser

- 在 **Layout** 先選 Height／Finish 的 Laser Tag，再在目標 Detail 內點一下剖面位置。
- 點須落在已登記的 Anchor Frame 內；用框內剖面 Hatch／Curve 中心對位（不含 Visible 背景），3D 用 Anchor Frame 寫死的 transform，不跟現況 Clipping Plane 元件，沿 Clipping Plane 法線從剖平面稍後方射出（含 Mesh／SubD 與圖塊裡的 srf／燈具／壁面設備）。Reflected 天花圖反向，往上打天花。
- 同一物件只算一次，穿過兩個物件就停止，清單最多兩個。
- 沒有框時提示請先執行 Anchor Frame。
- 框與圖一起平移不必重跑 Anchor Frame。
- 尺寸改變後先重出 2D，再跑 Anchor Update，然後使用 Laser。
- Esc、點在 Detail 外、鎖定（同上）、Grab／Item／`TAG_DW`／Index／圖框、0 或 ≥2 個重疊 View、沒打到、來源無 UUID，都不寫入。
- 多個命中時讓使用者選一個，清單只顯示圖層名（有物件名稱才附上），不顯示 GUID。
- 圖塊名不分大小寫。
- 不填 Infuser 顯示欄。
- 不接 Extract 來源索引。
- 日常不畫測試線。
- **選 Tag 時**命令列會出現 `DebugRay=No`，點成 Yes 才畫洋紅線（`LoopFlow::Debug_Laser`，不列印，約 20 公尺）；關 Rhino 前會記住。
- `Select Option ( Edit Run Open )` 是 ScriptEditor 自己的提示，不是 Laser 選項。

### Index

- 在 **Layout** 選 `TAG_SECTION_DETAIL` 或 `TAG_ELEV_1`～`4`，再從可搜尋清單選全檔任一 Layout 的 Detail（顯示頁名＋Detail 名，不顯示 GUID；點選時跳頁並 zoom）。
- 用該 Detail 模型空間中心對已登記 View 框，恰好一個才寫 `lf_target_view_id` 與所選頁名 `lf_target_layout`。
- Esc、鎖定（同上）、Grab／Laser／`TAG_ELEV_0`／圖框／`TAG_DW`、模型空間、沒有 Detail、0 或 ≥2 個 View、取消清單，都不寫入。
- 不寫 Detail GUID、不寫圖號顯示欄、不寫 `lf_sheet_id`。
- 圖塊名不分大小寫。
- 不進 Nexus。
- 不寫入 Detail。

### Layout ID

- 跑全檔 Layout。
- 系列第一頁寫 `**圖類別__圖號__圖名`（例如 `**IN__201__立面圖`、`**IN__A01__平面`），後面的頁只寫圖名。
- `//S__901__結構平面圖` 不編號但仍寫圖框，執行後保留 `//`。
- 圖號只要尾端是數字就放行；`101.9` 下一頁為 `101.10`。
- 核對清單三欄（原始名稱／修改後名稱／狀態、依 Layout 列表頁序）確認才寫入；取消整批零寫入。
- Layout 起點頁名保留 `**`，接續頁為三欄無星號；圖框 `lf_drawing_no` 寫空格格式（不含 `**`／`//`），並寫 `lf_drawing_name`、`lf_sheet_id`。
- 不寫 `lf_scale`。
- 不寫舊欄 `DWG_NO`／`DWG_NAME`。
- `TAG_ELEV_0` 寫目前頁編號，並清掉複製頁面留下的紅色斷連樣式；鎖定的不動。
- 未登錄 Block 勾選真正的圖框（預設全不勾）。
- 只改圖名：改第三欄再跑。
- 要改編號：該頁再加 `**` 再跑。
- 圖框已就緒但缺 `**`（也沒有可寫入的 `//`）時停止，警告只顯示命名規則與 Sample。
- 同一 `lf_sheet_id` 出現在多頁時，第一頁沿用、其餘發新 id。
- 詳細命名與操作見 `工作流程.md` §9。
- 一頁沒有圖框或有兩個圖框則跳過。
- 不進 Nexus。
- 刪頁後不留空號，順序只跟 All Layouts。

### 註冊 View 與 Anchor Update

- 首次登記：Anchor Frame。
- 尺寸改變：先重出 2D，再跑 Anchor Update。
- 換剖切位置、旋轉或鏡射：重跑 Anchor Frame。

- 在 **2D 模型空間**，以 `LFAnchorFrame` 選取整顆剖面圖塊，或剖面線／填充與 Text Dot，輸入框線外擴距離。
- 依 Text Dot 顯示文字、UserText 鍵名或圖塊名稱對應 Clipping Plane，找不到或無法唯一對應就停止。
- 框寫入 `lf_view_id`、`lf_view_name`、Clipping Plane 物件 ID 與固定 2D↔3D transform。
- 天花依實際圖面選 Rhino 8 手動水平翻轉或 Rhino 9 Reflected 投影；取消不寫入。
- 3D 尺寸改變並重出 2D 剖面後，在 2D 模型空間跑 `LFAnchorUpdate`，一次更新既有框的框線與對位，保留 View 身分。
- 外擴沿用登記時的距離。舊框沒有紀錄時由留白推算，推算不出用 50 並提示。
- 無法分辨圖 A 或圖 B 時會列出框名並略過。請在目標圖重跑 Anchor Frame，按剖切面編號沿用原框。
- 2D 尚未重出不要跑。
- 按鈕在 Anchor Frame 後面。

### 圖目錄

- 檔案有多份目錄時，先在「選取圖目錄」依頁名與目錄編號選一份，取消不寫入。只有一份時直接開面板。同一份目錄可以跨頁。
- 面板標題顯示目錄編號前八碼。指定圖號點與圖名點、生成、匯出、清除都只處理選定的目錄。要換另一份，請重開指令。
- 用 Duplicate Layout 複製目錄頁後，先跑 Layout ID。原目錄和複本請分別選取、生成，匯出 TXT 時使用不同檔名。
- 選獨立 Point 作為圖號（紅 `LoopFlow::Drawing_Number`）與圖名（綠 `LoopFlow::Drawing_Name`）定位點；選 Sheet 為頁序／圖號／圖名／頁名四欄，Shift 連選、Ctrl 加選或取消，反白即選取。
- 圖號／圖名來自 Sheet metadata。改過頁名裡的圖名但還沒跑 Layout ID 時會停止。
- 「生成 圖號/圖名」預覽後寫 `lf_catalog_sheet_id` 並在 `LoopFlow::Drawing_Text`（`#CDB38B`）產生文字，左下角對齊定位點。
- 再生成會更新內容，已移動的文字留在原處；生成、清除、匯出成功後關面板。
- 面板有六顆鈕，沒有 Refresh 與關閉鈕（用視窗右上角 X 或 Esc）。
- 成功不另彈確認窗；失敗才彈窗。
- 「清除定位點並還原圖層」會還原選取前的圖層並刪除目錄文字。
- 匯出 TXT 為 `圖名, 圖號`（UTF-8）。
- 定位點綁 `sheet_id` 不綁目前圖號；空位可不綁。
- `LoopFlow` 與其子圖層不列印（列印寬度設為 `No Print`／`PlotWeight = -1`）。
- 選到 Block、逐頁數量不符、同列失敗、Sheet 多於空位、metadata 過期、Esc／取消，都不寫入。
- missing／orphan Sheet 略過並報告。
- 新 Layout 不會自動納入。
- 不進 Nexus。

### Infuser Part

- 在 **Layout** 跑 `LF_Infuser_Part`，只處理**目前這一頁**的 D08 Tag（含標在 Detail 圖上的）。
- 其他圖塊略過。
- Height／Finish 先對 Registry 寫高程與 Type 顯示欄（UUID 不分大小寫）；對不到再讀模型上同一 `_07_UUID` 的現況（同 UUID 多筆取最齊的）。
- 家具若有綁定實例，讀該實例現況名稱再拆三段（改名會更新；實例刪除寫 `?`、塗紅）；Index 先用 `lf_target_layout` 對目標頁，沒有才從 View 反查，寫 `lf_sheet_code`／`lf_sheet_ref`。
- 同一 View 也打到本頁時用其他頁；其他頁拆不出圖號再改回本頁。
- 記下的目標頁已刪、或該頁沒有對到目標 View 的 Detail，則寫 `?`、塗紅，摘要標「目標消失」，不改對到別頁。
- 已標斷連的 Tag 不灌回；再綁定後跑 Infuser 可恢復。
- 不必刪 Tag。
- `lf_detail_no` 是手填（A、B、1），不注入。
- 會寫 `lf_host_sheet_id` 與 `lf_last_synced_revision`。
- 鎖定、`TAG_DW`、圖框、`TAG_ELEV_0`、比例、Detail 編號與備註都不改。
- 未綁定畫面為 `-`，不塗警示色。
- 沒有正式 Registry 時改讀 last-good，Height／Finish 仍可從模型讀；檔案壞掉則整批不寫。
- 結束會彈出摘要。

### Infuser All

- 跑 `LF_Infuser_All`，規則與 Part 相同，一次處理**全檔所有 Layout 頁**。
- 不限目前頁，模型空間也可跑。
- 結束彈出全檔摘要。

### TAG-O

- 跑 `LF_TAG-O`，開 **TAG-O ~ Holy Cargo ~~** 深色面板（可捲動），依 Layout 頁序列出已綁定 Tag，頁與頁之間灰線。
- `[正常]` 綠 `#AADC78`；`[過期]` 橘 `#EA9328`（自動欄 `!`、整顆塗橘）；`[斷連]` 紅 `#D81C1C`（自動欄 `?`、整顆塗紅）。
- 來源不在、目標頁／Detail 消失都顯示斷連。
- 未綁定不列出。
- **點選項目會反白該列、切到該 Layout 並拉近，留出圖框周圍。**
- 只檢查 D08 Tag 圖塊。
- 家具改名而未注入為過期，刪除綁定實例為斷連。
- 並列出沒被 Finish Tag 涵蓋的空間。
- 模型空間也可跑。
- 鎖定的 Tag 仍列出並標「鎖定」，但不改文字與顏色。
- 門窗與 `TAG_ELEV_0` 不列入。
- 沒掃到 Tag 時不顯示「全部正常」。
- 只檢查與上色，不自動修復；使用者依此自行修改。
- 斷連再綁定後跑 Infuser 可恢復，不必刪 Tag。

### Extract

- 在 **2D 模型空間**跑 `LF_Extract_CP`。
- 勾選 Clipping Drawing 的剖面根圖層（底下有 Visible／Hatch／Curve）。
- 根名稱以 `//` 開頭的不列入，一般 2D 圖層 `M2D` 也不列入。
- 複製到 `LoopFlow_Extract::Visible`、`::Hatch`、`::Curve_#RRGGBB`，Text Dot 另到 `::Text`，可列印；Visible／Hatch 列印色灰 `#BEBEBE`，其餘黑。
- 標註與再包的圖塊不複製。
- Text Dot 保留已對上的剖面名稱，供圖 B 的 Anchor Frame 對名。先擷取再登記時，重新擷取會按原剖面根圖層回查舊稿。
- 抽出線只留 Drawing 的 `lf_*`，不含 3D 的 `_01`～`_14`。
- 寫 `lf_drawing_id`、來源 `lf_view_id`（圖層前綴與框名完整相同，`LF_立面` 不會對到 `LF_立面2`）、來源 revision 與 `lf_source_object_ids`。
- 同一 View／同一剖面若已有抽出，選新增（預設）／取代／略過。有多份舊稿時從清單選要取代哪一份；取代前會反白該份並顯示件數，確認後才進行。新稿全部複製成功才刪除舊稿，失敗時舊稿保留。
- 已人工修改（`lf_provenance_state=modified`）不會被取代覆蓋。
- 可對抽出的圖 B 直接跑 Anchor Frame。
- Esc／取消、Layout 頁、找不到剖面圖層、兩個框完整同名，都不寫入。
- 來源剖面圖層鎖定狀態會還原。
- 不進 Nexus。

### Duplicate Layout

- 跑 `LF_Duplicate_Layout`。
- 加高可捲動清單可複選來源 Layout（Ctrl／Shift 反白；不用 GridView），**彈窗**輸入一份份數（1～100）套用到所有選頁。
- 以 Rhino API 複製整頁（含 Detail、圖框、Tag），**不改系統剪貼簿**。
- 新頁名保留三欄，圖名加 `_CopyN`，不加 `**`／`//`。
- 新頁發新的 `sheet_id`／`drawing_id`／`tag_id`／`catalog_id`（含 Layout ID 登錄過的自訂圖框）。
- 除 `TAG_DW` 外，綁定會清掉；手填欄（備註、Detail 編號、立面方向）寫一個空白以留下 key；自動欄改 `?`、整顆塗紅（斷連樣式），**不改 lock／畫面上的 `x`**。
- `TAG_DW` 編號／寬／高保留。
- 圖框比例保留，圖號／圖名先清（之後跑 Layout ID）。
- Esc／取消、沒有 Layout、任一選頁沒物件，都不寫入。
- 失敗會刪掉已建的半成品頁。
- 再跑可再複製。
- 不進 Nexus。

### Sync Worksession

- 跑 `LF_Sync_Worksession`。
- 須先存檔。
- 第一次**彈窗**「已開始監看」並監看目前檔案同資料夾的 `.3dm`（略過 `~`／`tmp` 暫存名），偵測到變動後，等附加的檔案都寫完，再於 Rhino idle 時執行 Worksession Refresh。
- 只 Refresh，不 Attach／Detach、不改 `.rws`。
- 失敗延遲再試，不拆上一份參照。更新後若有參照檔不見，會列出檔名並請你重新附加。
- 再跑一次**彈窗**停止。
- 另存到別的資料夾後再跑會改監看新位置。
- 未存檔說明並停止。
- 不進 Nexus。

### Document 與 Language

- 跑 `LF_Document`（裝成套件後為 `LFDocument`）。
- 開啟 `https://github.com/ChihyuTsai-Oli/LoopFlow/blob/main/docs/README.md`（文件入口，不是專案首頁），頁內再連繁中／英文說明。
- 不改模型。
- Rhino 不猜語系。
- 打不開只說明。
- 舊名 `LF_Help` 不登錄。
- 不進 Nexus。
- 右鍵／`LFLanguage` 改這台電腦的介面語系，並把目前檔案的物件欄名換成同一種語言（內容不變）；不另加語言按鈕。
- 第一次跑任一產品指令會問一次。

## Nexus 選單（開案檢查通過才出現）

```text
1  開案檢查
2  從字典同步 Type Layers
3  登記高程框（封閉曲線）
4  登記空間框（封閉曲線，須在高程框內）
5  寫入模型 Metadata
6  檢核模型 Metadata（不寫入）
```

- 選項 4 可登記共邊的空間。整圈須在高程框內，同樓層不可與先前登記的空間重疊。移框後請用選項 6 重查。
- 選項 5 遇到身分衝突時會選取並列出物件。確認才會換號，選「否」會跳過衝突物件。換號後請核對 Grab／Laser Tag，再用選項 6 檢查。
- 物件跨同名空間時，點選編號預覽空間框。確定後記住該框，取消不代選。
- 選項 5、6 的摘要有 EXT 時，會提示先跑選單 3、4 登記空間，這些物件保持選取。

匯出 Type Layers 為字典與發布串接資料已離開選單，改用上表的獨立指令。

## 開發入口巨集

```text
LF_Open_Dictionary
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Open_Dictionary.py"

LF_Open_Dictionary_Export
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Open_Dictionary_Export.py"

LF_Nexus
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Nexus.py"

LF_Export_Type_Layers
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Export_Type_Layers.py"

LF_Publish_Exchange
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Publish_Exchange.py"

LF_Data_Viewer
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Data_Viewer.py"

LF_Tagger_Grab
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Tagger_Grab.py"

LF_Tagger_Laser
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Tagger_Laser.py"

LF_Tagger_Index
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Tagger_Index.py"

LF_Tagger_Layout_ID
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Tagger_Layout_ID.py"

LF_Anchor_Frame
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Anchor_Frame.py"

LF_Anchor_Update
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Anchor_Update.py"

LF_Catalog
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Catalog.py"

LF_Infuser_Part
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Infuser_Part.py"

LF_Infuser_All
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Infuser_All.py"

LF_TAG-O
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_TAG-O.py"

LF_Extract_CP
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Extract_CP.py"

LF_Duplicate_Layout
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Duplicate_Layout.py"

LF_Sync_Worksession
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Sync_Worksession.py"

LF_Document
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Document.py"

LF_Language
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Language.py"

LF_D08_Migrate_Display_Keys
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_D08_Migrate_Display_Keys.py"

LF_G01_Check_Sample
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_G01_Check_Sample.py"
```

## 開發按鈕配置

| 按鈕 | 左鍵 | 右鍵 |
|---|---|---|
| 字典 | `LF_Open_Dictionary`（開啟原字典） | `LF_Open_Dictionary_Export`（開啟匯出字典） |
| Nexus | `LF_Nexus`（6 項選單） | — |
| 匯出字典 | `LF_Export_Type_Layers` | — |
| 發布 | `LF_Publish_Exchange` | — |
| 檢視 | `LF_Data_Viewer` | — |
| Grab | `LF_Tagger_Grab` | — |
| Laser | `LF_Tagger_Laser` | — |
| Index | `LF_Tagger_Index` | — |
| Layout ID | `LF_Tagger_Layout_ID` | — |
| 註冊 View | `LF_Anchor_Frame` | — |
| Anchor Update | `LF_Anchor_Update` | — |
| 圖目錄 | `LF_Catalog` | — |
| Infuser Part | `LF_Infuser_Part` | — |
| Infuser All | `LF_Infuser_All` | — |
| TAG-O | `LF_TAG-O` | — |
| Extract | `LF_Extract_CP` | — |
| Duplicate Layout | `LF_Duplicate_Layout` | — |
| Sync Worksession | `LF_Sync_Worksession` | — |
| Document | `LF_Document`（開啟文件入口） | `LF_Language`（正體中文／English） |

## 開發輔助（非產品指令，不進正式工具列、不進安裝包）

- `LF_D08_Migrate_Display_Keys` 全檔把圖塊舊顯示欄抄到 `lf_*` 後刪舊名字。
- 鎖定欄若寫 `x`／`X` 會抄到 `lf_00_lock_state` 後刪舊名字；提示文字只刪不抄。
- 圖塊公式改完後跑一次即可，不必逐張刪 UserText。
- `LF_G01_Check_Sample` 只讀檢查目前 `.3dm` 是否為乾淨 2.0 範例（1.x 殘欄、文件環境設定、Dictionary／schema）；**不寫入**、不做 1.x 升級。
- 要上傳範例前在**副本**上跑。
- `LF_Test_Random_M3D_Layers` 把**目前選取**的物件隨機分到專案 M3D 底下的末端類型子圖層，不會分到上層或 `_Data`，略過 `DNA_REF_` 與空間／樓層框。

```text
LF_Test_Random_M3D_Layers
_-ScriptEditor _Run "E:\_GitHub\LoopFlow\v2\src\entrypoints\LF_Test_Random_M3D_Layers.py"
```

## Rhino 內建 Section 巨集（不是 Python 入口）

```text
! _ClippingSections
! _ClippingDrawings
! _ClearClippingSections
! _EditClippingDrawings
! _UpdateClippingDrawings
```
