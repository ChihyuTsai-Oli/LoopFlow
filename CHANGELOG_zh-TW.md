# Changelog

LoopFlow 已發布版本的變更記在這裡。

[English Version](./CHANGELOG.md)

---

## [2.6.0] - 2026-12-31

這一版讓 AI 可以透過 MCP 操作 LoopFlow，並修正 Anchor Update 的外框距離與斜放物件的空間判定。指令、視窗與工具列不變，舊檔可直接使用。

- 新增給 AI 看的操作說明。請 AI 用 MCP 執行 `LFDocument` 就能取得，不必自己找檔案；「文件\LoopFlow」也有一份 `AI_GUIDE_TW.md`。連線方式與提示句見 README
- 使用說明隨安裝檔提供給 AI 查詢，可以直接問 AI 功能怎麼用，或請它一步一步教
- AI 可執行每個 LoopFlow 指令；缺少資訊時不開視窗，改為回傳問題與選項，這時不會寫入
- `LFAnchorUpdate`：沿用登記時設定的外框距離。以前 3D 有兩個方向以上同時改變時，會改用 50 而沒有提示；現在舊框推算不出距離時會列出框名
- `LFAnchorFrame` 與 `LFAnchorUpdate`：剖面線稿是空的就不更新，並告訴你怎麼恢復；以前會顯示更新成功
- 修正升級後第一次開 Rhino 9 時，工具列按鈕可能執行 Rhino 8 裡的舊版 LoopFlow
- `LFNexus`：斜放或旋轉後的物件依實際輪廓判斷空間，不再因外接矩形碰到隔壁房間而要你選
- 安裝後請完全關閉 Rhino 再開

---

## [2.5.1] - 2026-12-30

請安裝這一版。修正 Laser 綁錯來源、3D 參照消失，以及模型旋轉後無法發布。指令與工具列不變，舊檔可直接使用，已登記的 Anchor Frame 不必重做。

- `LFTaggerLaser`：Rhino 9 的 Reflected 天花圖會綁到天花，不再綁到地坪；平面圖靠近原點時不再打偏；點在門窗開口上時，不再列出沒碰到的牆。以前在天花圖或門窗開口上綁定的 Tag，請核對一次
- `LFSyncWorksession`：等 3D 檔存完才更新；若參照檔不見，會列出檔名並請你重新附加
- `LFNexus` 與 `LFPublishExchange`：模型在平面上旋轉後，共用牆線的房間不再被誤判為重疊
- `LFNexus` 同步字典時，會補上既有圖層缺少的類型 ID，不改已有的值
- `LFCatalog`：改過頁名裡的圖名但還沒跑 Layout ID 時，會停止並提醒，不再沿用舊圖名
- `LFTaggerLayoutID`：更新編號後，會清掉複製頁面留下的 `TAG_ELEV_0` 紅色斷連樣式，鎖定的 Tag 不變；失敗時每頁只列一次
- `LFExtractCP`：清單不再列出一般 2D 圖層 `M2D`
- 寫入模型資料成功後，改為提醒先執行選項 6 檢核，不再顯示不可發布
- 以 Rhino 9 為主要開發與測試版本。Rhino 8 仍可安裝，但不再逐版測試；遇到問題請到 Issues 回報
- 安裝後請完全關閉 Rhino 再開

---

## [2.5.0] - 2026-12-28

請安裝這一版。修正中英文顯示：切換語言時，物件的欄位名稱會一起切換。指令與工具列不變。

- 英文介面會用英文欄位名稱寫入物件，例如 `_03_Type ID`；以前不論介面語言都寫成中文
- 執行 `LFLanguage` 選擇語言後，目前檔案的 LoopFlow 欄位名稱會立即換成該語言，內容不變。完成後請存檔；其他檔案打開後再執行一次
- `LFNexus` 選項 5 與 `LFPublishExchange` 也會把處理到的物件統一成目前語言。同一欄的中英文內容不同時會保留原樣並選取物件，由你決定
- 訊息標點、確認按鈕、存檔視窗與 Data Viewer 都跟著介面語言；檢核訊息的欄位叫法與物件欄位名稱一致
- Data Viewer 不再對一般 3D 物件顯示缺少樓層 ID
- 官方 `Tag_Blocks.3dm` 的 Item Tag 編號提示改為英文 `Code`

