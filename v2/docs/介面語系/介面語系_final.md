# LoopFlow 2.0 — 介面語系（英文定稿）

Claude 與 Codex 各自翻譯並互相校對後的整合定稿，來源為 `2_claude/介面語系_EN.md` 與 `2_codex/介面語系.md`。繁中欄未動。

定稿採用的一致規則：
- 原表已核可的英文欄（60 列）逐字保留，不因語感重寫。
- 取消一律拼 `cancelled`（雙 L），與已核可欄位一致。
- 句中的程式識別字（`type_id`、`schema_version` 等）不加反引號，避免反引號被當成介面文字顯示出來。
- 引號後的句號放在引號外（`"%s".`），避免句號被誤讀成名稱的一部分。
- 標點跟著繁中：繁中沒有句號的短語，英文也不加句號。
- 術語固定：定位點 anchors、圖目錄 drawing index、斷連 Disconnected、高程框／樓層框 level boundary、正式 Registry primary Registry。
- 按鈕與選單標籤用句首大寫（Select all），資料欄位標籤用標題大寫（Elevation Basis），且與物件欄名同字。

這份是給人核對用的句子表，**不是程式執行時會讀的語系檔**。程式目前仍顯示繁中；記住語系選擇後，畫面要等句子接上這份表才會真的切換。

抽出去的：彈窗、按鈕、清單標題、成功／失敗說明、選單給人看的字。
留在程式裡的：註解、指令 ID、JSON／machine key、網址與檔名。物件欄名的中英對照放在 `foundation/usertext.py`，會跟著介面語言切換。

English 欄是定稿，可直接改這份檔。`%s` 是程式填入的數字或名稱，翻譯時請保留。

## 語系切換（本批畫面）

| id | 繁中 | English |
|---|---|---|
| locale.title | LoopFlow | LoopFlow |
| locale.choose | 選擇介面語言 / Choose interface language | Choose interface language / 選擇介面語言 |
| locale.zh | 正體中文 | Traditional Chinese |
| locale.en | English | English |
| locale.hint | Document 按鈕右鍵切換語言介面 (LFLanguage) / Right-click Document to switch the UI (LFLanguage) | Right-click Document to switch the UI (LFLanguage) / Document 按鈕右鍵切換語言介面 (LFLanguage) |
| locale.saved.zh | 介面語言已設為正體中文。 | Interface language set to Traditional Chinese. |
| locale.saved.en | 介面語言已設為 English。 | Interface language set to English. |
| locale.cancelled.first | 已取消選擇語系。尚未記住，下次仍會詢問。 | Language choice cancelled. Nothing was saved; you will be asked again next time. |
| locale.cancelled.switch | 已取消切換語系。 | Language switch cancelled. |

## Dictionary 顯示欄名

官方範本：`v2/docs/字典/LoopFlow_Dictionary_tw.xlsx`、`LoopFlow_Dictionary_en.xlsx`。鍵本身不翻譯。下表是句子表對照；載入器認整列繁中或整列英文 15 欄。

| id | 繁中（現況標題） | English（預定顯示） |
|---|---|---|
| dict.col.layer | __Rhino Layer | Rhino Layer |
| dict.col.space | _01_空間名稱 | _01_Space Name |
| dict.col.construction | _02_建構狀態 | _02_Construction |
| dict.col.type_id | _03_ID編號 | _03_Type ID |
| dict.col.type_name | _04_ID名稱 | _04_Type Name |
| dict.col.elev_basis | _05_高程基準 | _05_Elevation Basis |
| dict.col.elev_calc | _06_高程計算 | _06_Elevation Value |
| dict.col.uuid | _07_UUID | _07_UUID |
| dict.col.remarks | _08_備註 | _08_Remarks |
| dict.col.w | Q_01_寬度W | Q_01_Width W |
| dict.col.d | Q_02_深度D | Q_02_Depth D |
| dict.col.h | Q_03_高度H | Q_03_Height H |
| dict.col.unit | Q_04_單位 | Q_04_Unit |
| dict.col.rule | Q_05_計量規則 | Q_05_Measurement Rule |
| dict.col.qty | Q_06_實作數量 | Q_06_Quantity |

## 指令轉交

| id | 繁中 | English |
|---|---|---|
| `dispatch.001` | 警告：%s | Warning: %s |
| `dispatch.002` | 未知指令：%s。請回報。 | Unknown command: %s. Report this issue. |

## Catalog（圖目錄）

| id | 繁中 | English |
|---|---|---|
| `catalog.001` | 目錄定位點是持久控制物件，建立目錄後請勿刪除；移動目錄時請連同定位點一起移動。 | Drawing-index anchors are persistent control objects. Do not delete them after creating the drawing index. If you move the index, move its anchors with it. |
| `catalog.002` | 圖名, 圖號 | Drawing name, drawing no. |
| `catalog.003` | 已讀取定位點。 | Anchors loaded. |
| `catalog.004` | 定位點已配對。 | Anchors paired. |
| `catalog.005` | 已匯出圖目錄 TXT。 | Drawing-index TXT exported. |
| `catalog.006` | 匯出圖目錄 TXT | Export drawing-index TXT |
| `catalog.007` | 已關閉圖目錄面板。 | Closed the drawing-index panel. |
| `catalog.008` | 文件尚未寫入 schema。請先執行 LFDocument。 | This document has no schema. Run LFDocument first. |
| `catalog.009` | 已載入 Tag templates | Tag templates loaded. |
| `catalog.010` | 這份圖目錄缺少圖號或圖名定位點。請先補選缺少的點。 | This drawing index lacks number or name anchors. Select the missing anchors first. |
| `catalog.011` | 檔案中有多份圖目錄。請重開圖目錄並選定一份。 | This file has multiple drawing indexes. Reopen the drawing index panel and choose one. |
| `catalog.012` | 圖目錄編號無效。請回報。 | The drawing index ID is invalid. Please report this issue. |
| `catalog.013` | 已取消選取定位點，未寫入。 | Anchor selection cancelled. No changes were made. |
| `catalog.014` | 這份圖目錄沒有定位點。請先選取定位點。 | This drawing index has no anchors. Select anchors first. |
| `catalog.015` | 已取消清除定位點，未寫入。 | Clear operation cancelled. No changes were made. |
| `catalog.016` | 有頁面的圖號與圖名點數不同。請逐頁補齊定位點。 | Number and name anchor counts differ on a page. Complete each pair on every page. |
| `catalog.017` | 圖號與圖名點不在同一列。請對齊後再試。 | Number and name anchors are on different rows. Align them and try again. |
| `catalog.018` | 已建立圖目錄，寫入 %s 個文字。 | Drawing index created with %s text items. |
| `catalog.019` | 已更新圖目錄文字 %s 個。 | Updated %s drawing-index text items. |
| `catalog.020` | 圖號與圖名對應到不同圖頁。請重新生成後再匯出。 | Number and name anchors refer to different sheets. Regenerate the index before exporting. |
| `catalog.021` | Sheet metadata 已過期，請先執行 Layout ID，已停止，不匯出。 | Sheet metadata is out of date. Run Layout ID first. Export stopped. |
| `catalog.022` | Rhino 檔尚未儲存，請選擇圖目錄 TXT 的儲存位置。 | The Rhino file has not been saved yet. Choose where to save the drawing-index TXT. |
| `catalog.023` | 圖目錄核對清單 | Drawing-index review list |
| `catalog.024` | 沒有可列入目錄的 Layout。請先執行 Layout ID。 | There are no Layouts to include in the drawing index. Run Layout ID first. |
| `catalog.025` | LF_Catalog 圖目錄 | LF_Catalog drawing index |
| `catalog.026` | （空位） | (empty) |
| `catalog.027` | 圖號定位點無效。請選取 Layout 上的獨立點。 | Invalid drawing number anchor. Select a standalone point on a Layout. |
| `catalog.028` | 圖名定位點無效。請選取 Layout 上的獨立點。 | Invalid drawing name anchor. Select a standalone point on a Layout. |
| `catalog.029` | 無法辨識目錄欄位 %s。請回報。 | Unknown drawing index field %s. Please report this issue. |
| `catalog.030` | 選到了其他圖目錄的定位點。請只選這份目錄的點或未指定的點。 | Some anchors belong to another drawing index. Select only anchors from this index or unassigned points. |
| `catalog.031` | 已歸位 %s 個%s定位點。 | Restored %s %s anchors to their original positions. |
| `catalog.032` | 要清除圖目錄 %s 的定位點資料、還原圖層並刪除這份目錄的文字嗎？ | Clear the anchors for drawing index %s, restore their layers and delete its generated text? |
| `catalog.033` | 清除定位點 | Clear anchors |
| `catalog.034` | 已還原 %s 個定位點，刪除 %s 個目錄文字。 | Restored %s anchors and deleted %s drawing-index text items. |
| `catalog.035` | 定位點無法配對。請逐頁核對圖號與圖名點。 | The anchors could not be paired. Check number and name anchors on each page. |
| `catalog.036` | 尚未選取圖頁。請先選取 Layout。 | No sheets selected. Select Layouts first. |
| `catalog.037` | 圖頁多於可用的定位點。請補足定位點或減少圖頁。 | There are more sheets than anchor pairs. Add anchors or select fewer sheets. |
| `catalog.038` | Sheet metadata 已過期，請先執行 Layout ID，已停止，不寫入。 | Sheet metadata is out of date. Run Layout ID first. Operation stopped; no changes were made. |
| `catalog.039` | 已取消圖目錄寫入。 | Drawing-index update cancelled. |
| `catalog.040` | 略過 %s 列。 | Skipped %s rows. |
| `catalog.041` | 圖號與圖名對應到不同圖頁。請重新生成圖目錄。 | Number and name anchors refer to different sheets. Regenerate the drawing index. |
| `catalog.042` | 無法開啟圖目錄面板。請回報。 | The drawing index panel could not open. Please report this issue. |
| `catalog.043` | 圖號定位點 %s　圖名定位點 %s　已選 Layout %s | Drawing-number anchors: %s　Drawing-name anchors: %s　Selected Layouts: %s |
| `catalog.044` | 選取圖號定位點（獨立 Point，Esc 取消） | Select drawing-number anchors (standalone Points; Esc to cancel) |
| `catalog.045` | 選取圖名定位點（獨立 Point，Esc 取消） | Select drawing-name anchors (standalone Points; Esc to cancel) |
| `catalog.046` | 選到了圖塊或其子物件。請改選獨立點。 | A block or sub-object was selected. Select standalone points instead. |
| `catalog.047` | 選到的物件不是獨立點。請改選獨立點。 | The selection contains other objects. Select standalone points only. |
| `catalog.048` | 無法綁定圖頁。請回報。 | Could not bind the sheet. Please report this issue. |
| `catalog.049` | 選取圖號定位點 | Select drawing-number anchors |
| `catalog.050` | 選取圖名定位點 | Select drawing-name anchors |
| `catalog.051` | 選取 Layout | Select Layout |
| `catalog.052` | 生成 圖號/圖名 | Generate number/name |
| `catalog.053` | 清除定位點並還原圖層 | Clear anchors and restore layers |
| `catalog.054` | 匯出 TXT | Export TXT |
| `catalog.055` | 圖號 | Drawing no. |
| `catalog.056` | 圖名 | Drawing name |
| `catalog.057` | 選取圖目錄（頁名與目錄編號） | Select a drawing index (page names and index ID) |
| `catalog.058` | 已取消選取圖目錄。 | Drawing index selection cancelled. |

## Dictionary／開字典／匯出

