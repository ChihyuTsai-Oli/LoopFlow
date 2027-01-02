# LoopFlow 2 指令逐項說明

這份說明幫你快速了解每個指令的用途。整體出圖流程見 [使用說明總覽](./USER_GUIDE_TW.md)；字典欄位見 [Excel 字典使用說明](./Dictionary_GUIDE_TW.md)；Tag 畫面欄位見 [Tag Block 說明](./TAG_BLOCKS_TW.md)。

開始前先儲存 Rhino `.3dm`。指令名稱可直接輸入 Rhino 命令列。

![LoopFlow 2 指令對照](./images/guide/LoopFlow_v2_command.webp)

## 字典與模型

<a id="01-開啟正式字典"></a>
### `LFOpenDictionary`　開啟正式字典

開啟專案使用的 Excel 字典，查看或修改圖層與類型資料。這份字典是模型同步的資料來源。

<a id="02-開啟匯出字典"></a>
### `LFOpenDictExport`　開啟匯出字典

開啟從目前模型匯出的字典，方便和正式字典比對。這份檔案供核對，不是正式字典。

<a id="03-匯出字典"></a>
### `LFExportTypeLayers`　匯出圖層資料

將目前 Rhino 圖層資料匯出成 Excel，找出模型與正式字典的差異。核對後，可手動修改正式字典。

<a id="04-nexus開案主控台"></a>
### `LFNexus`　開案主控台

把字典資料帶入 Rhino 模型，並建立出圖所需的樓層、空間與物件資料。主控台有六個項目：

1. 開案檢查
2. 從字典同步 Type Layers
3. 登記高程框
4. 登記空間框
5. <a id="5-寫入模型-metadata"></a>寫入模型資料
6. 檢核模型資料

通常先登記高程框與空間框，再寫入、檢核物件資料。檢核只檢查，不修改模型。

身分不明時，選項 5 會列出物件。選「否」可跳過這些物件，其他物件照常寫入。確認換號後請檢查原有 Grab／Laser Tag，再用選項 6 檢核。仍有衝突時不能發布。

切割或重建物件後，原本的身分可能接不上：跑選項 5，依提示確認給新身分，再把原本綁在這些物件上的 Tag 重新綁定，跑選項 6 檢核後發布。不要手動修改物件的 `_07_UUID`。

物件斜放時，依實際輪廓判斷在哪個空間；真的跨在兩個空間才會請你選。同名空間會加上編號，點選可預覽對應的框。選項 5、6 若有物件不在已登記的空間內（EXT），摘要會提示先跑選項 3、4 登記，這些物件會保持選取。

### `LFPublishExchange`　發布串接資料

將已檢核的模型資料發布給 2D 圖面使用。模型資料更新後，再執行發布，圖面的 Tag 才能讀到新資料。

一個專案只由一份 3D 主模型發布，不要在純出圖檔發布。要換主模型或交給別人時，用原主模型「另存新檔」再發布；複製貼上到新檔會換掉物件編號，原有資料接不上。

## 剖面與圖面

### Rhino Section／Clipping　產生剖面

這是 Rhino 內建工具，用來產生平面、立面或剖面圖。LoopFlow 從產生後的圖面開始接手。

### `LFAnchorFrame`　登記 View

替 2D 剖面建立與 3D 模型的對應，讓 Laser Tag 能從圖面位置找到模型來源。首次登記、換剖切位置、旋轉或鏡射時，請執行 Anchor Frame。重跑時會依剖切面編號沿用原框。

### `LFAnchorUpdate`　更新 View

3D 尺寸改變時，先重出 2D 剖面，再執行 Anchor Update。外框沿用登記時設定的距離；舊框推算不出距離時改用 50，並列出框名。無法分辨原圖或擷取稿時會列出框名並略過，請在目標圖重跑 Anchor Frame。

2D 檔請保持附加 3D 檔。卸下 3D 時，Rhino 會自動清空剖面線稿；Anchor Update 遇到空剖面會停止並列出名稱。重新附加 3D，選取剖切面執行 `UpdateClippingDrawings` 即可恢復。

### `LFExtractCP`　擷取線稿

把 Rhino 剖面複製成可獨立編輯的線稿，方便製作另一份圖面，並保留原始剖面。剖面裡的文字點（Text Dot）會放在 `LoopFlow_Extract::Text` 圖層。

重跑時預設「新增」。選「取代」只會換掉你選定的那一份舊稿，新稿全部複製成功後才刪除舊稿；手動修改過的舊稿不能取代。

## Layout 與圖目錄

<a id="a4-複製-layout"></a>
### `LFDuplicateLayout`　複製 Layout

一次複製一張或多張 Layout，方便建立相同版型的新圖頁。複製後可重新編號並綁定 Tag。

