[English Version](./README.md)

An open-source workflow automation tool developed by [**蔡智聿 (Chihyu Tsai)**](https://intro.chihyu-tsai.com).

---

# LoopFlow

> **Embrace the loop. Let it flow.**

LoopFlow 2 是一套支援 Rhino 8／9、貫穿 SD（Schematic Design）、DD（Design Development）至 CD（Construction Documentation）的半自動化設計與文件工作流。

它不是另一個 BIM 系統，而是以既有 CAD 作業模式為基礎，在部分工作環節導入 BIM 的資料關聯與連動概念。LoopFlow 不要求使用固定範本或參數化建模流程；你仍然掌控每個步驟，由 LoopFlow 協助處理資料更新、圖紙同步與其他重複工作。

主要流程都在 Rhino 中完成，讓模型資料、圖面與 Layout 文件能隨著設計發展持續演進。LoopFlow 已在多個實際設計專案中使用，目標是保留 Rhino 的設計自由，同時減少設計變更後的重複整理。

[在 ATLAS 參閱設計理念與應用情境](https://chihyu-tsai.com/loopflow/lf/)

## 主要功能

- 在 Rhino 裡照個人慣用方式建模；材質與工項用 Excel 字典定義，再寫進模型
- 模型若有更改，重新寫入並檢核後，把通過的那一版交給圖面；3D 不會被圖紙反向改掉
- 用 Rhino 剖面出平面、立面或剖面，再編排圖號、材質標註與剖立面索引
- 圖上資料過期或來源不見時會標出來，由你決定重綁或再更新；系統不會主動更改
- 同資料夾雙機或多人出圖時，可監看 3D 檔更新
- 每一步都由你決定何時執行，隨時可以停下；不是黑盒模式，不會自動一次跑完

完整指令與操作方式請參考 [LoopFlow 導覽](./docs/README.md)。

## 快速開始

- [教學播放清單](https://www.youtube.com/@Chihyu-Oli/playlists)（尚未全部更新為 LoopFlow 2）

### 安裝

1. 開啟 Rhino 8 或 Rhino 9，命令列執行 `PackageManager`，搜尋 `LoopFlow`，安裝 2.6.0
2. **完全關掉 Rhino 再開**

也可從 [Releases](https://github.com/ChihyuTsai-Oli/LoopFlow/releases/latest) 下載 `loopflow-2.6.0-rh8_0-win.yak`，在 Package Manager 選擇從檔案安裝。

裝完後：

- 第一次執行任一 LoopFlow 指令時，若這台電腦還沒選過語系，會問 English／正體中文
- 官方 `Tag_Blocks.3dm`、兩本 Dictionary 與 AI 操作說明會拷到「文件\LoopFlow」。這個預設資料夾不見時（例如被移走），跑任一正式指令會再拷一份。裝了新版本後，下一次執行指令會換成與套件相同的官方檔；該資料夾裡多出來的檔不會刪。請把需要的檔再複製到你的 `.3dm` 同一層
- 若重開後工具列沒出現：到 **Tools → Options → Plug-ins**（工具 → 選項 → 外掛程式）勾選 **LoopFlow**。仍沒有時，命令列打一次 `LFDocument`
- 若工具列是空白：工具列視窗最上面改回 Default，再「檔案 → 開啟」套件裡的 `LoopFlow.rui` 並勾選 LoopFlow

## 基本工作流程

1. 依專案 Dictionary 同步 Type 圖層，並把資料寫入 Rhino 模型
2. 檢核通過後，發布一份 Registry 版次
3. 使用 Rhino Section Tools 建立剖面、立面或平面
4. 建立 Layout 編號、材質 Tag 與剖立面索引 Tag
5. 將已發布的資料注入 Tag Blocks，讓模型、圖面與圖紙資訊對到同一版次

各步驟可依專案狀況暫停、重跑或日後接續，不需要一次做到底

## 可與 AI 協作

從 2.6.0 起，AI 可以透過 MCP 在 Rhino 9 執行 LoopFlow 的每個指令，也能解說功能。你可以在任一階段請 AI 接手，也可以隨時收回自己做。

- **操作**：缺少資訊時 AI 會先問你，不會跳出視窗。發布、取代線稿與改圖號前，必須先取得你的同意
- **問答與教學**：直接問功能怎麼用、要注意什麼，或請 AI 用你的檔案一步一步教
- **你來做**：用 Rhino 產生剖面、建立 Layout、擺放 Tag 圖塊。用 Laser 綁定 Tag 時，AI 可能會請你在圖面上點選位置

開始使用：

1. 在 Rhino 9 的 `PackageManager` 安裝 McNeel 的 `Rhino-MCP-Platform`，依 [官方說明](https://mcneel.github.io/RhinoAI/) 連上你使用的 AI
2. 複製整個專案資料夾，在 Rhino 直接開啟副本的 `.3dm`，再於 2D 檔附加副本的 3D 檔。不要開 `.rws` 再換 3D，剖面線稿會變空
3. 在每個開著的 Rhino 執行 `MCPStart`
4. 對 AI 說下面這句

**每次開新的 AI 對話，都要先請 AI 執行任何一個 `LF` 指令。** AI 連上 MCP 時不會自動讀到說明，執行後才會拿到。這時不會真的執行功能，也不會動到檔案。拿到說明後，就可以直接問問題，或請 AI 操作。你自己操作時不受影響。

> 請用 MCP 在我開著的 Rhino 執行 `LFDocument`，取得 LoopFlow 的 AI 操作說明並照著做。先告訴我目前的專案狀態，不要修改任何東西。

你不必找說明檔。如果沒有成功，請它讀「文件\LoopFlow\AI_GUIDE_TW.md」。

接著可以說：

- 「檢核模型資料，沒問題就問我要不要發布」
- 「把這一頁的 Tag 更新，列出還沒綁定的」
- 「Laser 和 Grab 差在哪裡？這張平面圖的地坪該用哪個？」
- 「我第一次用 LoopFlow，請從建立字典開始教我」

AI 能修改檔案，而且發布後無法用復原還原，請先用副本嘗試。哪些步驟會先問你，見 [指令逐項說明](./docs/COMMANDS_TW.md#由-ai-操作)。

## 系統需求

- **Rhino 8 或 Rhino 9**（2D 出圖使用 Rhino 原生 Section / Clipping Drawing）。以 Rhino 9 為主要開發與測試版本；Rhino 8 仍可安裝，但不再逐版測試，遇到問題請到 [Issues](https://github.com/ChihyuTsai-Oli/LoopFlow/issues) 回報
- Windows 10 或 Windows 11

支援雙語介面：English / 正體中文。物件的欄位名稱跟著介面語言；共用檔案的電腦請使用同一版 LoopFlow

## 支援與回報

- [Discussions](https://github.com/ChihyuTsai-Oli/LoopFlow/discussions)：提問與分享使用經驗
- [Issues](https://github.com/ChihyuTsai-Oli/LoopFlow/issues)：回報錯誤或提出建議
- [Changelog](./CHANGELOG_zh-TW.md)：查看已發布版本內容

LoopFlow 是由建築及室內設計師從實際工作中發展的單人專案。程式開發與文件整理使用 AI 協助；工作流程需求、設計決策與實務驗證仍以作者本人的專業經驗為基礎。

維護與回覆速度會依工作狀況調整。

## 相關專案

以下為獨立專案，不包含在 LoopFlow 本體中：

- [LoopFlow｜Rhino to Blender Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/blob/main/README_zh-TW.md)
- [LoopFlow｜Rhino to Octane Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync/blob/main/README_zh-TW.md)
- [LoopFlow｜Rhino to MEP Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-MEP-Sync/blob/main/README_zh-TW.md)
- [LoopFlow｜R2X Toolbar](https://github.com/ChihyuTsai-Oli/LoopFlow_R2X/blob/main/README_zh-TW.md)

## 授權與致謝

LoopFlow 採用 [MIT License](./LICENSE) 發布。開發背景與致謝請參考 [CREDITS](./CREDITS.md)