| id | 繁中 | English |
|---|---|---|
| `dictionary.001` | Dictionary 含有禁止的 _CB.* 欄。請依範本修正字典後重新載入。 | The Dictionary contains a prohibited _CB.* column. Correct the Dictionary using the template and reload it. |
| `dictionary.002` | Dictionary 欄名與 schema 1 不符。請依範本修正字典後重新載入。 | The Dictionary columns do not match schema 1. Correct the Dictionary using the template and reload it. |
| `dictionary.003` | 已載入 Dictionary，%s 筆 Type。 | Dictionary loaded with %s Types. |
| `dictionary.004` | Dictionary 應為 15 欄，實際為 %s 欄。請依範本修正字典後重新載入。 | The Dictionary must have 15 columns; %s were found. Correct the Dictionary using the template and reload it. |
| `dictionary.005` | 未知 Dictionary 版本標題：%s。請依範本修正字典後重新載入。 | Unknown Dictionary version header: %s. Correct the Dictionary using the template and reload it. |
| `dictionary.006` | Dictionary 驗證失敗 %s 項。請修正列出的問題後重新載入。 | Dictionary validation failed with %s issues. Fix the listed issues and reload the Dictionary. |
| `dictionary.007` | 已載入 Dictionary，%s 筆 Type，%s 則警告。 | Dictionary loaded with %s Types and %s warnings. |
| `dictionary.008` | 找不到 Dictionary 檔案 %s。請把它放回 .3dm 所在的資料夾，或改用該資料夾內的其他 .xlsx。不建立檔案。 | Dictionary file %s was not found. Put it back in the same folder as the .3dm file, or choose another .xlsx file in that folder. No file was created. |
| `dictionary.009` | (空白) | (blank) |
| `dictionary.010` | 第 %s 列計量規則未定義，quantity 將為空。 | The measurement rule is not defined on row %s. Quantity will be left blank. |
| `dictionary.011` | 第 %s 列計算欄 %s 應留白，已忽略。 | On row %s, calculation field %s should be blank and was ignored. |
| `dictionary.012` | 第 %s 列缺少 layer_path。 | Row %s is missing layer_path. |
| `dictionary.013` | 第 %s 列：%s | Row %s: %s |
| `dictionary.014` | 第 %s 列 type_id 與第 %s 列重複：%s | Row %s has a type_id that duplicates row %s: %s |
| `dictionary.015` | 第 %s 列 layer_path 與第 %s 列重複。 | Row %s has a layer_path that duplicates row %s. |
| `dictionary.016` | 第 %s 列高程基準不合法：%s | Row %s has an invalid elevation basis: %s |
| `dictionary.017` | 第 %s 列單位／計量規則量綱不符或未知：%s／%s | The unit and measurement rule on row %s have incompatible or unknown dimensions: %s / %s |
| `dictionary.018` | 第 %s 列缺少 type_display_name。 | Row %s is missing type_display_name. |
| `dictionary.019` | 這份檔案還沒指定 Dictionary，找不到要開的檔。請先存檔，再用 Nexus 選單 2 指定與 .3dm 同資料夾的 .xlsx。 | No Dictionary has been assigned to this file. Save the file first, then use Nexus menu 2 to choose an .xlsx file from the same folder as the .3dm file. |
| `dictionary.020` | 找不到 Dictionary 檔案 %s。請把字典移回 .3dm 所在的資料夾，或用 Nexus 選單 2 重新指定同資料夾內的 .xlsx。 | Dictionary file %s was not found. Put it back in the same folder as the .3dm file, or use Nexus menu 2 to choose another .xlsx file in that folder. |
| `dictionary.021` | 找不到匯出檔 %s。請先執行 LF_Export_Type_Layers。 | Export file %s was not found. Run LF_Export_Type_Layers first. |
| `dictionary.022` | 已找到 %s | Found %s. |
| `dictionary.023` | 已開啟匯出字典 %s。 | Opened exported Dictionary %s. |
| `dictionary.024` | 已開啟原字典 %s。 | Opened source Dictionary %s. |
| `dictionary.025` | 未知的字典檔種類：%s。請回報。 | Unknown Dictionary file type: %s. Report this issue. |
| `dictionary.026` | 無法開啟 %s：%s。請確認檔案位置與內容後重試。 | Could not open %s: %s. Check the file location and contents and retry. |
| `dictionary.027` | 缺少 type_id。請依字典範本修正 Type 資料。 | Missing type_id. Correct the Type data using the Dictionary template. |
| `dictionary.028` | 未知 type_category，無法拆分 type_id：%s。請依字典範本修正 Type 資料。 | Unknown type_category; cannot split type_id: %s. Correct the Type data using the Dictionary template. |
| `dictionary.029` | 已拆分 type_id | type_id split successfully. |
| `dictionary.030` | type_id 缺少序號：%s。請依字典範本修正 Type 資料。 | type_id is missing a sequence number: %s. Correct the Type data using the Dictionary template. |
| `dictionary.031` | 此檔只供核對，不能當正式字典開啟，也不可覆寫 %s。藍字 added_in_rhino 合併時必須給新的 _03_ID編號，不可沿用舊圖層編號。 | This file is for review only. It cannot be opened as the project Dictionary or overwrite %s. When merging blue added_in_rhino entries, assign each one a new _03_Type ID; do not reuse an old layer number. |
| `dictionary.032` | layer 已同步，可存檔。Scan／Apply／發布尚未實作。 | Layers are in sync and the file can be saved. Scan, Apply, and Publish are not implemented yet. |
| `dictionary.033` | Type layer 同步完成（%s）：新建 %s、保留 %s。 | Type Layer sync complete (%s): %s created, %s retained. |
| `dictionary.034` | 找不到字典 %s。請把字典移回 .3dm 所在的資料夾（字典可以改名），接著在開啟的視窗選這份專案要用的 .xlsx。 | Dictionary %s was not found. Put it back in the same folder as the .3dm file (the Dictionary may be renamed), then choose the .xlsx file for this project in the window that opens. |
| `dictionary.035` | 已匯出 layer 差異，未改正式 Dictionary。 | Layer differences exported. The project Dictionary was not changed. |
| `dictionary.036` | 使用者取消 Type layer 同步。 | Type Layer sync cancelled. |
| `dictionary.037` | 反向匯出不得覆寫正式 Dictionary。請改用其他匯出檔名。 | A reverse export cannot overwrite the project Dictionary. Choose another export filename. |
| `dictionary.038` | 匯出目錄不存在，不建立。請先建立輸出資料夾。 | The export folder does not exist and will not be created. Create the output folder first. |
| `dictionary.039` | 已在 .3dm 同資料夾匯出 %s，未改正式 Dictionary。 | Exported %s to the same folder as the .3dm file. The project Dictionary was not changed. |
| `dictionary.040` | Type layer 同步失敗，已還原本次新增圖層與參考線。請回報。 | Type Layer sync failed. Layers and reference lines created during this run were removed. Report this issue. |
| `dictionary.041` | 已排除 %s 個 20_DW 子圖層，不建 Type。 | Excluded %s sublayers under 20_DW; no Types were created for them. |
| `dictionary.042` | 專案名稱空白或含無效字元。請重新輸入專案名稱。 | The project name is blank or invalid. Enter a valid project name. |
| `dictionary.043` | 匯出 Type Layers 不得覆寫正式 Dictionary。請改用其他匯出檔名。 | Export Type Layers cannot overwrite the project Dictionary. Choose another export filename. |
| `dictionary.044` | 使用者取消輸入專案名稱。 | Project-name entry cancelled. |
| `dictionary.045` | 使用者取消選擇 Dictionary。 | Dictionary selection cancelled. |
| `dictionary.046` | 字典 %s 無法讀取：%s 請選擇要使用的字典檔。 | The Dictionary %s could not be read: %s Choose the Dictionary file to use. |
| `dictionary.047` | 設定沒有變動。請修正字典，或在 Nexus 選單 2 改選其他字典。 | Settings were not changed. Fix the Dictionary, or choose another one in Nexus menu 2. |
| `dictionary.048` | 圖層已同步，但設定未存入：%s 請再跑一次 Nexus 選單 2。 | Layers were synced, but settings were not saved: %s Run Nexus menu 2 again. |
| `dictionary.049` | 已為 %s 個既有圖層補上 Type ID。 | Added the missing Type ID to %s existing layers. |

## Document／語系

| id | 繁中 | English |
|---|---|---|
| `document.001` | 正體中文 | Traditional Chinese |
| `document.002` | 介面語言已設為正體中文。 | Interface language set to Traditional Chinese. |
| `document.003` | 介面語言已設為 English。 | Interface language set to English. |
| `document.004` | 已取消選擇語系。尚未記住，下次仍會詢問。 | Language choice cancelled. Nothing was saved; you will be asked again next time. |
| `document.005` | 已取消切換語系。 | Language switch cancelled. |
| `document.006` | 找不到語系選單介面。請回報。 | Language menu is not available. Report this issue. |
| `document.007` | 已開啟 LoopFlow 使用說明。 | Opened the LoopFlow documentation. |
| `document.008` | 無法開啟 LoopFlow 文件頁。 / %s。請確認網路連線後重試。 | Could not open the LoopFlow documentation page. / %s. Check the network connection and retry. |
| `document.009` | 已開啟 LoopFlow 使用說明與文件\LoopFlow 範本資料夾。 | Opened the LoopFlow documentation and the Documents\LoopFlow templates folder. |
| `document.010` | 無法開啟文件\LoopFlow 範本資料夾。 / %s。請確認範本資料夾位置。 | Could not open the Documents\LoopFlow templates folder. / %s. Check the template folder location. |
| `document.011` | 這份檔案有 %s 個物件的欄位名稱已改為目前語言，內容沒有變動。請記得存檔。 | Field names on %s objects in this file now match the interface language. Their values were not changed. Remember to save the file. |
| `document.012` | %s 個物件的同一欄位同時有中文與英文名稱，內容也不同，已保留原樣並選取。請在物件屬性刪除不要的那一欄，再執行一次 LFLanguage。 | %s objects have both the Chinese and English names for the same field, with different values. They were left unchanged and are now selected. Delete the field you do not want in the object properties, then run LFLanguage again. |
| `document.013` | %s 個物件的欄位名稱沒有改成功，原有內容仍可使用。請確認物件沒有被鎖定，再執行一次 LFLanguage。 | Field names on %s objects could not be changed. Their existing data still works. Make sure the objects are not locked, then run LFLanguage again. |

## Extract CP

| id | 繁中 | English |
|---|---|---|
| `extract_cp.001` | 沒有對到 View。 | No matching View was found. |
| `extract_cp.002` | 勾選要抽出的剖面圖層（可複選）： | Select the section layers to extract (multiple selection allowed): |
| `extract_cp.003` | 抽出可編輯線稿 | Extract editable linework |
| `extract_cp.004` | 辨識前次產出 | Previous output detected |
| `extract_cp.005` | 已抽出可編輯線稿。 | Editable linework extracted. |
| `extract_cp.006` | 沒有根圖層名。 | Missing root layer name. |
| `extract_cp.007` | 已對到 View。 | Matching View found. |
| `extract_cp.008` | 已抽出「%s」%s 個物件。 | Extracted "%s": %s objects. |
| `extract_cp.009` | 抽出完成：複製 %s 個物件。 | Extraction complete: %s objects copied. |
| `extract_cp.010` | 「%s」已有前次抽出。請選新增、取代或略過。 | A previous extraction exists for "%s". Choose Add New, Replace, or Skip. |
| `extract_cp.011` | 複製 %s 個物件到 %s。 | Copied %s objects to %s. |
| `extract_cp.012` | 來源索引：唯一 %s、無法辨識 %s、多來源 %s。 | Source index: %s unique, %s unidentified, %s with multiple sources. |
| `extract_cp.013` | 索引不完整仍已產出，不阻擋。 | Output was created despite an incomplete index. |
| `extract_cp.014` | 沒有 Rhino session。請在 Rhino 開啟專案後重試。 | No Rhino session is available. Open the project in Rhino and retry. |
| `extract_cp.015` | 剖面圖層「%s」對到多個 View。請核對框名後重新擷取。 | Section layer "%s" matches multiple Views. Check the frame names and extract again. |
| `extract_cp.016` | 略過 %s 個已有產出的剖面。 | Skipped %s sections with existing output. |
| `extract_cp.017` | 請在 2D 模型空間執行 Extract，不要在 Layout 頁。 | Run Extract in 2D model space, not on a Layout page. |
| `extract_cp.018` | 找不到 Clipping Drawing 的 Visible／Hatch／Curve 圖層。請重新建立剖面圖再擷取。 | No Visible, Hatch, or Curve layers were found for the Clipping Drawing. Recreate the Clipping Drawing and run Extract again. |
| `extract_cp.019` | 已取消抽出。 | Extraction cancelled. |
| `extract_cp.020` | 沒有勾選剖面圖層。 | No section layers are selected. |
| `extract_cp.021` | 已略過「%s」的前次產出。 | Skipped the previous output for "%s". |
| `extract_cp.022` | 未知的重跑選項，請重新執行 Extract。 | Unknown rerun option. Run Extract again. |
| `extract_cp.023` | 無法複製物件，請重開 Rhino 後再執行 Extract。 | Objects cannot be copied. Restart Rhino and run Extract again. |
| `extract_cp.024` | 「%s」這份舊稿已手動修改，不會取代。請改選新增，或選另一份。 | The old drawing for "%s" was edited manually and will not be replaced. Choose Add New, or another drawing. |
| `extract_cp.025` | 取代前次產出 | Replace previous output |
| `extract_cp.026` | 新增一版（保留舊的） | Add a new version (keep the old one) |
| `extract_cp.027` | 略過 | Skip |
| `extract_cp.028` | 「%s」的剖面沒有線稿，舊稿保留。請先產生剖面線稿再抽出。 | The section "%s" has no linework; the old drawing was kept. Generate the section linework first, then extract. |
| `extract_cp.029` | 「%s」有 %s 個物件複製失敗，舊稿保留。請再抽出一次。 | %s: %s objects could not be copied; the old drawing was kept. Extract again. |
| `extract_cp.030` | 「%s」抽出時出錯：%s 舊稿保留，請再抽出一次。 | Error while extracting "%s": %s The old drawing was kept. Extract again. |
| `extract_cp.031` | 「%s」有 %s 份舊稿，請選要取代哪一份： | "%s" has %s old drawings. Choose the one to replace: |
| `extract_cp.032` | 舊稿 %s（%s 個物件，編號 %s） | Old drawing %s (%s objects, ID %s) |
| `extract_cp.033` | 將取代「%s」反白的舊稿（%s 個物件），上面手動改的線條會一起刪除。要繼續嗎？ | This replaces the highlighted old drawing for "%s" (%s objects); manual edits on it will be deleted. Continue? |
| `extract_cp.034` | 「%s」有多份舊稿，請重新執行 Extract 並選定要取代的一份，或改選新增。 | "%s" has several old drawings. Run Extract again and choose the one to replace, or choose Add New. |

## TAG-O

| id | 繁中 | English |
|---|---|---|
| `tag_o.001` | （未分頁） | (no page) |
| `tag_o.002` | 正常 | OK |
| `tag_o.003` | 缺來源 | Source missing |
| `tag_o.004` | 斷連 | Disconnected |
| `tag_o.005` | 過期 | Out of date |
| `tag_o.006` | 未檢查 | Not checked |
| `tag_o.007` | （未存檔） | (unsaved) |
| `tag_o.008` | 過期會把自動欄改成 ! 並塗橘；斷連改成 ? 並塗紅。Repair 尚未實作。 | Out-of-date Tags show ! in auto-filled fields and are highlighted orange. Disconnected Tags show ? and are highlighted red. Repair is not implemented yet. |
| `tag_o.009` | 沒有空間框，略過覆蓋檢查 | No space boundaries; coverage check skipped |
| `tag_o.010` | 過期塗橘寫 !，斷連塗紅寫 ?。未綁定不列出。Repair 尚未實作。 | Out-of-date Tags show ! in orange; disconnected Tags show ? in red. Unbound Tags are not listed. Repair is not implemented yet. |
| `tag_o.011` | 已檢查 %s 個 Tag。 | Checked %s Tags. |
| `tag_o.012` | 活著 %s。 | Active: %s. |
| `tag_o.013` | 過期未同步 | Out of date and not synced |
| `tag_o.014` | 過期／歧義 | Out of date / ambiguous |
| `tag_o.015` | 這份檔案沒有 Layout 頁。請先建立 Layout 頁。 | This file has no Layout pages. Create a Layout page first. |
| `tag_o.016` | 檔案：%s | File: %s |
| `tag_o.017` | 掃描：%s | Scan: %s |
| `tag_o.018` | 已掃描 %s 個 Tag | Scanned %s Tags |
| `tag_o.019` | ── Tag 綁定狀態  （%s 項）── | ── Tag binding status (%s items) ── |
| `tag_o.020` | （鎖定） | (locked) |
| `tag_o.021` | 點選項目可跳到該 Tag（略拉開以看見圖框） | Select an item to jump to its Tag (the view zooms out slightly to show the title block) |
| `tag_o.022` | ── 未被 Finish Tag 涵蓋的空間 ── | ── Spaces not covered by a Finish Tag ── |
| `tag_o.023` | 所有空間都有 Finish Tag | Every space has a Finish Tag |
| `tag_o.024` | 斷連：%s。 | Disconnected: %s. |
| `tag_o.025` | 鎖定仍斷連 %s。 | Locked but still disconnected: %s. |
| `tag_o.026` | 未檢查（未知圖塊）%s，不計入通過。 | Not checked (unknown Block): %s. These do not count as passing. |
| `tag_o.027` | 圖框 %s | Title blocks: %s |
| `tag_o.028` | 門窗 %s | Doors/windows: %s |
| `tag_o.029` | 涵蓋但不判 unbound：%s。 | Covered but not considered unbound: %s. |
| `tag_o.030` | 沒有掃到可檢查的 Tag | No checkable Tags were found |
| `tag_o.031` | 沒有已綁定的 Tag | No bound Tags were found |
| `tag_o.032` | （未命名頁） | (unnamed page) |
| `tag_o.033` | ── 未被 Finish Tag 涵蓋的空間  （%s）── | ── Spaces not covered by a Finish Tag (%s) ── |
| `tag_o.034` | ［說明］%s | [Details] %s |
| `tag_o.035` | 沒有 Registry，無法判斷過期，仍檢查來源是否還在。 | No Registry is available, so out-of-date status cannot be determined. Source availability will still be checked. |
| `tag_o.036` | 正式 Registry 不在，改用 last-good。 | The primary Registry is unavailable. Using last-good instead. |
| `tag_o.037` | 尚未填專案名稱，無法讀 Registry。請先跑 Nexus 選單 2。 | The project name has not been set, so the Registry cannot be read. Run Nexus menu 2 first. |
| `tag_o.038` | 待檢查（找不到 Registry，未更動；Registry 回來後再跑） | Pending check (no Registry; unchanged — run again once the Registry is back) |