<a id="07-圖號命名"></a>
### `LFTaggerLayoutID`　編排圖號與圖名

依 Layout 頁名中的規則編排圖號、圖名，並建立其他出圖工具會使用的圖頁資料。增刪或調整頁面順序後可再執行。

### `LFCatalog`　建立圖目錄

從已編排的 Layout 產生圖號與圖名清單，放到圖目錄頁；也可輸出文字清單。改過頁名裡的圖號或圖名後，請先執行 `LFTaggerLayoutID`。

有多份圖目錄時，先依頁名與目錄編號選一份。指定定位點、生成、匯出與清除只影響選定的目錄。同一份目錄可以跨頁。要換另一份，請重開指令。

## Tag 資料

<a id="09-雷射投影"></a>
### `LFTaggerLaser`　從圖面位置綁定

在圖面上點選位置，尋找對應的 3D 模型物件，並把來源綁定到 Tag。適合已登記 View 的剖面圖。`00_STR` 結構層的物件不作為 Tag 來源。點在門窗開口上時，會找開口後方的物件。

<a id="10-直接抓取"></a>
### `LFTaggerGrab`　直接選來源綁定

直接點選物件、剖面線或家具圖塊，將來源綁定到 Tag。`00_STR` 結構層的物件不作為 Tag 來源。家具只支援目前出圖檔內的圖塊。來源不明或來自連結檔時會保留原綁定。

<a id="11-對應視圖"></a>
### `LFTaggerIndex`　綁定索引 View

將剖面或立面索引 Tag 綁定到指定 Detail，讓索引指向對應圖面。

Laser、Grab、Index 是不同的綁定方式，依 Tag 與來源選用。

<a id="1213-注入資料"></a>
### `LFInfuserPart`　更新目前頁面的 Tag

將已發布的模型資料與圖頁資料填入目前 Layout 的 Tag 顯示欄。

### `LFInfuserAll`　更新全部頁面的 Tag

一次更新整份檔案中各 Layout 的 Tag 顯示欄。與 Part 功能相同，處理範圍不同。

<a id="14-健康檢查tag-o"></a>
### `LFTagO`　檢查 Tag 狀態

用顏色標出已綁定 Tag 的正常、過期或斷連狀態，方便檢查圖面。這個指令只檢查與上色，不會自動修復。

## 輔助工具

### `LFSyncWorksession`　同步參考模型

監看同資料夾中的工作檔變更，並更新 Worksession 參考，讓圖面看到較新的模型。3D 檔存完後才會更新；若參照檔不見，請依提示重新附加。再次執行可停止監看。

### `LFDataViewer`　查看物件資料

點選物件，查看它目前的 ID、空間、高程等資料；不修改物件。

### `LFDocument`　開啟使用文件

開啟 LoopFlow 的公開文件入口與官方範本資料夾。

### `LFLanguage`　切換介面語言

切換 LoopFlow 指令介面的 English／正體中文。目前檔案的物件欄位名稱會換成同一種語言，內容不變；完成後請存檔。其他檔案打開後再執行一次即可。切換成英文前，共用檔案的電腦都要先更新到 2.5.0 以上；更早的版本讀不到英文欄位名稱。也可在工具列的 Document 按鈕按右鍵開啟。

## 由 AI 操作

AI 不會按這些按鈕，而是依隨附的 AI 操作說明執行同樣的功能。AI 用 MCP 的命令列執行任一 `LF` 指令時，不會開視窗，只會取得這份說明；你自己執行時不受影響。也可以直接問 AI 這頁的指令怎麼用。連線方式與提示句見 [與 AI 協作](../README_zh-TW.md#可與-ai-協作)。

| 分類 | 指令 |
|---|---|
| AI 可直接執行，不改模型與圖面 | 回答問題與教學、`LFNexus` 的開案檢查與檢核、`LFDataViewer` |
| AI 要先說明並取得你的同意 | 其餘指令。`LFPublishExchange`、`LFNexus` 的寫入、`LFTaggerLayoutID`、`LFExtractCP` 的取代、`LFCatalog` 的生成與清除，執行前還會列出內容再確認一次 |
| 由你自己做 | 用 Rhino 產生剖面、建立 Layout、擺放 Tag 圖塊、修改 Excel 字典 |

---

[LoopFlow 導覽](./README.md) · [使用說明總覽](./USER_GUIDE_TW.md) · [Excel 字典使用說明](./Dictionary_GUIDE_TW.md) · 指令逐項說明 · [Tag Block 說明](./TAG_BLOCKS_TW.md) · [與 AI 協作](../README_zh-TW.md#可與-ai-協作) · [教學影片](https://www.youtube.com/@Chihyu-Oli/playlists)