**與舊版的相容性**

- 舊檔可以直接用 2.5.0 開啟，不必先轉換；繼續用中文介面時，欄位名稱不變
- 欄位名稱換成英文後，2.4.0 與更早的版本會讀不到，並當成沒有填寫。共用檔案的每台電腦請先全部更新到 2.5.0，再切換成英文
- 若必須退回舊版，請先在 2.5.0 用 `LFLanguage` 切回正體中文並存檔
- 安裝後請完全關閉 Rhino 再開

---

## [2.4.0] - 2026-12-21

請安裝這一版。安全防呆更新：依功能檢查修正，避免遺失資料或產生錯誤圖面。指令與工具列不變。

- 發布更安全：發布失敗不會動到備份；檢查發布鎖時不會再關掉另一個 Rhino；另一台電腦留下的鎖滿 30 秒才詢問是否解除；在純出圖檔發布、換掉大半物件或換了另一份 3D 檔發布時會停止或先詢問；主模型另存新檔後可接續發布
- Registry 檔有問題、專案改名或 Registry 遺失時，會停止並說明怎麼處理
- Extract 重跑預設「新增」；「取代」只換你選定的那一份，新稿全部複製成功才刪舊稿
- 選到壞掉的字典不會改掉專案設定；設定檔改為安全寫入
- Registry 暫時不在時不會把 Tag 誤標斷連；重新綁定、版次不同或專案不同都會顯示過期
- Index Tag 改用圖框編號認頁；插頁、刪頁或改起點號碼後會提示先跑 Layout ID；核對表標出重複圖號
- 圖目錄可分開維護多份；空間判定改用實際邊界；身分衝突只跳過有問題的物件；Anchor 不再配錯剖面或多建框
- 每一種停止訊息都說明下一步，中英介面都已補齊
- 安裝後：第一次跑 TAG-O 舊 Tag 會顯示過期，跑一次 Infuser 即可；之前被誤標斷連的 Tag 仍要重新綁定。安裝後請完全關閉 Rhino

---

## [2.3.0] - 2026-12-13

此 GitHub tag 整理原始碼與公開文件：現行檔案列表移除舊版來源與打包腳本，指令說明改為初次使用者可快速閱讀的版本。Rhino 指令與工具列沒有變動；Package Manager 的正式套件仍是 2.2.6。

---

## [2.2.6] - 2026-12-03

請安裝這版。流程與 2.2.5 相同，另外：

- Package Manager 的說明改為：LoopFlow for Rhino: A semi-automated design and documentation workflow from SD through DD to CD.
- 指令與工具列不變
- 不要覆寫 `v2.2.5`。裝完請完全關閉 Rhino 再開

---

## [2.2.5] - 2026-11-23

請安裝這版。流程與 2.2.3 相同，另外：

- Anchor Update 放在 Anchor Frame 後面。3D 尺寸改過、並已重出 2D 剖面後，用它更新既有外框，Laser 對位才跟得上
- Extract 會把剖面的 Text Dot 複製到 `LoopFlow_Extract::Text`，供抽出後的圖跑 Anchor Frame
- 不要覆寫 `v2.2.3`。裝完請完全關閉 Rhino 再開

---

## [2.2.3] - 2026-11-17

請安裝這版。流程與 2.2.2 相同，另外：

- Package Manager 的套件縮圖改為淺色稿。工具列圖示與指令不變
- 不要覆寫 `v2.2.2`。裝完請完全關閉 Rhino 再開

---

## [2.2.2] - 2026-11-17

請安裝這版。流程與 2.2.1 相同，另外：