## Infuser

| id | 繁中 | English |
|---|---|---|
| `infuser.001` | 全檔 | Entire file |
| `infuser.002` | 有些 Height／Finish 是從模型現況讀的，尚未進 Registry。 | Some Height/Finish values are read from the model's current state and have not been written to the Registry yet. |
| `infuser.003` | 尚未進 Registry | Not in the Registry yet |
| `infuser.004` | 已處理 %s 頁 Layout。 | Processed %s Layout pages. |
| `infuser.005` | 已從目標 View 對到 Sheet。 | Matched the target View to a Sheet. |
| `infuser.006` | 已解析家具名稱。 | Furniture name resolved. |
| `infuser.007` | 目標 View 的頁沒有 Sheet metadata。請先跑 Layout ID。 | The target View's page has no Sheet metadata. Run Layout ID first. |
| `infuser.008` | 目標 View 對到兩個以上 Sheet，不猜測。請用 Index 重新綁定唯一目標。 | The target View matches more than one Sheet. No match was guessed. Use Index to bind a unique target. |
| `infuser.009` | 目標 Sheet 沒有圖號資料。請先跑 Layout ID。 | The target Sheet has no drawing-number data. Run Layout ID first. |
| `infuser.010` | Index Tag 沒有目標 View。請用 Index 重新綁定唯一目標。 | The Index Tag has no target View. Use Index to bind a unique target. |
| `infuser.011` | 綁定的目標頁已沒有對應的 Detail。請重新用 Index 綁定。 | The target page no longer has a matching Detail. Rebind with Index. |
| `infuser.012` | 家具 Tag 沒有來源 Block 名稱。請用 Grab 重新綁定目前檔案的家具圖塊。 | The furniture Tag has no source Block name. Use Grab to rebind a furniture Block in this file. |
| `infuser.013` | 已處理 Layout 頁「%s」。 | Processed Layout page "%s". |
| `infuser.014` | 已注入 %s 個 Tag。 | Updated %s Tags. |
| `infuser.015` | 鎖定 | Locked |
| `infuser.016` | 門窗／手動 | Door/window or manual |
| `infuser.017` | 圖框 | Title block |
| `infuser.018` | 未知圖塊 | Unknown Block |
| `infuser.019` | Registry 找不到物件 | Object not found in Registry |
| `infuser.020` | 待檢查（找不到 Registry，未更動；Registry 回來後再跑） | Pending check (no Registry; unchanged — run again once the Registry is back) |
| `infuser.021` | 來源歧義 | Ambiguous source |
| `infuser.022` | 家具名稱不符 | Furniture name mismatch |
| `infuser.023` | 缺目標圖號 | Missing target drawing number |
| `infuser.024` | 目標消失 | Target no longer exists |
| `infuser.025` | 斷連未灌回 | Disconnected; values not updated |
| `infuser.026` | 請在 Layout 頁執行 Infuser Part。已停止，不寫入。 | Run Infuser Part on a Layout page. Operation stopped; no changes were made. |
| `infuser.027` | 無法判斷目前 Layout 頁。請切到目標 Layout 後重試。 | The current Layout page could not be identified. Activate the target Layout and retry. |
| `infuser.028` | 已從目標頁名讀到圖號。 | Drawing number read from the target page name. |
| `infuser.029` | 綁定的目標頁已不在。請重新用 Index 綁定。 | The bound target page no longer exists. Rebind with Index. |
| `infuser.030` | 已用目標 Sheet。 | Used the target Sheet. |
| `infuser.031` | 家具 Block 名稱「%s」不符合 FF-01__Chair-1。請修正圖塊名稱後重新跑 Grab。 | Furniture Block name "%s" does not match the expected format FF-01__Chair-1. Correct the Block name and run Grab again. |
| `infuser.032` | 跳過：%s。 | Skipped: %s. |
| `infuser.033` | 警告：%s。 | Warning: %s. |
| `infuser.034` | …另有 %s 則。 | …and %s more. |
| `infuser.035` | 找不到 Registry，將只注入不需 Registry 的 Tag。 | No Registry was found. Only Tags that do not require the Registry will be updated. |
| `infuser.036` | 已讀取 Registry revision %s。 | Registry revision %s loaded. |
| `infuser.037` | 尚未填專案名稱，無法讀 Registry。請先跑 Nexus 選單 2 從字典同步 Type Layers。 | The project name has not been set, so the Registry cannot be read. Run Nexus menu 2 to sync Type Layers from the Dictionary first. |
| `infuser.038` | 正式 Registry 無法讀取。請等同步結束再試，仍無法讀取時用 last-good 還原 Project_Registry.json。 | The Registry could not be read. Retry after sync finishes and restore Project_Registry.json from last-good if the problem persists. |
| `infuser.039` | Registry 未通過驗證。請在 3D 主模型重新發布，或用 last-good 還原 Project_Registry.json。 | The Registry failed validation. Publish from the main 3D model or restore Project_Registry.json from last-good. |
| `infuser.040` | 正式 Registry 不在，改用 last-good revision %s。 | The primary Registry is unavailable. Using last-good revision %s. |
| `infuser.041` | Registry 的專案名稱（%s）與目前專案（%s）不符，未更新 Tag。請用 Nexus 選單 2 確認專案名稱，或用 last-good 取代 Project_Registry.json。 | The Registry's project name (%s) does not match the current project (%s); no Tags were updated. Check the project name in Nexus menu 2, or replace Project_Registry.json with last-good. |
| `infuser.042` | 有兩頁的圖框編號相同（常見於直接複製頁面），未更新 Index。請先跑 Layout ID。 | Two pages share the same title-block ID (usually from copying a page); Index Tags were not updated. Run Layout ID first. |
| `infuser.043` | 綁定的目標頁已不在，未更新。請重新用 Index 綁定。 | The bound target page no longer exists; nothing was updated. Rebind with Index. |
| `infuser.044` | 目標頁的圖號已過期（插頁、刪頁或改了起點號碼），Index 未更新。請先跑 Layout ID。 | The target page's drawing number is out of date (pages inserted, deleted, or the start number changed); Index Tags were not updated. Run Layout ID first. |
| `infuser.045` | 目標頁過期 | Target page out of date |

## Nexus 寫入／檢核 Metadata

| id | 繁中 | English |
|---|---|---|
| `nexus_metadata.001` | Identity Verify 通過。Space／高程尚未資料化，不可發布。 | Identity verification passed. Space and elevation data are not ready, so publishing is unavailable. |
| `nexus_metadata.002` | 已使用注入的 Type Catalog。 | Using the injected Type Catalog. |
| `nexus_metadata.003` | 已 Apply %s 個物件的 ID／Type。未寫 Space／高程。不可發布。 | Applied ID and Type data to %s objects. Space and elevation data were not written. Publishing is unavailable. |
| `nexus_metadata.004` | 使用者取消 Scan。 | Scan cancelled. |
| `nexus_metadata.005` | 局部 Scan 完成，%s 個物件。不得宣告全案可發布。 | Partial scan completed for %s objects. This does not confirm that the entire project is ready to publish. |
| `nexus_metadata.006` | 正式 Scan 完成，%s 個物件。尚未寫入。不可發布。 | Full scan completed for %s objects. No data has been written, so publishing is unavailable. |
| `nexus_metadata.007` | 使用者取消 Apply。 | Apply cancelled. |
| `nexus_metadata.008` | Verify 仍有 %s 項未完成。不可發布。 | Verification still has %s unresolved issues. Publishing is unavailable. |
| `nexus_metadata.009` | 使用者取消 rollback。 | Rollback cancelled. |
| `nexus_metadata.010` | 沒有 ID mapping 可還原。請先確認是否已執行換號。 | No ID mapping to roll back. Check whether IDs have been reassigned. |
| `nexus_metadata.011` | 已還原 %s 個 object_id。 | Restored %s object_id values. |
| `nexus_metadata.012` | mapping 的新 ID 必須是小寫 UUID v4。請回報。 | The mapping's new ID must be a lowercase UUID v4. Report this issue. |
| `nexus_metadata.013` | Apply 後仍會發生 object_id 碰撞，已停止，不靜默換號。 | Applying this mapping would still create duplicate object_id values. Operation stopped; IDs were not reassigned automatically. |
| `nexus_metadata.014` | 有 %s 件物件無法寫入。請核對圖層與字典後重跑 Nexus 5。 | Cannot update %s objects. Check the layers and dictionary, then rerun Nexus 5. |
| `nexus_metadata.015` | 剩餘 %s 項。 | %s items remaining. |
| `nexus_metadata.016` | 物件跨越多個空間。請選擇所屬空間。 | This object spans multiple spaces. Choose its space. |
| `nexus_metadata.017` | 已 Apply Space／高程。不可發布。 | Space and elevation data applied. Publishing is unavailable. |
| `nexus_metadata.018` | Space／高程 Scan 完成，%s 個物件、%s 個 EXT。不可發布。 | Space/elevation scan completed: %s objects and %s EXT. Publishing is unavailable. |
| `nexus_metadata.019` | 使用者取消 Space／高程 Scan。 | Space/elevation scan cancelled. |
| `nexus_metadata.020` | 使用者取消 Space／高程 Apply。 | Applying Space/elevation data was cancelled. |
| `nexus_metadata.021` | 空間或高程尚未寫入。請核對物件後重跑 Nexus 5。 | Space or elevation is missing. Check the object and rerun Nexus 5. |
| `nexus_metadata.022` | 已登記 %s 個 Space Boundary。未改模型物件空間欄。 | Registered %s Space Boundaries. Model object Space fields were not changed. |
| `nexus_metadata.023` | 使用者取消高程框。 | Level-boundary selection cancelled. |
| `nexus_metadata.024` | 高程框請選 FFL 或 FL。 | Choose FFL or FL for the level boundary. |
| `nexus_metadata.025` | 高程必須是數字。請輸入 0 或 320 等數值。 | Elevation must be numeric. Enter a number such as 0 or 320. |
| `nexus_metadata.026` | 沒有選取高程框。請選取封閉曲線後按 Enter。 | No level boundaries are selected. Select closed curves, then press Enter. |
| `nexus_metadata.027` | 已登記 %s 個 %s 高程框（高程 %s）。 | Registered %s %s level boundaries at elevation %s. |
| `nexus_metadata.028` | 使用者取消 Space Boundary。 | Space Boundary registration cancelled. |
| `nexus_metadata.029` | 沒有選取 Space Boundary。請選取封閉曲線後再執行。 | No Space Boundaries are selected. Select closed curves, then run the command again. |
| `nexus_metadata.030` | 同一個 space_id 出現在多條 boundary。請檢查重複的空間邊界後重新登記。 | The same space_id appears on multiple boundaries. Check for duplicate space boundaries and register again. |
| `nexus_metadata.031` | 平面重疊但樓層不同（已允許）：%s。同樓層請對到同一個樓層框。 | Plan overlap on different levels is allowed: %s. For the same level, use the same level boundary. |
| `nexus_metadata.032` | 有 %s 條無效曲線（未封閉或頂點不足）。請修正曲線與資料後重新登記。 | %s curves are invalid (open or too few vertices). Correct the curves and their data and register again. |
| `nexus_metadata.033` | 高程框類型 | Level boundary type |
| `nexus_metadata.034` | 請選擇高程框類型 | Choose the level boundary type |
| `nexus_metadata.035` | 使用者取消高程框類型。 | Level boundary type selection cancelled. |
| `nexus_metadata.036` | 使用者取消選取高程框。 | Level-boundary selection cancelled. |
| `nexus_metadata.037` | 高程（例如 0 或 320） | Elevation (e.g. 0 or 320) |
| `nexus_metadata.038` | 使用者取消輸入高程。 | Elevation entry cancelled. |
| `nexus_metadata.039` | 使用者取消選取空間框。 | Space-boundary selection cancelled. |
| `nexus_metadata.040` | 空間名稱 | Space Name |
| `nexus_metadata.041` | 使用者取消輸入空間名稱。 | Space-name entry cancelled. |
| `nexus_metadata.042` | 有 %s 條無效曲線（未封閉、頂點不足、或缺名稱／樓層）。請修正曲線與資料後重新登記。 | %s curves are invalid (open, too few vertices, or missing a name or level). Correct the curves and their data and register again. |
| `nexus_metadata.043` | 有 %s 個空間同時對到多個同高程樓層框。請調整重疊的樓層框後重試。 | %s spaces match multiple level boundaries at the same elevation. Adjust overlapping level boundaries and retry. |
| `nexus_metadata.044` | 有 %s 個空間超出高程框或高差過大。請將整圈移入框內，高差保持在 ±%s 內。 | %s spaces extend outside the level boundary or exceed the elevation tolerance. Keep each entire boundary inside and the elevation difference within ±%s. |
| `nexus_metadata.045` | 同樓層空間重疊（%s）。請調整空間框後重新登記。 | Spaces overlap on the same level (%s). Adjust the boundaries and register them again. |
| `nexus_metadata.046` | 請執行 Nexus 5 寫入模型 Metadata，把正確資料寫回。 | Run Nexus 5 — Write Model Metadata to write the correct data back to the model. |
| `nexus_metadata.047` | ID編號 | Type ID |
| `nexus_metadata.048` | 類型類別 | Type Category |
| `nexus_metadata.049` | 類型序號 | Type Number |
| `nexus_metadata.050` | 建構狀態 | Construction |
| `nexus_metadata.051` | 備註 | Remarks |
| `nexus_metadata.052` | 資料版次 | Data Revision |
| `nexus_metadata.053` | 空間ID | Space ID |
| `nexus_metadata.054` | 高程基準 | Elevation Basis |
| `nexus_metadata.055` | 高程計算 | Elevation Value |
| `nexus_metadata.056` | 高程顯示 | Elevation Display |
| `nexus_metadata.057` | 尚未寫入 UUID | UUID not assigned |
| `nexus_metadata.058` | UUID 格式不正確 | Invalid UUID format |
| `nexus_metadata.059` | UUID 重複 | Duplicate UUID |
| `nexus_metadata.060` | 未知 Type | Unknown Type |
| `nexus_metadata.061` | 圖層未對應 Dictionary | Layer not mapped in Dictionary |
| `nexus_metadata.062` | 空間命中不唯一 | Ambiguous space match |
| `nexus_metadata.063` | 高程基準 BC 但不是圖塊 | Elevation basis is BC, but the object is not a Block |
| `nexus_metadata.064` | 高程基準不合法 | Invalid elevation basis |
| `nexus_metadata.065` | 取不到範圍 | Bounding box unavailable |
| `nexus_metadata.066` | 殘留尺寸／數量欄 | Obsolete size/quantity fields |
| `nexus_metadata.067` | 檢核發現 %s 個物件不符。 | Verification found %s noncompliant objects. |
| `nexus_metadata.068` | 不符合的物件已選取： | The noncompliant objects are selected: |
| `nexus_metadata.069` | 檢核通過。%s 個物件的資料與寫入結果相符。 | Verification passed. Data for %s objects matches the written values. |
| `nexus_metadata.070` | 尚未通過檢核，不能發布。 | Verification has not passed. Publishing is unavailable. |
| `nexus_metadata.071` | …其餘 %s 項。 | …and %s more. |
| `nexus_metadata.072` | 使用者取消檢核。 | Verification cancelled. |
| `nexus_metadata.073` | %s 尚未寫入（應為 %s） | %s has not been written (expected %s) |
| `nexus_metadata.074` | %s 現值「%s」不應存在 | %s currently has "%s", which should not be there |
| `nexus_metadata.075` | %s「%s」應為「%s」 | %s is "%s"; expected "%s" |
| `nexus_metadata.076` | （空） | (empty) |
| `nexus_metadata.077` | 找不到原物件 | Original object no longer present |
| `nexus_metadata.078` | 以下物件身分不明，引用舊編號的 Grab／Laser Tag 可能斷連。 | These objects have uncertain identities. Grab/Laser Tags using the old IDs may lose their links. |
| `nexus_metadata.079` | 要為列出的每件物件另發新編號嗎？選「否」會跳過這些物件。 | Assign a new ID to each listed object? Choose No to skip them. |
| `nexus_metadata.080` | 已寫入 %s 件，跳過 %s 件，其中身分衝突 %s 件。 | Updated %s objects and skipped %s, including %s identity conflicts. |
| `nexus_metadata.081` | 身分衝突未解決，不能發布。請執行 Nexus 5 確認換號，再檢查相關 Tag。 | Unresolved identity conflicts prevent publishing. Run Nexus 5 to confirm new IDs, then check the affected Tags. |
| `nexus_metadata.082` | 無法讀取已發布的身分對照。請還原最近一次正常的 Registry 後重試。 | The published identity map is unreadable. Restore the last working Registry and try again. |
| `nexus_metadata.083` | 指定的編號與已發布紀錄衝突。請重新執行 Nexus 5。 | The assigned ID conflicts with the published record. Run Nexus 5 again. |
| `nexus_metadata.084` | 編號與已發布紀錄不符，應為 %s | Published ID should be %s |
| `nexus_metadata.085` | 新物件沿用已發布或退役的編號 | New object reuses a published or retired ID |
| `nexus_metadata.086` | 請檢查相關 Tag，再執行 Nexus 6。 | Check the affected Tags, then run Nexus 6. |
| `nexus_metadata.087` | 搜尋空間名稱或編號 | Search by space name or ID |
| `nexus_metadata.088` | 尚未選取空間。請點選對應的空間框。 | No space selected. Choose the matching space boundary. |
| `nexus_metadata.094` | 有 %s 件物件不在已登記的空間內，已保持選取。請先執行 Nexus 選單 3、4 登記高程框與空間框。 | %s objects are not inside a registered space and are now selected. Run Nexus menus 3 and 4 to register level and space boundaries first. |

