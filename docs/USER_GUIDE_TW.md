# LoopFlow 2 使用說明總覽

LoopFlow 讓 Rhino 模型資料與 2D 圖面保持對應。你決定何時執行每一步；模型變動後，可以更新資料並延續既有圖面。

![LoopFlow 2 總覽](./images/guide/LoopFlow_v2_overview.webp)

## 工作流程

1. **建模與準備字典**：照平常方式在 Rhino 建模，用 Excel 字典定義材質與工項，再把物件放到對應圖層。
2. **寫入並發布模型資料**：用 `LFNexus` 建立樓層、空間與物件資料；檢核後執行 `LFPublishExchange`，將資料交給圖面。
3. **製作 2D 圖面**：用 Rhino 原生 Section／Clipping Drawing 產生平面、立面或剖面，再登記 View、編排 Layout 與放置 Tag。
4. **顯示與檢查資料**：綁定 Tag，執行 `LFInfuserPart` 或 `LFInfuserAll` 填入資料，最後用 `LFTagO` 查看哪些 Tag 需要更新。

資料由 **3D 模型流向 2D 圖面**；圖面上的圖號、備註與其他手動內容仍由你編排。每個階段都可以停下，之後再接續。

## 專案檔案

先儲存 `.3dm`。它所在的資料夾就是專案資料夾，Excel 字典也放在同一層。換電腦時，請搬移整個專案資料夾，讓模型、字典與 LoopFlow 設定一起帶走。

## 使用時要記得

- 一個專案只由一份 3D 主模型發布。換主模型或交給別人時，用原主模型「另存新檔」，不要複製貼上到新檔。
- 3D 尺寸改變後，先重出 2D 剖面，再執行 `LFAnchorUpdate`。
- Extract 擷取的文字點在 `LoopFlow_Extract::Text` 圖層。
- `00_STR` 結構層的物件不作為 Tag 來源。
- 多台電腦共用檔案時，請使用同一版 LoopFlow 與同一種介面語言；欄位名稱會跟著語言切換，2.4.0 與更早的版本讀不到英文欄位名稱。
- 切割或重建物件後，跑 `LFNexus` 選項 5 依提示處理、重新綁定相關 Tag，再檢核與發布。不要手動修改 `_07_UUID`。

---

[LoopFlow 導覽](./README.md) · 使用說明總覽 · [Excel 字典使用說明](./Dictionary_GUIDE_TW.md) · [指令逐項說明](./COMMANDS_TW.md) · [Tag Block 說明](./TAG_BLOCKS_TW.md) · [與 AI 協作](../README_zh-TW.md#可與-ai-協作) · [教學影片](https://www.youtube.com/@Chihyu-Oli/playlists)