- 只換工具列圖示與 Package Manager 圖示。指令不變
- 不要覆寫 `v2.2.1`。裝完請完全關閉 Rhino 再開

---

## [2.2.1] - 2026-11-17

請安裝這版。流程與 2.2.0 相同，另外：

- 五顆 Rhino 9 剖切圖示已內嵌，Rhino 8 也看得到同一組圖
- Document 按鈕右鍵說明是 `Language`
- Rhino 8 保留 Align clipping drawings 按鈕，只為了工具列版面一致。這個指令在 Rhino 8 不會執行
- 不要覆寫 `v2.2.0`。裝完請完全關閉 Rhino 再開

---

## [2.2.0] - 2026-11-17

請安裝這版。Rhino 8 與 Rhino 9 共用同一份套件。

- Rhino 9 的剖面圖塊可直接登記、擷取，並供 Grab／Laser 使用，不必炸開
- 天花圖登記時，Anchor Frame 會問圖面是手動水平翻轉，或用 Rhino 9 Reflected 投影產生
- Nexus 能確認原物件時，可把 `MatchProperties` 複製走的 UUID 寫回去
- 套件附新版 LoopFlow 工具列
- 不要覆寫 `v2.1.1`。裝完請完全關閉 Rhino 再開

---

## [2.1.1] - 2026-11-10

請安裝這版。流程與 2.1.0 相同，另外：

- 工具列按鈕改為 Rhino 8 淺色／深色主題各自的 SVG
- 不要覆寫 `v2.1.0`。裝完請完全關閉 Rhino 再開

---

## [2.1.0] - 2026-10-12

請安裝這版。流程與 2.0.7 相同，另外：

- 多張平面圖疊在一起時，Laser 點到一個以上的 Anchor Frame，先用 Text Dot 名稱選框，再繼續原來的材料選擇
- 舊框再跑一次 Anchor Frame 才會記下這個名稱。在那之前，清單顯示框的物件名稱。Index 對到一個以上的框仍會停止
- 不要覆寫 `v2.0.0`–`v2.0.7`。裝完請完全關閉 Rhino 再開

---

## [2.0.7] - 2026-08-26

請安裝這版。流程與 2.0.6 相同，另外：

- 專案檔改放在已存檔 `.3dm` 旁邊的 `_LoopFlow_Config/loopflow/`（`LoopFlow_Project.json`、Registry、日誌）
- 開一次 2.0.6 的專案，會把舊的根層設定、Registry 資料夾與日誌搬進 `loopflow/`。更舊的 `exchange/` 不會搬，要再發布一次
- 不要把 1.x 與 2.0 混用。不要覆寫 `v2.0.0`–`v2.0.6`。裝完請完全關閉 Rhino 再開

---

## [2.0.6] - 2026-08-26

請安裝這版。流程與 2.0.5 相同，另外：

- `00_STR` 結構層上的物件不再寫入 2.0 物件資料。下一次寫入模型資料時，會清掉這些物件上殘留的 UserText。Type 圖層與圖層的 `lf_type_id` 仍會建立
- Grab 與 Laser 不把 Tag 綁到結構物件
- Grab 的 `TAG_ITEM` 需要家具圖塊與 Tag 在同一個 `.3dm`。2D／3D 分成 Worksession 時，不能從連結檔挑選家具
- 裝完請完全關閉 Rhino 再開。不要把 1.x 與 2.0 混用。不要覆寫 `v2.0.0`–`v2.0.5`

---

## [2.0.5] - 2026-08-25

請安裝這版。流程與 2.0.4 相同。

- LoopFlow 工具列檔補上可見的群組，Package Manager 安裝後按鈕才會出現
- 若工具列仍是空白，把工具列視窗改回 Default，開啟套件裡的 `LoopFlow.rui`，並勾選 LoopFlow
- 同一專案不要混用 1.x 與 2.0。不要覆寫 `v2.0.0`、`v2.0.1`、`v2.0.2`、`v2.0.3` 或 `v2.0.4`