## Nexus

| id | 繁中 | English |
|---|---|---|
| `nexus.001` | 開案檢查完成。可執行 Type Layers、高程／空間框、寫入／檢核 Metadata。匯出字典與發布請用獨立指令。 | Open-project check complete. You can now sync Type Layers, register level and space boundaries, and write or verify metadata. Use the separate commands to export the Dictionary or publish. |
| `nexus.002` | 開案檢查 | Open-project check |
| `nexus.003` | 從字典同步 Type Layers | Sync Type Layers from Dictionary |
| `nexus.004` | 登記高程框（封閉曲線） | Register level boundaries (closed curves) |
| `nexus.005` | 登記空間框（封閉曲線，須在高程框內） | Register space boundaries (closed curves, inside a level boundary) |
| `nexus.006` | 寫入／檢核模型 Metadata | Write/verify model metadata |
| `nexus.007` | 沒有可寫入的欄位。 | No fields to write. |
| `nexus.008` | 發布前請先執行 Nexus 6 檢核。 | Run Nexus 6 to verify before publishing. |
| `nexus.009` | Scan 完成，%s 個物件。尚未寫入。空間 %s 個 EXT。不可發布。 | Scan completed for %s objects. No data has been written. EXT spaces: %s. Publishing is unavailable. |
| `nexus.010` | 空間／高程 | Space/elevation |
| `nexus.011` | 已寫入 %s 個物件的 %s。 | Updated %s objects with %s. |
| `nexus.012` | 使用者取消開案檢查。 | Open-project check cancelled. |
| `nexus.013` | 目前不在 Rhino 內，無法讀取專案名稱與文件單位。不修改檔案。請在 Rhino 開啟專案後重試。 | Rhino is not available, so the project name and document units cannot be read. Open the project in Rhino and retry. |
| `nexus.014` | 尚未填專案名稱。請用選單 2 從字典同步 Type Layers。 | The project name has not been set. Use menu 2 to sync Type Layers from the Dictionary. |
| `nexus.015` | 找不到 Dictionary 檔案 %s。請把字典放回 .3dm 所在的資料夾，或用選單 2 重新指定。 | Dictionary file %s was not found. Put it back in the same folder as the .3dm file, or use menu 2 to choose it again. |
| `nexus.016` | 文件單位為 %s，不是 cm。可繼續，但量綱尚未保證安全，建議切換為 cm。 | The document unit is %s, not cm. You can continue, but dimension handling is not yet guaranteed to be safe. Switching to cm is recommended. |
| `nexus.017` | Console 步驟尚未實作：%s。請回報。 | Console step not implemented yet: %s. Report this issue. |
| `nexus.018` | 未知 schema_version：%s。請用支援此資料的版本開啟。 | Unknown schema_version: %s. Open with a compatible version of LoopFlow. |
| `nexus.019` | 未知 Identity 動作：%s。請回報。 | Unknown Identity action: %s. Report this issue. |
| `nexus.020` | 請先登記高程框（3）與空間框（4）。 | Register level boundaries (3) and space boundaries (4) first. |
| `nexus.021` | 1  開案檢查 | 1  Open-project check |
| `nexus.022` | 2  從字典同步 Type Layers | 2  Sync Type Layers from Dictionary |
| `nexus.023` | 3  登記高程框（封閉曲線） | 3  Register level boundaries (closed curves) |
| `nexus.024` | 4  登記空間框（封閉曲線，須在高程框內） | 4  Register space boundaries (closed curves, inside a level boundary) |
| `nexus.025` | 5  寫入模型 Metadata | 5  Write model metadata |
| `nexus.026` | 6  檢核模型 Metadata（不寫入） | 6  Verify model metadata (no write) |
| `nexus.027` | 開案檢查已完成。選一個步驟；Esc 取消。 | Open-project check finished. Pick a step; Esc to cancel. |
| `nexus.028` | 取消 | Cancel |
| `nexus.029` | 已完成開案檢查。使用者取消後續步驟。 | Open-project check complete. The remaining steps were cancelled. |
| `nexus.030` | 請輸入專案名稱（圖層前綴） | Enter the project name (layer prefix) |
| `nexus.031` | 選這份專案的 Dictionary Excel（須與 .3dm 同資料夾） | Choose this project's Dictionary Excel file (must be in the same folder as the .3dm file) |
| `nexus.032` | Dictionary 檔名（.3dm 同資料夾內的 .xlsx） | Dictionary filename (.xlsx in the same folder as the .3dm file) |
| `nexus.033` | ID／Type | ID/Type |
| `nexus.034` | 字典 %s 無法讀取：%s 稍後會請你重新選擇字典。 | The Dictionary %s could not be read: %s You will be asked to choose a Dictionary next. |

## 發布 Registry

| id | 繁中 | English |
|---|---|---|
| `registry.001` | 使用者取消發布。 | Publishing cancelled. |
| `registry.002` | 局部選取不得發布。請先跑 Nexus 選單 6 檢核通過後再發布。 | A partial selection cannot be published. Run Nexus menu 6 and pass Verify before publishing. |
| `registry.003` | 尚未填專案名稱。請先跑 Nexus 選單 2 從字典同步 Type Layers。 | The project name has not been set. Run Nexus menu 2 to sync Type Layers from the Dictionary first. |
| `registry.004` | 本機另一個 Rhino 正在發布。請等它發布完成，或關閉它後再發布。 | Another Rhino on this computer is publishing. Wait for it to finish, or close it, then publish again. |
| `registry.005` | 已釋放 Registry lock | Registry lock released. |
| `registry.006` | 已取得 Registry lock | Registry lock acquired. |
| `registry.007` | 沒有 lock 可釋放 | No lock to release. |
| `registry.008` | lock 已易主，不刪除。 | The lock is now owned by another process and will not be deleted. |
| `registry.009` | 無法清除過期 lock：%s 請等雲端同步結束後再發布。 | Could not clear the stale lock: %s Wait for cloud sync to finish, then publish again. |
| `registry.010` | 無法釋放 lock：%s。請確認寫入權限與檔案占用情形。 | Could not release the lock: %s. Check write access and whether the file is in use. |
| `registry.011` | 無法建立 lock：%s 請等雲端同步結束後再發布。 | Could not create the lock: %s Wait for cloud sync to finish, then publish again. |
| `registry.012` | 正式 Registry 檔被佔用（常見是雲端同步還在寫檔）。請等同步結束後再開 Rhino 發一次，不要刪 Project_Registry.json。 | The primary Registry file is in use, usually because cloud sync is still writing it. Wait for syncing to finish, then reopen Rhino and publish again. Do not delete Project_Registry.json. |
| `registry.013` | Registry payload 必須是 object。這是程式內部錯誤，請回報。 | The Registry payload must be an object. This is an internal error; please report it. |
| `registry.014` | project_id 必須是合法專案名稱（與圖層前綴相同）。請先跑 Nexus 選單 2。 | project_id must be a valid project name (matching the layer prefix). Run Nexus menu 2 first. |
| `registry.015` | 已發布 Registry revision %s。 | Published Registry revision %s. |
| `registry.016` | 無法建立 Registry 資料夾：%s 請確認 .3dm 所在資料夾可寫入後再發布。 | Could not create the Registry folder: %s Make sure the .3dm folder is writable, then publish again. |
| `registry.017` | Registry 的專案名稱與目前檔案不符，未發布。請用 Nexus 選單 2 確認專案名稱；名稱正確時，用 last-good 取代 Project_Registry.json 後再發布。 | The Registry's project name does not match this file. Nothing was published. Check the project name in Nexus menu 2; if it is correct, replace Project_Registry.json with last-good and publish again. |
| `registry.018` | 暫存檔無法讀回。請確認資料夾可寫入後再發布。 | The temporary file could not be read back. Check folder permissions and publish again. |
| `registry.019` | 發布中斷：%s 未發布，請再發布一次。 | Publishing was interrupted: %s Nothing was published. Publish again. |
| `registry.020` | 正式 Registry 無法讀取。請等同步結束再試，仍無法讀取時用 last-good 還原 Project_Registry.json。 | The Registry could not be read. Retry after sync finishes and restore Project_Registry.json from last-good if the problem persists. |
| `registry.022` | 正式檔與備份都沒有變動，同步結束後再發布即可。 | The primary file and backup were not changed. Publish again after syncing finishes. |
| `registry.023` | 無法替換正式檔：%s 正式檔與備份都沒有變動，請等雲端同步結束後再發布一次。 | Could not replace the primary file: %s The primary file and backup were not changed. Wait for cloud sync to finish and publish again. |
| `registry.024` | 已發布 revision %s，但備份未更新，下次發布會補上。 | Published revision %s, but the backup was not updated. It will be updated next time you publish. |
| `registry.025` | Registry payload 通過驗證 | Registry payload passed validation. |
| `registry.026` | schema_version 必須是整數。 | schema_version must be an integer. |
| `registry.027` | project_id 必須是合法專案名稱（與圖層前綴相同，不可含路徑字元）。 | project_id must be a valid project name matching the layer prefix and cannot contain path characters. |
| `registry.028` | registry_revision 必須是從 1 起的正整數。 | registry_revision must be a positive integer starting at 1. |
| `registry.029` | 缺少 published_at。 | Missing published_at. |
| `registry.030` | 缺少 model_unit。 | Missing model_unit. |
| `registry.031` | extension 必須是 object。 | extension must be an object. |
| `registry.032` | types 必須是陣列。 | types must be an array. |
| `registry.033` | spaces 必須是陣列。 | spaces must be an array. |
| `registry.034` | objects 必須是陣列。 | objects must be an array. |
| `registry.035` | spaces[] 必須含保留列 EXT。 | spaces[] must include the reserved EXT entry. |
| `registry.036` | %s[%s] 必須是 object。 | %s[%s] must be an object. |
| `registry.037` | %s[%s] 含未知核心欄：%s。 | %s[%s] contains unknown core fields: %s. |
| `registry.038` | %s[%s] 缺少核心欄：%s。 | %s[%s] is missing core fields: %s. |
| `registry.039` | Registry 含未知核心欄（%s）。 | Unknown Registry fields (%s). |
| `registry.040` | Registry 缺少核心欄：%s。 | The Registry is missing core fields: %s. |
| `registry.041` | types[%s] 缺少 type_id。 | types[%s] is missing type_id. |
| `registry.042` | EXT 的 level_id 必須為 null。 | EXT's level_id must be null. |
| `registry.043` | EXT 的 space_display 必須為 EXT。 | EXT's space_display must be EXT. |
| `registry.044` | objects[%s] 必須是 object。 | objects[%s] must be an object. |
| `registry.045` | objects[%s] 不得含尺寸／數量欄：%s。 | objects[%s] must not contain size/quantity fields: %s. |
| `registry.046` | objects[%s] 的 object_id 必須是小寫 UUID v4。 | objects[%s].object_id must be a lowercase UUID v4. |
| `registry.047` | objects[%s] 的 type_id 不在本 revision 的 types[]。 | objects[%s].type_id is not in this revision's types[]. |
| `registry.048` | objects[%s] 的 space_id 必須是 UUID 或 EXT。 | objects[%s].space_id must be a UUID or EXT. |
| `registry.049` | spaces[%s] 的 space_id 必須是 UUID 或 EXT。 | spaces[%s].space_id must be a UUID or EXT. |
| `registry.050` | 無法確認是誰鎖住 Registry，未發布。確定沒有任何電腦在發布後，刪除 %s 再發布。 | Could not tell who holds the Registry lock. Nothing was published. Once you are sure no computer is publishing, delete %s and publish again. |
| `registry.051` | Registry 被另一台電腦鎖定（%s），未發布。確定那台沒在發布後，再發布一次並選擇解除。 | The Registry is locked by another computer (%s). Nothing was published. Once you are sure it is not publishing, publish again and choose to release the lock. |
| `registry.052` | 另一台電腦正在發布（%s）。請等它完成、雲端同步結束後再發布。 | Another computer is publishing (%s). Wait for it to finish and for cloud sync to complete, then publish again. |
| `registry.053` | 有人剛開始發布（%s），未發布。請等它完成後再發布。 | Someone has just started publishing (%s). Nothing was published. Wait for it to finish, then publish again. |
| `registry.054` | Registry 被另一台電腦鎖定（%s，%s UTC）。確定那台沒在發布才解除。要解除並繼續嗎？ | The Registry is locked by another computer (%s, %s UTC). Release it only if that computer is not publishing. Release and continue? |
| `registry.055` | %s 的 %s 型別錯誤。 | %s: %s has the wrong type. |
| `registry.056` | spaces[] 的 space_id 重複：%s。 | Duplicate space_id in spaces[]: %s. |
| `registry.057` | 現有的正式 Registry 沒有通過驗證，未發布。請改用寫入此檔的版本，或用 last-good 或雲端歷史版本還原 Project_Registry.json。 | The existing Registry failed validation and was not replaced. Use the version that wrote it or restore Project_Registry.json from last-good or cloud history. |
| `registry.058` | 檢核後 Registry 已被更新（revision %s → %s），未發布。請等雲端同步結束，重跑 Nexus 選單 6 後再發布。 | The Registry changed after Verify (revision %s → %s). Nothing was published. Wait for cloud sync, run Nexus menu 6 again, then publish. |
| `registry.059` | 這次要發布 0 件（原本 %s 件），未發布。來源檔：%s。請在 3D 主模型發布。 | This publication has 0 objects (previously %s). Nothing was published. Source file: %s. Publish from the 3D main model. |
| `registry.060` | 這次發布會讓原有物件消失 %s 件（原有 %s 件的 %s%%）。 | This publication would remove %s existing objects (out of %s, %s%%). |
| `registry.061` | 已取消發布，檔案沒有變動。 | Publishing cancelled. No files were changed. |
| `registry.062` | 確認期間 Registry 已被更新（revision %s → %s），未發布。請重跑 Nexus 選單 6 後再發布。 | The Registry changed while you were confirming (revision %s → %s). Nothing was published. Run Nexus menu 6 again, then publish. |
| `registry.063` | 新增 %s、保留 %s、移除 %s 件（來源檔：%s）。 | Added %s, kept %s, removed %s objects (source file: %s). |
| `registry.064` | 確定要繼續發布嗎？ | Continue publishing? |
| `registry.065` | 發布來源不同（上次 %s，這次 %s），原有 %s 件會消失（共 %s 件），未發布。會消失的物件：%s。請在原主模型發布；要換主模型時，用原主模型「另存新檔」。 | The publishing source changed (last: %s, now: %s), and %s of %s existing objects would disappear. Nothing was published. Objects that would disappear: %s. Publish from the original main model; to switch main models, use Save As on the original. |
| `registry.066` | 發布來源從 %s 改成 %s，物件相符。繼續會更新來源紀錄。 | The publishing source changed from %s to %s, and the objects match. Continuing updates the source record. |
| `registry.067` | （未記錄） | (not recorded) |
| `registry.068` | …等，另有 %s 件 | … and %s more |
| `registry.069` | extension 的 publish_source_v1 格式無效。 | extension.publish_source_v1 is invalid. |
| `registry.070` | 這份 Registry 沒有來源紀錄，原有 %s 件會消失（共 %s 件）。會消失的物件：%s。確定 %s 是主模型才繼續。 | This Registry has no source record, and %s of %s existing objects would disappear. Objects that would disappear: %s. Continue only if %s is the main model. |
| `registry.071` | 正式檔已更新為 revision %s，但後續中斷：%s 請重跑 Nexus 選單 6 確認。 | The primary file was updated to revision %s, but a later step was interrupted: %s Run Nexus menu 6 to check. |
| `registry.072` | %s請跑 Nexus 選單 5、選單 6 檢核後再發布。 | %s Run Nexus menu 5, then menu 6 Verify, and publish again. |
| `registry.073` | 物件身分有問題，未發布。%s 請跑 Nexus 選單 6，依列出的物件處理後再發布。 | There is a problem with object identities. Nothing was published. %s Run Nexus menu 6, fix the listed objects, then publish again. |
| `registry.074` | 物件已發布過（版次 %s），但找不到這個專案的 Registry，未寫入。請把 Project_Registry.json 從 last-good 或雲端歷史版本放回後再執行。 | These objects were published before (revision %s), but this project's Registry was not found. Nothing was written. Restore Project_Registry.json from last-good or cloud history, then run again. |
| `registry.075` | 專案名稱可能改過：舊專案「%s」的紀錄與目前物件相符，未發布。請跑 Nexus 選單 5，選擇沿用原紀錄或當成新案。 | The project may have been renamed: the record of the old project "%s" matches these objects. Nothing was published. Run Nexus menu 5 and choose to continue the old record or start as a new project. |
| `registry.076` | 舊專案「%s」的紀錄（版次 %s）與目前物件相符。要沿用原紀錄，還是當成新案？ | The record of the old project "%s" (revision %s) matches these objects. Continue the old record, or start as a new project? |
| `registry.077` | 沿用原紀錄（接續版次） | Continue the old record (keep the revision) |
| `registry.078` | 當成新案（從版次 1 開始） | Start as a new project (from revision 1) |
| `registry.079` | 已取消，物件沒有變動。 | Cancelled. No objects were changed. |
| `registry.080` | 無法沿用原紀錄：%s 請確認資料夾可寫入後再執行。 | Could not continue the old record: %s Make sure the folder is writable, then run again. |
| `registry.081` | 已沿用舊專案「%s」的紀錄。 | Continued the record of the old project "%s". |
| `registry.082` | %s請回報。 | %s Report this issue. |