---

## [2.0.4] - 2026-08-25

請安裝這版。流程與 2.0.3 相同。

- 更新官方 `Tag_Blocks.3dm`
- 版本變更後，下一次產品指令會把「文件\LoopFlow」裡的官方檔換成與安裝套件相同的版本。該資料夾裡多出來的檔不會刪。需要新的 Tag 圖塊時，再複製到各個專案
- 同一專案不要混用 1.x 與 2.0。不要覆寫 `v2.0.0`、`v2.0.1`、`v2.0.2` 或 `v2.0.3`

---

## [2.0.3] - 2026-08-23

請安裝這版。流程與 2.0.2 相同。

- Tag 與其他指令在 Rhino 把腳本拷到暫存資料夾後，仍找得到已安裝的套件
- 同一專案不要混用 1.x 與 2.0。不要覆寫 `v2.0.0`、`v2.0.1` 或 `v2.0.2`

---

## [2.0.2] - 2026-08-23

請安裝這版。流程與 2.0.0／2.0.1 相同。

- yak 內含 `tag_templates.json`，Package Manager 安裝後，Laser、Grab、Index、Infuser 與 TAG-O 才找得到 Tag 範本
- 同一專案不要混用 1.x 與 2.0。不要覆寫 `v2.0.0` 或 `v2.0.1`

---

## [2.0.1] - 2026-08-22

只改 Package Manager 清單。產品內容與 2.0.0 相同。

- 套件圖示與一段簡短說明
- 從 Package Manager 或 `v2.0.1` 的 yak 安裝。同一專案不要混用 1.x 與 2.0

---

## [2.0.0] - 2026-08-22

Rhino 8 的重建版。用一份 `.yak` 安裝。同一專案不要混用 1.x 與 2.0。

- Excel 字典（中文或英文欄名）、Type 圖層、空間框、寫入／檢核資料，以及發布 Registry
- Tag、Layout 圖號、圖目錄、Infuser、TAG-O（標出過期或斷開的 Tag，不自動修）
- Anchor Frame、Extract、複製 Layout、Worksession、雙語介面
- 第一次執行指令時，官方 `Tag_Blocks.3dm` 與 Dictionary 範本會拷到「文件\LoopFlow」
- 櫃體、2D 工具與數量計算不在 2.0

---

## [1.0.0] - 2026-04-23

第一次公開發布。

### 指令
- **LF_Nexus** — 資料中心：字典到圖層、SpaceBoundary、TagTrigger、TagChecker、圖層到字典
- **LF_Cabinet_Suite** — 櫃體產生器（30 種組合），含料單尺寸
- **LF_Push_3D_to_JSON** — 把 3D 物件資料推到 Project_Registry.json
- **LF_Anchor_Frame** — 為 Tagger 指令產生錨定框
- **LF_Tagger_Layout_ID** — 自動編 Layout 圖號並寫入圖框
- **LF_Tagger_Laser / LF_Tagger_Grab** — 把材料／家具／門 Tag Block 連到 2D 圖面
- **LF_Tagger_Index** — 把立面／剖面索引 Tag Block 連到 Detail
- **LF_Infuser_Part / LF_Infuser_All** — 把資料寫進 Tag Block
- **LF_2D_DW_Gen** — 產生 2D 門窗符號（8 種門、3 種窗）
- **LF_2D_Cabinet_Gen** — 產生 2D 櫃體符號
- **LF_2D_Shelf_Gap** — 產生等距層板分隔
- **LF_Sync_Worksession** — 多人 Worksession 同步
- **LF_Dictionary_Editor** — 直接開啟字典 Excel
- **LF_Data_Viewer** — 查看 3D 物件上的 UserText
- **LF_Extract_CP** — 依顏色把 Section Tools 的產出抽到新圖層
- **LF_Duplicate_Layout** — 批次複製選取的 Layout
- **LF_TAG-O** — 查看所有 Tag Block 狀態（已連結／未連結／斷開）