## Duplicate Layout

| id | 繁中 | English |
|---|---|---|
| `duplicate_layout.001` | 要複製幾份？ | How many copies? |
| `duplicate_layout.002` | 請重新綁定新頁 Tag，並視需要跑 Layout ID。 | Rebind the Tags on the new pages, then run Layout ID if needed. |
| `duplicate_layout.003` | 已複製 %s 份 Layout。 | Created %s Layout copies. |
| `duplicate_layout.004` | 來源 Layout 沒有物件。請選取有物件的 Layout。 | The source Layout has no objects. Select a Layout containing objects. |
| `duplicate_layout.005` | 此 Rhino session 不能複製 Layout 頁。請回報。 | This Rhino session cannot duplicate Layout pages. Report this issue. |
| `duplicate_layout.006` | 來源：%s | Source: %s |
| `duplicate_layout.007` | 找不到 Layout「%s」。請重新選取來源頁。 | Layout "%s" was not found. Reselect the source page. |
| `duplicate_layout.008` | 目前文件沒有 Layout。請先建立至少一頁。 | This document has no Layouts. Create at least one page first. |
| `duplicate_layout.009` | 已取消複製 Layout。 | Duplicate Layout cancelled. |
| `duplicate_layout.010` | 來源 Layout 沒有物件：%s。整批未複製。請選取有物件的 Layout。 | Source Layout has no objects: %s. No copies were created. Select a Layout containing objects. |
| `duplicate_layout.011` | 份數須為 %s 到 %s。請重新輸入份數。 | The number of copies must be between %s and %s. Enter a valid copy count. |
| `duplicate_layout.012` | 無法建立 Layout「%s」。請確認頁名與物件後重試。 | Could not create Layout "%s". Check the page name and objects and retry. |
| `duplicate_layout.013` | 複製「%s」的物件失敗。請確認頁名與物件後重試。 | Could not copy objects from "%s". Check the page name and objects and retry. |
| `duplicate_layout.014` | 未定義的 Sheet 欄位：%s。請回報。 | Undefined Sheet field: %s. Report this issue. |
| `duplicate_layout.015` | 無法遞增的圖編號：%s。請改用可遞增的數字圖號。 | Drawing number cannot be incremented: %s. Use a drawing number that can be incremented. |

## Grab

| id | 繁中 | English |
|---|---|---|
| `grab.001` | 「%s」不是 Grab 可用的標籤。請選取支援 Grab 的標籤。 | "%s" is not supported by Grab. Select a Tag supported by Grab. |
| `grab.002` | 選取要綁定的 Tag（Esc 取消） | Select the Tag to bind (Esc to cancel) |
| `grab.003` | 選取模型來源（Esc 取消） | Select the source model object (Esc to cancel) |
| `grab.004` | 選取家具圖塊來源（Esc 取消） | Select the source furniture Block (Esc to cancel) |
| `grab.005` | 「%s」是純手動標籤，不接受 Grab 綁定。請手動填寫標籤。 | "%s" is a manual-only Tag and cannot be bound with Grab. Fill in the Tag manually. |
| `grab.006` | 「%s」請用 Laser 綁定，Grab 不寫入。 | Use Laser to bind "%s". Grab made no changes. |
| `grab.007` | 「%s」請用 Index 綁定，Grab 不寫入。 | Use Index to bind "%s". Grab made no changes. |
| `grab.008` | 「%s」不綁模型來源，Grab 不寫入。請選取支援 Grab 的標籤。 | "%s" does not bind to a model source. Grab made no changes. Select a Tag supported by Grab. |
| `grab.009` | 請選 Tag 圖塊。已停止，不寫入。 | Select a Tag Block. Operation stopped; no changes were made. |
| `grab.010` | 此 Tag 已鎖定，請先解除鎖定再綁定。 | This Tag is locked. Unlock it before binding. |
| `grab.011` | 已綁定來源 UUID。 | Source UUID bound. |
| `grab.012` | 已綁定家具圖塊名稱。 | Furniture Block name bound. |
| `grab.013` | 未知圖塊「%s」。請選取支援 Grab 的標籤。 | Unknown Block "%s". Select a Tag supported by Grab. |
| `grab.014` | 來源對到兩個以上 3D 物件。請重新選取單一來源。 | The source matches more than one 3D object. Select a single source. |
| `grab.015` | 來源物件尚未寫入 UUID。請先跑 Nexus 寫入模型 Metadata。 | The source object does not have a UUID. Run Nexus — Write Model Metadata first. |
| `grab.016` | 家具 Tag 請選家具圖塊當來源。已停止，不寫入。 | For a furniture Tag, select a furniture Block as the source. Operation stopped; no changes were made. |
| `grab.017` | 已取消 Grab。 | Grab cancelled. |
| `grab.018` | 找不到選取的 Tag。請選取支援 Grab 的標籤。 | The selected Tag was not found. Select a Tag supported by Grab. |
| `grab.019` | （未命名） | (unnamed) |
| `grab.020` | 家具圖塊名稱格式不正確（%s）。請依 FF-01__Chair-1 格式改名。 | Invalid furniture Block name (%s). Rename it using the FF-01__Chair-1 format. |
| `grab.021` | 結構體不綁定 Tag，Grab 不寫入。請改選非結構體的來源。 | Structural objects are not bound to Tags. Grab made no changes. Select a nonstructural source. |
| `grab.022` | 無法確認家具屬於目前檔案。請選取出圖檔內的家具圖塊。 | The furniture could not be verified as local. Select a furniture block in the active drawing file. |

## Index

| id | 繁中 | English |
|---|---|---|
| `index.001` | 「TAG_ELEV_0」請用 Layout ID 寫目前頁圖號，Index 不寫入。 | Use Layout ID to write the current page's drawing number to "TAG_ELEV_0". Index made no changes. |
| `index.002` | 家具 Tag 請用 Grab 綁定，Index 不寫入。 | Use Grab to bind furniture Tags. Index made no changes. |
| `index.003` | 「%s」不是 Index 可用的標籤。請選取 Index 標籤。 | "%s" is not supported by Index. Select an Index Tag. |
| `index.004` | （未命名 View） | (unnamed View) |
| `index.005` | （未命名 Detail） | (unnamed Detail) |
| `index.006` | 已對到目標 View。 | Target View found. |
| `index.007` | 選取要綁定的 Index Tag（Esc 取消） | Select the Index Tag to bind (Esc to cancel) |
| `index.008` | 已綁定目標 View。 | Target View bound. |
| `index.009` | 「%s」請用 Laser 綁定，Index 不寫入。 | Use Laser to bind "%s". Index made no changes. |
| `index.010` | 「%s」請用 Grab 綁定，Index 不寫入。 | Use Grab to bind "%s". Index made no changes. |
| `index.011` | 「%s」是純手動標籤，不接受 Index 綁定。請手動填寫標籤。 | "%s" is a manual-only Tag and cannot be bound with Index. Fill in the Tag manually. |
| `index.012` | 「%s」不綁目標圖面，Index 不寫入。請選取 Index 標籤。 | "%s" does not bind to a target drawing. Index made no changes. Select an Index Tag. |
| `index.013` | 這個 Detail 對不到已登記 View。請先執行 Anchor Frame。 | This Detail does not match a registered View. Run Anchor Frame first. |
| `index.014` | 這個 Detail 對到兩個以上已登記 View。請選取只對應一個 View 的 Detail。 | This Detail matches more than one registered View. Select a Detail with a single matching View. |
| `index.015` | 目標 View 沒有合法的 lf_view_id。請先執行 Anchor Frame。 | The target View has no valid lf_view_id. Run Anchor Frame first. |
| `index.016` | 請在 Layout 執行 Index。 | Run Index on a Layout. |
| `index.017` | 已取消 Index。 | Index cancelled. |
| `index.018` | 沒有 Detail View 可綁定。請先在 Layout 建立 Detail。 | No Detail View to bind. Create a Detail on the Layout first. |

## 其他

| id | 繁中 | English |
|---|---|---|
| `other.001` | attr_Lock_不更新>寫入x或X | attr_Lock_Do not update > enter x or X |
| `other.002` | x為不更新 | x = Do not update |
| `other.003` | 不更新 | Do not update |
| `other.004` | 已載入 %s 份 Tag template。 | Loaded %s Tag templates. |
| `other.005` | 找不到 Tag template manifest：%s。請回報。 | Tag template manifest not found: %s. Report this issue. |
| `other.006` | 未知 schema_id：%s。應為 %s。請用支援此資料的版本開啟。 | Unknown schema_id: %s. Expected %s. Open with a compatible version of LoopFlow. |
| `other.007` | 微軟正黑體 | Microsoft JhengHei |
| `other.008` | 已讀取工作表 | Worksheet loaded. |
| `other.009` | 已寫入工作表 | Worksheet saved. |
| `other.010` | xlsx 沒有工作表 | The .xlsx file contains no worksheets. |
| `other.011` | 找不到第一張工作表路徑 | The first worksheet path was not found. |
| `other.012` | xlsx 缺少標題列或欄名列。請依範本修正字典後重新載入。 | The .xlsx file is missing a title row or column-name row. Correct the Dictionary using the template and reload it. |
| `other.013` | 一般 | General |
| `other.014` | 輸出目錄不存在，不建立。請先建立輸出資料夾。 | The output folder does not exist and will not be created. Create the output folder first. |
| `other.015` | 找不到 Dictionary 檔案 %s。不建立檔案。請確認檔案位置與內容後重試。 | Dictionary file %s was not found. No file was created. Check the file location and contents and retry. |
| `other.016` | 無法讀取 xlsx：%s。請確認檔案位置與內容後重試。 | Could not read the .xlsx file: %s. Check the file location and contents and retry. |
| `other.017` | 無法寫入 xlsx：%s。請確認寫入權限與檔案占用情形。 | Could not write the .xlsx file: %s. Check write access and whether the file is in use. |

## Laser

| id | 繁中 | English |
|---|---|---|
| `laser.001` | 家具 Tag 請用 Grab 綁定，Laser 不寫入。 | Use Grab to bind furniture Tags. Laser made no changes. |
| `laser.002` | 「%s」不是 Laser 可用的標籤。請選取支援 Laser 的標籤。 | "%s" is not supported by Laser. Select a Tag supported by Laser. |
| `laser.003` | 選取要綁定的 Laser Tag（Esc 取消） | Select the Laser Tag to bind (Esc to cancel) |
| `laser.004` | （無圖層） | (no layer) |
| `laser.005` | 多個重疊物件，請選要標註的來源 | Multiple objects overlap here. Choose the source to tag. |
| `laser.006` | 「%s」請用 Grab 綁定，Laser 不寫入。 | Use Grab to bind "%s". Laser made no changes. |
| `laser.007` | 「%s」是純手動標籤，不接受 Laser 綁定。請手動填寫標籤。 | "%s" is a manual-only Tag and cannot be bound with Laser. Fill in the Tag manually. |
| `laser.008` | 「%s」請用 Index 綁定，Laser 不寫入。 | Use Index to bind "%s". Laser made no changes. |
| `laser.009` | 「%s」不綁模型來源，Laser 不寫入。請選取支援 Laser 的標籤。 | "%s" does not bind to a model source. Laser made no changes. Select a Tag supported by Laser. |
| `laser.010` | 已取消 Laser。 | Laser cancelled. |
| `laser.011` | 這一點不在任何已登記的 View 框內。請先執行 Anchor Frame。 | This point is not inside any registered View frame. Run Anchor Frame first. |
| `laser.012` | View 框沒有合法的固定 transform。請重新執行 Anchor Frame。 | The View frame has no valid fixed transform. Run Anchor Frame again. |
| `laser.013` | 射線沒有打到帶 UUID 的 3D 物件。請對準已寫入身分的模型物件再試。 | The ray did not hit a 3D object with a UUID. Aim at a model object with an assigned ID and retry. |
| `laser.014` | 射線命中沒有物件 ID。請對準已寫入身分的模型物件再試。 | The object hit by the ray has no object ID. Aim at a model object with an assigned ID and retry. |
| `laser.015` | 這一點落在 %s 個重疊的 View 框內。請改點 View 框不重疊的位置。 | This point is inside %s overlapping View frames. Pick a point outside the overlap. |
| `laser.016` | 已畫出射線。沒打到帶 UUID 的 3D 物件。請到 3D 視窗查看。 | Ray drawn. It did not hit a 3D object with a UUID. Check the 3D viewport. |
| `laser.017` | 結構體不綁定 Tag，Laser 不寫入。請改選非結構體的來源。 | Structural objects are not bound to Tags. Laser made no changes. Select a nonstructural source. |
| `laser.018` | 多張平面圖重疊，請選要用的 Anchor Frame | Several plan views overlap. Choose the Anchor Frame to use. |
| `laser.019` | （未命名） | (unnamed) |

## Layout ID

| id | 繁中 | English |
|---|---|---|
| `layout_id.001` | 圖框已就緒，但尚未設定系列起點，因此未執行。 / 請將每個系列的第一頁按照下列規則命名： / **圖類別__圖號__圖名 / **IN__101.01__一樓平面圖 / **A__101__一樓平面圖 /  / --- / 1. ** 作為自動編號起點，勿刪 / 2. ** 之間的頁面為同一系列 / 3. ** 頁面之外的Layout名稱，只需要填寫圖名 / 4. // 頁面不參與自動編號，但仍需使用相同命名格式規範 / 5. 圖號、圖名 的編號與命名可以從Layout列表手動調整 / 　經由自動編號寫入圖框中，不可直接修改圖框內容 / --- /  / Sample / **IN__101.01__一樓平面圖 / 二樓平面圖 / 三樓平面圖 / **IN__201.01__立面圖1 / 立面圖2 / //S__901__結構平面圖 /  / （Layout自動編號如下） / **IN__101.01__一樓平面圖 / IN__101.02__二樓平面圖 / IN__101.03__三樓平面圖 / **IN__201.01__立面圖1 / IN__201.02__立面圖2 / //S__901__結構平面圖 | Title blocks are ready, but no series start has been set, so nothing was processed. / Name the first page of each series as follows: / **DrawingType__DrawingNumber__DrawingName / **IN__101.01__First Floor Plan / **A__101__First Floor Plan /  / --- / 1. ** marks the start of an auto-numbered series; do not remove it / 2. Pages between two ** markers belong to the same series / 3. For Layouts outside a ** series, enter only the drawing name / 4. Pages beginning with // are not auto-numbered, but must use the same naming format / 5. Drawing numbers and names can be edited in the Layout list / 　Auto-numbering writes them to the title block; do not edit the title block directly / --- /  / Example / **IN__101.01__First Floor Plan / Second Floor Plan / Third Floor Plan / **IN__201.01__Elevation 1 / Elevation 2 / //S__901__Structural Plan /  / Result after automatic numbering / **IN__101.01__First Floor Plan / IN__101.02__Second Floor Plan / IN__101.03__Third Floor Plan / **IN__201.01__Elevation 1 / IN__201.02__Elevation 2 / //S__901__Structural Plan |
| `layout_id.002` | 原始名稱 | Original name |
| `layout_id.003` | 修改後名稱 | New name |
| `layout_id.004` | 狀態 | Status |
| `layout_id.005` | 圖框已鎖定 | Title block locked |
| `layout_id.006` | 這一頁沒有圖框 | This page has no title block |
| `layout_id.007` | 這一頁有 %s 個圖框，無法決定身分 | This page has %s title blocks, so its identity cannot be determined |
| `layout_id.008` | 沒有可寫入的 Layout 頁。請確認每一頁只有一個已登錄的圖框。 | No Layout pages to write. Make sure each page has exactly one registered title block. |
| `layout_id.009` | 沒有可寫入的 Layout 頁。請檢查圖框與頁名後重跑 Layout ID。 | No Layout pages to write. Check the title frames and page names and rerun Layout ID. |
| `layout_id.010` | 這份檔案沒有可編號的 Layout 頁。請檢查圖框與頁名後重跑 Layout ID。 | This file has no Layout pages that can be numbered. Check the title frames and page names and rerun Layout ID. |
| `layout_id.011` | 系列起點 | Series start |
| `layout_id.012` | 手動頁，不編號 | Manual page; not numbered |
| `layout_id.013` | 重複的系列起點，已接續目前系列 | Duplicate series start; continuing the current series |
| `layout_id.014` | Layout ID 核對清單 | Layout ID review list |
| `layout_id.015` | 已寫入 %s 頁圖號；新建 %s 個 Sheet 身分，改名 %s 頁。 | Wrote drawing numbers to %s pages; created %s Sheet IDs and renamed %s pages. |
| `layout_id.016` | 沒有登錄的圖框（未登錄圖塊：%s） | No registered title block (unregistered Blocks: %s) |
| `layout_id.017` | …另有 %s 頁。 | …and %s more pages. |
| `layout_id.018` | 頁序中還沒有系列起點，未編號 | No series start appears before this page, so it was not numbered |
| `layout_id.019` | 圖號 %s → %s | Drawing number: %s → %s |
| `layout_id.020` | 圖名 %s → %s | Drawing name: %s → %s |
| `layout_id.021` | 跳過：%s | Skipped: %s |
| `layout_id.022` | 這份檔案沒有 Layout 分頁。請先建立 Layout 頁。 | This file has no Layout tabs. Create a Layout page first. |
| `layout_id.023` | 已取消 Layout ID，未寫入。 | Layout ID cancelled. No changes were made. |
| `layout_id.024` | 跳過 %s 頁，詳見報告。 | Skipped %s pages. See the report for details. |
| `layout_id.025` | 頁名是空的 | Page name is blank |
| `layout_id.026` | 手動頁格式不正確，需 //圖類別__圖號__圖名 | Invalid manual-page format. Use //DrawingType__DrawingNumber__DrawingName. |
| `layout_id.027` | 這些頁的頁名沒有改成新圖號：%s。請檢查頁名是否重複後重跑 Layout ID。 | These page names were not changed to the new drawing number: %s. Check for duplicate page names and rerun Layout ID. |
| `layout_id.028` | 圖號重複：%s（要修改請按取消返回） | Duplicate drawing number: %s (press Cancel to go back and fix it) |

## Anchor Frame

| id | 繁中 | English |
|---|---|---|
| `anchor_frame.001` | 天花 | Ceiling |
| `anchor_frame.002` | 已登記 View。 | View registered. |
| `anchor_frame.003` | 輸入框線外擴距離 | Enter frame offset distance |
| `anchor_frame.004` | 請恰好選一個 Text Dot，或一個與剖面同名的圖塊。已停止，不寫入。 | Select exactly one Text Dot, or one block with the section name. Operation stopped; no changes were made. |
| `anchor_frame.005` | Text Dot 沒有文字。請輸入剖面名稱。 | The Text Dot is blank. Enter the section name. |
| `anchor_frame.006` | 選到了多個既有框。請只選一個框再試。 | Multiple frames selected. Select only one frame and try again. |
| `anchor_frame.007` | 沒有可用的剖面幾何。請重新選取剖面物件與文字點。 | No usable section geometry was found. Reselect the section geometry and Text Dot. |
| `anchor_frame.008` | 無法計算剖面範圍。請重新選取剖面物件與文字點。 | The section bounds could not be calculated. Reselect the section geometry and Text Dot. |
| `anchor_frame.009` | 找不到與 Clipping Plane 相交的 3D 模型。請確認剖切位置再試。 | No 3D model intersects the Clipping Plane. Check the section position and retry. |
| `anchor_frame.010` | 計算出的 View transform 不合法。請回報。 | The calculated View transform is invalid. Report this issue. |
| `anchor_frame.011` | 找不到符合「%s」的剖切面。請核對名稱後重跑 Anchor Frame。 | No Clipping Plane matches "%s". Check the name and rerun Anchor Frame. |
| `anchor_frame.012` | 「%s」符合 %s 個剖切面。請改用唯一的完整名稱。 | "%s" matches %s Clipping Planes. Use a unique full name. |
| `anchor_frame.013` | 已取消登記 View。 | View registration cancelled. |
| `anchor_frame.014` | 天花圖面生成方式 | Ceiling drawing generation method |
| `anchor_frame.015` | Rhino 8｜由 _ClippingDrawings 生成，並手動水平翻轉圖面 | Rhino 8 — Generated with _ClippingDrawings, then manually flipped horizontally |
| `anchor_frame.016` | Rhino 9｜由 _ClippingDrawings 以 Reflected 投影生成 | Rhino 9 — Generated with _ClippingDrawings using Reflected projection |
| `anchor_frame.017` | 剖切面對應到多個框。請核對原框後重跑 Anchor Frame。 | Multiple frames match this Clipping Plane. Check the original frame and rerun Anchor Frame. |
| `anchor_frame.018` | 無法更新原框。請檢查框線與圖層是否鎖定後重試。 | The original frame could not be updated. Check for a locked frame or layer and try again. |
| `anchor_update.001` | 已更新 %s 個 Anchor Frame。 | Updated %s Anchor Frames. |
| `anchor_update.003` | 「%s」的剖切面已不存在。請重新登記 Anchor Frame。 | The Clipping Plane for "%s" is missing. Register the section again with Anchor Frame. |
| `anchor_update.004` | 「%s」找不到唯一的 2D 剖面。請核對剖面名稱後再試。 | No unique 2D section matches "%s". Check the section name and try again. |
| `anchor_update.005` | 「%s」的剖切面未切到模型。請核對剖切位置後重新登記。 | The Clipping Plane for "%s" misses the model. Check its position and register again. |
| `anchor_update.006` | 「%s」無法沿用原對位。請重跑 Anchor Frame。 | The alignment for "%s" cannot be reused. Rerun Anchor Frame. |
| `anchor_update.007` | 目前在圖頁空間。請切到 2D 模型空間再試。 | A Layout is active. Switch to 2D model space and try again. |
| `anchor_update.008` | 沒有既有框。請先執行 Anchor Frame。 | No frames found. Run Anchor Frame first. |
| `anchor_update.009` | 沒有可更新的框。請依下列提示處理。 | No frames could be updated. Follow the steps below. |
| `anchor_update.010` | 「%s」無法確認是圖 A 或圖 B，已略過。請在目標圖重跑 Anchor Frame。 | Skipped "%s" because the frame could belong to drawing A or B. Run Anchor Frame on the intended drawing. |
| `anchor_update.011` | 「%s」是舊框，無法得知原本的外擴，已改用 %s。要換距離請重跑 Anchor Frame。 | "%s" is an older frame with no recorded margin, so %s was used. Rerun Anchor Frame to change it. |
| `anchor_update.012` | 「%s」的剖面沒有線稿。請附加 3D 檔，再選取剖切面執行 UpdateClippingDrawings。 | The section "%s" has no linework. Attach the 3D file, select the Clipping Plane, and run UpdateClippingDrawings. |

## Data Viewer

| id | 繁中 | English |
|---|---|---|
| `data_viewer.001` | 找不到物件。請重新選取物件。 | Object not found. Select the object again. |
| `data_viewer.002` | 已結束檢視。 | Viewer closed. |
| `data_viewer.003` | 已檢視 %s 個物件。 | Viewed %s objects. |
| `data_viewer.004` | （缺） | (missing) |
| `data_viewer.005` | 專案設定尚未寫入 schema，仍可查看物件欄位。 | The project schema has not been written yet, but object fields can still be viewed. |
| `data_viewer.006` | 這個物件沒有 UserText。 | This object has no UserText. |
| `data_viewer.007` | 圖層：%s | Layer: %s |
| `data_viewer.008` | 名稱：%s | Name: %s |
| `data_viewer.009` | 專案：%s | Project: %s |
| `data_viewer.010` | 專案 schema 不完整：schema_id=%s，schema_version=%s。請用支援此資料的版本開啟。 | The project schema is incomplete: schema_id=%s, schema_version=%s. Open with a compatible version of LoopFlow. |
| `data_viewer.011` | 未知 schema_id：%s。專案設定應為 %s。請用支援此資料的版本開啟。 | Unknown schema_id: %s. Expected %s in the project settings. Open with a compatible version of LoopFlow. |
| `data_viewer.012` | 圖塊：%s | Block: %s |
| `data_viewer.013` | 文件 schema：%s %s | Document schema: %s %s |
| `data_viewer.014` | 文件 schema：%s | Document schema: %s |
| `data_viewer.015` | 字典名稱：%s | Dictionary name: %s |
| `data_viewer.016` | 缺值：%s | Missing values: %s |
| `data_viewer.017` | 殘留（不屬 2.0）：%s | Legacy fields (not part of 2.0): %s |
| `data_viewer.018` | 未知 schema_version：%s 的 %s。請用支援此資料的版本開啟。 | Unknown schema_version: %s for %s. Open with a compatible version of LoopFlow. |
| `data_viewer.019` | 來源：物件名稱（舊檔相容） | Source: object name (legacy-file compatibility) |
| `data_viewer.020` | 覆寫（字典預設 %s） | Override (Dictionary default: %s) |
| `data_viewer.021` | 字典找不到 Type %s。 | Type %s was not found in the Dictionary. |
| `data_viewer.022` | 來源：舊 key %s | Source: legacy key %s |

## Sync Worksession

| id | 繁中 | English |
|---|---|---|
| `sync_worksession.001` | 已停止 Worksession 監看。 | Worksession monitoring stopped. |
| `sync_worksession.002` | Worksession 更新未成功，稍後再試。上一份參照未改動。 | The Worksession could not be updated. Try again later. The previous reference was left unchanged. |
| `sync_worksession.003` | 請先把檔案存到磁碟，再開始監看同資料夾的 .3dm。 | Save the file to disk before monitoring other .3dm files in the same folder. |
| `sync_worksession.004` | 偵測到檔案變動：%s | File change detected: %s |
| `sync_worksession.005` | 已更新 Worksession 參照。 | Worksession reference updated. |
| `sync_worksession.006` | 已開始監看：%s（延遲 %s 秒） | Monitoring started: %s (%s-second delay) |
| `sync_worksession.007` | 無法監看「%s」（%s）。請檢查資料夾後重試。 | Cannot monitor "%s" (%s). Check the folder and retry. |
| `sync_worksession.008` | 監看資料夾已變更，改監看：%s（延遲 %s 秒） | Monitoring folder changed to: %s (%s-second delay) |
| `sync_worksession.009` | 參照檔還在寫入或暫時讀不到：%s。寫完會自動更新；若一直沒有更新，請確認檔案還在原位置。 | Reference files are still being saved or cannot be read: %s. They will update when saving finishes. If they do not, check that the files have not been moved. |
| `sync_worksession.010` | Worksession 更新後少了參照檔：%s。請用 Worksession 指令重新附加。 | The Worksession lost these reference files during the update: %s. Attach them again with the Worksession command. |

## Foundation

| id | 繁中 | English |
|---|---|---|
| `foundation.001` | 已讀取 JSON | JSON loaded. |
| `foundation.002` | 輸出目錄不存在，不建立正式檔。請先建立輸出資料夾。 | The output folder does not exist, so the final file was not created. Create the output folder first. |
| `foundation.003` | 已寫入 %s | Wrote %s. |
| `foundation.004` | JSON 根物件必須是 object。請從備份還原檔案。 | The JSON root must be an object. Restore the file from a backup. |
| `foundation.005` | 找不到要複製的檔案。請確認檔案位置與內容後重試。 | The file to copy was not found. Check the file location and contents and retry. |
| `foundation.006` | 找不到 JSON：%s。請確認檔案位置與內容後重試。 | JSON file not found: %s. Check the file location and contents and retry. |
| `foundation.007` | 無法寫入檔案：%s。請確認寫入權限與檔案占用情形。 | Could not write the file: %s. Check write access and whether the file is in use. |
| `foundation.008` | 無法讀取 JSON：%s。請確認檔案位置與內容後重試。 | Could not read the JSON file: %s. Check the file location and contents and retry. |
| `foundation.009` | 無法讀取來源：%s。請確認檔案位置與內容後重試。 | Could not read the source: %s. Check the file location and contents and retry. |
| `foundation.010` | 使用內建進階設定 | Using built-in advanced settings. |
| `foundation.011` | 未知語系：%s | Unknown language: %s |
| `foundation.012` | 使用專案設定資料夾的 log 路徑 | Using the log path from the project-settings folder. |
| `foundation.013` | 已寫入 log | Log written. |
| `foundation.014` | 使用指定 log 路徑 | Using the specified log path. |
| `foundation.015` | 寫入 log 失敗：%s。請確認寫入權限與檔案占用情形。 | Could not write the log: %s. Check write access and whether the file is in use. |
| `foundation.016` | 未知結果狀態：%s | Unknown result status: %s |
| `foundation.017` | 未知 schema_id：%s。請用支援此資料的版本開啟。 | Unknown schema_id: %s. Open with a compatible version of LoopFlow. |
| `foundation.018` | 未知 schema_version：%s 的 %s（目前為 %s）。請用支援此資料的版本開啟。 | Unknown schema_version: %s for %s (current: %s). Open with a compatible version of LoopFlow. |
| `foundation.019` | 暫存檔讀回後內容不符，未替換 %s。請回報。 | The temporary file did not read back correctly, so %s was not replaced. Report this issue. |

## 路徑與工作資料夾

| id | 繁中 | English |
|---|---|---|
| `paths.001` | 目前不在 Rhino 內，無法取得 .3dm 位置。不修改檔案。請在 Rhino 開啟專案後重試。 | Rhino is not available, so the .3dm location cannot be determined. Open the project in Rhino and retry. |
| `paths.002` | 請先把這份檔案存成 .3dm。工作資料夾就是 .3dm 所在的資料夾；尚未存檔就沒有資料夾，無法建立設定、字典位置與 %s。 | Save this file as a .3dm first. The working folder is the folder containing the .3dm file; without it, settings, the Dictionary location, and %s cannot be created. |
| `paths.003` | 已確認 Dictionary 檔名 | Dictionary filename confirmed |
| `paths.004` | 已確認檔案所在資料夾 | File folder confirmed |
| `paths.005` | 已解析 .3dm 工作資料夾 | .3dm working folder resolved |
| `paths.006` | 已解析 Registry 路徑 | Registry path resolved |
| `paths.007` | Dictionary 檔名不能空白。請在 Nexus 選單 2 選取與 .3dm 同層的正式字典。 | The Dictionary filename cannot be blank. Use Nexus menu 2 to select the project Dictionary beside the .3dm. |
| `paths.008` | 字典檔名含無效字元。請重新命名後再選取。 | The Dictionary filename contains invalid characters. Rename the file and select it again. |
| `paths.009` | 不能把匯出檔當正式 Dictionary。請在 Nexus 選單 2 選取與 .3dm 同層的正式字典。 | An export file cannot be used as the project Dictionary. Use Nexus menu 2 to select the project Dictionary beside the .3dm. |
| `paths.010` | 已解析 %s 資料夾 | %s folder resolved |
| `paths.011` | 缺少專案名稱，停止解析 Registry。請先跑 Nexus 選單 2 填專案名稱。 | Project name is missing, so the Registry cannot be resolved. Run Nexus menu 2 and enter the project name first. |
| `paths.012` | 專案名稱含無效字元或路徑。請在 Nexus 選單 2 改用單一名稱。 | The project name contains invalid characters or a path. Enter a single name in Nexus option 2. |
| `paths.013` | 請只輸入檔名。完整路徑須先知道 .3dm 所在資料夾。 | Enter a filename only. The full path cannot be resolved until the .3dm folder is known. |
| `paths.014` | Dictionary 須和 .3dm 同一層，不能放在子資料夾。請在 Nexus 選單 2 選取與 .3dm 同層的正式字典。 | The Dictionary must be in the same folder as the .3dm, not a subfolder. Use Nexus menu 2 to select the project Dictionary beside the .3dm. |
| `paths.015` | 請只輸入檔名，不可含資料夾路徑。 | Enter a filename only, without a folder path. |
| `paths.016` | Dictionary 必須是 .xlsx 檔。請在 Nexus 選單 2 選取與 .3dm 同層的正式字典。 | The Dictionary must be an .xlsx file. Use Nexus menu 2 to select the project Dictionary beside the .3dm. |
| `paths.017` | 字典位置不符（%s）。請改選 %s 裡的字典。 | The selected Dictionary is outside the project (%s). Choose one in %s. |

## 專案設定

| id | 繁中 | English |
|---|---|---|
| `project_config.001` | 已讀取專案設定 | Project settings loaded. |
| `project_config.002` | 已更新專案設定 | Project settings updated. |
| `project_config.003` | 尚無專案設定檔 | No project settings file exists yet. |
| `project_config.004` | %s 內容不是設定物件。請從備份還原檔案。 | %s does not contain a settings object. Restore the file from a backup. |
| `project_config.005` | %s 無法解析：%s。請從備份還原檔案。 | Could not parse %s: %s. Restore the file from a backup. |
| `project_config.006` | 無法寫入 %s：%s 設定沒有變動，請等雲端同步結束後再試。 | Could not write %s: %s Settings were not changed. Wait for cloud sync to finish and try again. |

## Rhino 平台訊息

| id | 繁中 | English |
|---|---|---|
| `rhino.001` | 已連接 Rhino 文件。live adapter 尚未實機驗證。 | Connected to the Rhino document. The live adapter has not yet been tested in Rhino. |
| `rhino.002` | 沒有作用中的 Rhino 文件。請在 Rhino 開啟專案後重試。 | No active Rhino document. Open the project in Rhino and retry. |
| `rhino.003` | 已連接 Rhino 文件。 | Connected to the Rhino document. |
| `rhino.004` | 無法載入 Rhino。請在 Rhino 開啟專案後重試。 | Could not load Rhino. Open the project in Rhino and retry. |
| `rhino.005` | 無法建立目錄文字 | Could not create drawing-index text |
| `rhino.006` | 封閉框至少需要 3 點 | A closed boundary needs at least 3 points |
| `rhino.007` | 目前不在 Rhino 內：%s。請在 Rhino 開啟專案後重試。 | Rhino is not available: %s. Open the project in Rhino and retry. |
| `rhino.008` | 未知圖層：%s | Unknown layer: %s |
| `rhino.009` | 未知物件：%s | Unknown object: %s |
| `rhino.010` | 已還原 Rhino 視圖狀態 | Rhino view state restored |
| `rhino.011` | 指令未回傳 Result，已還原 Rhino 狀態。請回報。 | The command returned no Result. Rhino state was restored. Report this issue. |
| `rhino.012` | 還原時找不到 %s 個快照物件，其餘狀態已寫回。請回報。 | %s objects from the snapshot could not be found during restore. All other state was restored. Report this issue. |
| `rhino.013` | 無法記錄 Rhino 狀態（%s）。請回報。 | Could not capture Rhino state (%s). Please report this issue. |
| `rhino.014` | 執行中發生錯誤（%s）。請回報。 | The command failed (%s). Please report this issue. |

## 共用彈窗與按鈕

| id | 繁中 | English |
|---|---|---|
| `prompts.001` | 選擇介面語言 / Choose interface language | Choose interface language / 選擇介面語言 |
| `prompts.002` | Document 按鈕右鍵切換語言介面 (LFLanguage) / Right-click Document to switch the UI (LFLanguage) | Right-click Document to switch the UI (LFLanguage) |
| `prompts.003` | 複製 Layout | Duplicate Layout |
| `prompts.004` | Index 綁定 | Index binding |
| `prompts.005` | 點選要查看的物件（Enter／Esc 結束） | Select objects to inspect (Enter or Esc to finish) |
| `prompts.006` | 選取圖塊（Esc 取消） | Select a Block (Esc to cancel) |
| `prompts.007` | 在目標 Detail 內點一下（Esc 取消） | Click inside the target Detail (Esc to cancel) |
| `prompts.008` | 框選剖面圖塊，或框選剖面物件與對應的 Text Dot（Esc 取消） | Window-select the section block, or the section objects and matching Text Dot (Esc to cancel) |
| `prompts.009` | 選取目錄定位點（獨立 Point，Esc 取消） | Select a drawing-index anchor (standalone Point; Esc to cancel) |
| `prompts.010` | 選取封閉曲線，按 Enter 完成 | Select closed curves, then press Enter |
| `prompts.011` | 可按住 Ctrl 或 Shift 一次選多頁。選取列會反白。 | Hold Ctrl or Shift to select multiple pages. Selected rows highlight. |
| `prompts.012` | 輸入圖名或圖號搜尋 | Type a drawing name or number to search |
| `prompts.013` | 這些圖塊還沒登錄為圖框。請勾選真正的圖框；沒勾選的會略過，不會寫入圖號。 | These Blocks are not registered as title blocks. Select the actual title blocks. Unselected Blocks will be skipped and will not receive drawing numbers. |
| `prompts.014` | Shift 連選、Ctrl 加選或取消選取。選取列會反白。未選的不納入；新增頁不會自動加入既有目錄。 | Use Shift to select a range, or Ctrl to add or remove items. Selected rows are highlighted. Unselected pages are excluded, and new pages are not added to an existing drawing index automatically. |
| `prompts.015` | 全選 | Select all |
| `prompts.016` | 清除選取 | Clear selection |
| `prompts.017` | 請在 Layout 執行 Grab。 | Run Grab on a Layout. |
| `prompts.018` | 點擊位置不在任何 Detail 內。請在目標 Detail 內點一下。 | The click point is not inside any Detail. Click inside the target Detail. |
| `prompts.019` | 請在 Layout 執行 Laser。 | Run Laser on a Layout. |
| `prompts.020` | 關閉 | Close |
| `prompts.021` | 距離不可小於 %s。請重新輸入距離。 | Distance cannot be less than %s. Enter a valid distance. |
| `prompts.022` | 請先選一個 Detail。 | Select a Detail first. |
| `prompts.023` | 頁序 | Page order |
| `prompts.024` | 頁名 | Page name |
| `prompts.025` | 確定 | OK |
| `prompts.026` | 所有檔案 | All files |
| `prompts.027` | 文字檔 | Text files |

## AI 入口

AI 透過 `loopflow.ai` 執行指令時回傳的句子，不出現在視窗。

| id | 繁中 | English |
|---|---|---|
| `ai.001` | 需要先回答下列問題，尚未寫入。 | Answer the questions below first. Nothing was written. |
| `ai.002` | 沒有這些答案名稱：%s。可用的名稱：%s。 | Unknown answer names: %s. Available names: %s. |
| `ai.003` | 沒有「%s」。可用：%s。 | "%s" does not exist. Available: %s. |
| `ai.004` | 選擇介面語言。 | Choose the interface language. |
| `ai.005` | 找不到 AI 說明檔。請重新安裝 LoopFlow。 | The AI guide is missing. Reinstall LoopFlow. |
| `ai.006` | 沒有「%s」這個選項。 | "%s" is not one of the options. |
| `ai.007` | 這個視窗不能由 AI 代答，請使用者自己執行指令。 | AI cannot answer this window. Ask the user to run the command. |
| `ai.008` | 已取消，未寫入。 | Cancelled. Nothing was written. |
| `ai.009` | 檔案裡沒有編號「%s」的物件。 | No object with ID "%s" in this file. |
| `ai.010` | 封閉曲線的物件編號，可給多個。 | Object IDs of closed curves; more than one is allowed. |
| `ai.011` | 將把編號、類型、空間與高程寫入 %s 個物件。要繼續嗎？ | This writes IDs, types, spaces, and elevations to %s objects. Continue? |
| `ai.012` | 這些物件跨在多個空間。請各指定一個空間，再執行一次寫入。 | These objects touch more than one space. Assign one space to each, then run write again. |
| `ai.013` | 將發布專案「%s」，來源檔 %s。2D 圖面會改用這份資料。要繼續嗎？ | This publishes project "%s" from %s, and 2D drawings will use this data. Continue? |
| `ai.014` | Layout 頁名。 | Layout page name. |
| `ai.015` | 這些圖塊還沒登錄為圖框。請列出真正的圖框；都不是就給空清單。 | These Blocks are not registered as title blocks. List the actual title blocks, or give an empty list if none are. |
| `ai.016` | 將依下表改寫圖號、圖名與頁名。要繼續嗎？ | This rewrites drawing numbers, drawing names, and page names as listed below. Continue? |
| `ai.017` | 要綁定的 Tag 物件編號。 | Object ID of the Tag to bind. |
| `ai.018` | 來源物件的編號。可請使用者在 Rhino 選取來源，再讀取選取的物件。 | Object ID of the source. You can ask the user to select it in Rhino, then read the selection. |
| `ai.019` | 要標註的位置，2D 模型座標 [x, y]。也可用 page_point 給 Layout 紙面座標。 | Point to tag, as 2D model coordinates [x, y]. You can also give Layout paper coordinates with page_point. |
| `ai.020` | 要指向的 Detail。 | Detail to point to. |
| `ai.021` | 要列入圖目錄的 Layout 頁，依序排列。 | Layout pages to include in the drawing index, in order. |
| `ai.022` | 圖目錄要執行的動作。 | Drawing index action to run. |
| `ai.023` | 將依下列內容產生圖目錄文字。要繼續嗎？ | This creates the drawing index text listed below. Continue? |
| `ai.024` | 是否監看 3D 檔，存檔後自動更新參照？ | Watch the 3D files and refresh references after each save? |
| `ai.025` | 已經在監看。 | Already watching. |
| `ai.026` | 目前沒有在監看。 | Not watching. |
| `ai.027` | 剖面圖塊的編號；若剖面已炸開，給全部線與填充，加上對應的 Text Dot。 | Object ID of the section block. If the section is exploded, give all its curves and hatches plus the matching Text Dot. |
| `ai.028` | 定位點的物件編號，須是獨立的 Point。 | Object IDs of the anchors. They must be standalone Points. |
| `ai.030` | 要執行哪一步？ | Which step should run? |
| `ai.029` | 要查看的物件編號，可給多個。 | Object IDs to inspect; more than one is allowed. |
| `ai.031` | 這是 AI 透過 MCP 執行的指令，已停止，什麼都沒改。AI 請不要用命令列執行 LF 指令；改用 Rhino 的 Python 3 執行下面這段，讀完說明再繼續。 | This command was run by an AI through MCP. It stopped and nothing was changed. AI: do not run LF commands on the command line. Run the code below in Rhino's Python 3 and read the guide before you continue. |
| `ai.032` | 沒有「%s」這份說明。可用：%s。 | There is no guide named "%s". Available: %s. |

## 尚未實作

| id | 繁中 | English |
|---|---|---|
| `runners.001` | 這是 2.0 測試入口「%s」，功能尚未實作（%s）。請回報。 | This is the 2.0 test entry point "%s"; the feature is not implemented yet (%s). Report this issue. |
| `runners.002` | 待排程 | To be scheduled |

## 物件身分與設定搬移

| id | 繁中 | English |
|---|---|---|
| `identity_map.001` | 已發布的物件身分對照版本無效。 | Invalid published identity map version. |
| `identity_map.002` | 已發布的物件身分對照格式無效。 | Invalid published identity map format. |
| `identity_map.003` | 已發布的物件身分對照含無效 GUID 或 UUID。 | The published identity map contains an invalid GUID or UUID. |
| `identity_map.004` | 已發布的物件身分對照含重複 UUID。 | The published identity map contains duplicate UUIDs. |
| `identity_map.005` | 已發布的物件身分對照含無效歷史 UUID。 | The published identity map contains invalid historical UUIDs. |
| `identity_map.006` | 已發布的物件身分對照與歷史 UUID 不一致。 | The published map does not match the UUID history. |
| `identity_map.007` | 正式 Registry 的專案身分不符。 | The primary Registry belongs to another project. |
| `identity_map.008` | 正式 Registry 的 extension 格式無效。 | Invalid primary Registry extension format. |
| `identity_map.009` | 正式 Registry 物件清單無效。 | Invalid primary Registry object list. |
| `identity_map.010` | 正式 Registry 物件與身分對照不一致。 | The primary Registry objects do not match the identity map. |
| `identity_map.011` | 模型物件的 LoopFlow UUID 重複。 | Model objects share a LoopFlow UUID. |
| `identity_map.012` | 無法讀取正式 Registry：%s | Cannot read the primary Registry: %s |
| `identity_map.013` | 模型物件缺少有效的 LoopFlow UUID。 | A model object lacks a valid LoopFlow UUID. |
| `identity_map.014` | 新物件沿用了已發布或已退役的 UUID。 | A new object reuses a published or retired UUID. |
| `identity_map.015` | 物件 %s 的 LoopFlow UUID 與已發布身分不符。 | The LoopFlow UUID of object %s differs from its published ID. |
| `config_move.001` | 無法讀取舊設定資料夾（%s）。請檢查存取權限後再試。 | Cannot read the old settings folder (%s). Check access permissions and retry. |
| `config_move.002` | 舊設定搬移失敗（%s）。請核對兩個資料夾後再試。 | Moving the old settings failed (%s). Check both folders and retry. |
| `config_move.003` | 目標已有同名項目 %s。請備份並核對兩份設定後再試。 | The destination already contains %s. Back up and compare both settings before retrying. |

## 開發工具

| id | 繁中 | English |
|---|---|---|
| `sample_check.001` |  還有 %s 處 |  and %s more |
| `sample_check.002` | 文件仍有環境設定 %s。應只在 %s\%s\%s，不寫進 .3dm。 | Document setting %s belongs only in %s/%s/%s, not in the .3dm. |
| `sample_check.003` | 文件 | Document |
| `sample_check.004` | 文件有未預期的 UserText：%s。 | Unexpected document UserText: %s. |
| `sample_check.005` | 文件 | Document |
| `sample_check.006` | 檔案 | File |
| `sample_check.007` | %s 無法解析：%s。 | Cannot parse %s: %s. |
| `sample_check.008` | %s 內容不是設定物件。 | Invalid settings in %s. |
| `sample_check.009` | 沒有 %s。上傳前請先跑 Nexus 選單 2 寫入專案名稱與 schema。 | Missing %s. Run Nexus option 2 to set up the project before upload. |
| `sample_check.010` | 專案 schema_version 無法解析：%s。 | Cannot read project schema_version: %s. |
| `sample_check.011` | 專案 schema_id 應為 %s，實際為 %s。 | Expected project schema_id %s, found %s. |
| `sample_check.012` | 不能把匯出檔當正式 Dictionary：%s。 | An exported file cannot serve as the Dictionary: %s. |
| `sample_check.013` | 找不到 Dictionary %s。請放在 .3dm 同一層。 | Dictionary %s not found. Place it beside the .3dm. |
| `sample_check.014` | 尚未發布 Registry。範例若要示範發布結果，請先跑發布。 | No Registry published. Publish first to demonstrate published data. |
| `sample_check.015` | 工作資料夾仍有舊的 exchange\。2.0 只用 %s。 | The old exchange folder remains. Version 2.0 uses only %s. |
| `sample_check.016` | 物件殘留尺寸／數量欄 %s。2.0 不寫這些欄。 | Obsolete dimension or quantity field: %s. |
| `sample_check.017` | 物件仍有 1.x／過渡 UserText %s。 | Legacy object UserText: %s. |
| `sample_check.018` | 圖塊仍有舊顯示欄 %s。應改為 lf_*（可跑 D08 清除實例舊欄）。 | Old block display field %s. Use D08 to migrate to lf_*. |
| `sample_check.019` | 鎖定欄仍是舊名字 %s。應為 lf_00_lock_state。 | Old lock field %s. Use lf_00_lock_state. |
| `sample_check.020` | 物件有禁止欄 %s。2.0 不算尺寸／數量，也不處理 _CB.*。 | Unsupported object field %s. Version 2.0 excludes dimensions, quantities and _CB.*. |
| `sample_check.021` | 未列入 2.0 契約的 lf_ 欄：%s。 | Unrecognized lf_ field: %s. |
| `sample_check.022` | 圖塊仍有舊顯示欄 %s。 | Old block display field: %s. |
| `sample_check.023` | 圖層有未預期 UserText %s。 | Unexpected layer UserText: %s. |
| `sample_check.024` | G01 範例檔檢查（只讀，沒有改檔） | G01 sample check (read-only) |
| `sample_check.025` | （尚未存成 .3dm） | (unsaved .3dm) |
| `sample_check.026` | 阻擋 %s、警告 %s | %s blocking issues, %s warnings |
| `sample_check.027` | 這份檔看起來是乾淨的 2.0 資料，可以當上傳範例。 | This sample passed the 2.0 checks. |
| `sample_check.028` | 有阻擋項就還不能當正式範例上傳。請在副本上改，不要改正式專案。 | Resolve blocking issues before uploading. Make corrections on a copy, not the project. |
| `sample_check.029` | 阻擋 | Blocked |
| `sample_check.030` | 警告 | Warning |
| `block_cleanup.001` | 將處理 %s 個圖塊上的 %s 個舊欄。 | Review %s blocks and %s legacy fields. |
| `block_cleanup.002` | 人工值會先抄到 lf_*（已有新欄不覆蓋），然後刪掉舊名字。 | Manual values are copied to empty lf_* fields before removing old fields. |
| `block_cleanup.003` | 圖框上的 Category／REF_ID 會刪掉，不抄到 Index 欄。 | Title block Category and REF_ID are removed without copying to Index. |
| `block_cleanup.004` | 鎖定欄若寫 x／X 會抄到 lf_00_lock_state；提示文字只刪不抄。 | Lock values x/X are copied to lf_00_lock_state. Prompt text is removed. |
| `block_cleanup.005` | 文件 metadata 與 lf_sheet_id 不碰。 | Document metadata and lf_sheet_id stay unchanged. |
| `block_cleanup.006` | 圖塊： | Blocks: |
| `block_cleanup.007` | 其中 %s 欄會把舊值抄到新名字（例如比例）。 | %s fields will transfer values to the new keys, including scales. |
| `block_cleanup.008` | 確認後才寫入。取消則什麼都不改。 | Confirm to apply or cancel to leave everything unchanged. |
| `block_cleanup.009` | 沒有需要清除的實例舊欄。若列表仍顯示 attr_Lock_不更新>寫入x或X，請用 BlockEdit 把鎖定公式改成 lf_00_lock_state。 | No old instance fields found. If the old lock still appears, change its formula to lf_00_lock_state in BlockEdit. |
| `block_cleanup.010` | 清除圖塊舊欄 | Remove legacy block fields |
| `block_cleanup.011` | 已取消，未改 UserText。 | Cancelled. UserText unchanged. |
| `block_cleanup.012` | 已處理 %s 個圖塊、刪除 %s 個舊欄；其中 %s 欄已把值抄到 lf_*。 | Processed %s blocks and removed %s old fields. Copied %s values to lf_*. |
| `random_layers.001` | 沒有可用的 M3D 類型子圖層。請先用 Nexus 選單 2 從字典同步 Type Layers。 | No M3D type layers found. Sync Type Layers with Nexus option 2. |
| `random_layers.002` | 尚未選取物件。請選取要分配的物件。 | Nothing selected. Select objects to assign. |
| `random_layers.003` | 所選物件都在系統層或屬於 DNA_REF_。請改選模型物件。 | Only system or DNA_REF_ objects selected. Select model objects instead. |
| `random_layers.004` | 已把 %s 個選取物件隨機分到 %s 個類型圖層（例如 %s%s）。 | Assigned %s objects to %s random type layers (e.g. %s%s). |
| `random_layers.005` |  略過 %s 個系統層／DNA_REF_。 |  Skipped %s system or DNA_REF_ objects. |

## 不抽出（鍵名／圖層／內部識別）

這些字留在程式裡，不進語系表。

| 來源 | 字串 |
|---|---|
| `features/dictionary/schema.py` | `_01_空間名稱` |
| `features/dictionary/schema.py` | `_02_建構狀態` |
| `features/dictionary/schema.py` | `_03_ID編號` |
| `features/dictionary/schema.py` | `_04_ID名稱` |
| `features/dictionary/schema.py` | `_05_高程基準` |
| `features/dictionary/schema.py` | `_06_高程計算` |
| `features/dictionary/schema.py` | `_08_備註` |
| `features/dictionary/schema.py` | `Q_01_寬度W` |
| `features/dictionary/schema.py` | `Q_02_深度D` |
| `features/dictionary/schema.py` | `Q_03_高度H` |
| `features/dictionary/schema.py` | `Q_04_單位` |
| `features/dictionary/schema.py` | `Q_05_計量規則` |
| `features/dictionary/schema.py` | `Q_06_實作數量` |
| `foundation/usertext.py` | `_01_空間名稱*` |
| `foundation/usertext.py` | `_02_建構狀態*` |
| `foundation/usertext.py` | `_08_備註*` |
| `foundation/usertext.py` | `_09_空間ID` |
| `foundation/usertext.py` | `_10_樓層ID` |
| `foundation/usertext.py` | `_11_類型類別` |
| `foundation/usertext.py` | `_12_類型序號` |
| `foundation/usertext.py` | `_13_高程顯示` |
| `foundation/usertext.py` | `_14_資料版次` |
| `foundation/usertext.py` | `_15_樓層高程*` |
| `foundation/usertext.py` | `_05_寬度W` |
| `foundation/usertext.py` | `_06_深度D` |
| `foundation/usertext.py` | `_07_高度H` |
| `foundation/usertext.py` | `_09_實作數量` |
| `foundation/usertext.py` | `_14_座標框` |
| `foundation/usertext.py` | `_19_座標框` |
| `foundation/usertext.py` | `_10_高程基準` |
| `foundation/usertext.py` | `_11_高程計算` |
| `foundation/usertext.py` | `_13_備註` |
| `foundation/usertext.py` | `_01_空間ID` |
| `foundation/usertext.py` | `_14_空間ID` |
| `foundation/usertext.py` | `_01_樓層ID` |
| `foundation/usertext.py` | `_15_樓層ID` |
| `foundation/usertext.py` | `_03_類型類別` |
| `foundation/usertext.py` | `_16_類型類別` |
| `foundation/usertext.py` | `_03_類型序號` |
| `foundation/usertext.py` | `_17_類型序號` |
| `foundation/usertext.py` | `_11_高程顯示` |
| `foundation/usertext.py` | `_18_高程顯示` |
| `foundation/usertext.py` | `_15_資料版次` |
| `foundation/usertext.py` | `_20_資料版次` |
| `foundation/usertext.py` | `_15_樓層高程` |
