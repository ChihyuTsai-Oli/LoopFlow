# LoopFlow Repository Instructions

範圍：本 repo。另須遵守上一層 `E:\_GitHub\AGENTS.md`。

## 開始作業前必讀

AI 必須依序完整讀取：

1. `v2/docs/實作總覽.md`
2. `v2/docs/資料契約.md`
3. `v2/docs/工作流程.md`
4. `v2/docs/開發任務與路徑.md`
5. `v2/docs/系統設定.md`
6. `v2/docs/重構進度.md`

文件地圖在 `v2/docs/README.md`；Rhino 實機驗收看 `v2/docs/回歸測試清單.md`，打包與發布看 `v2/docs/發布與建置.md`。

`v2/docs/_archive/` 保存決策過程、1.x 盤點、舊驗證日誌與已完成任務，不是實作規格；除非需要追溯特定決策，不列入每次開工作業的必讀清單。若內容與 `v2/docs/` 六份實作文件不同，以那六份為準。

公開的 `README.md`、`README_zh-TW.md`、`docs/USER_GUIDE*.md` 與 `docs/Dictionary_GUIDE*.md` 是使用者文件，不是重構指令的權威來源；改變使用行為時仍須同步更新。

本 repo 的現行檔案只保留出圖產品。原始碼、測試、fixtures 與實作文件在 `v2/`；公開使用說明在根目錄與根 `docs/`。舊版來源不再放在現行分支，可從既有歷史 tag 查閱。

數量計算在公開 repo `LoopFlow_QTY`。建模小工具在私人 repo `Forge`。兩者都不進 2.0 yak。

Dropbox 工作檔路徑依上一層 `工作檔路徑.md` 解析，不得寫死單一電腦的絕對路徑。

## 分支與版本

- `main` 是 LoopFlow 2.x；目前 Package Manager 正式套件為 `v2.6.0`（AI 操作與說明、Anchor Update 外框、斜放物件，2026-12-31）。實機測試以 Rhino 9 為主；Rhino 8 仍可安裝，但不逐版測試，有人回報錯誤再處理。`v2.3.0` 是 GitHub 原始碼與文件整理 tag，不代表新的 yak 上架。`v2.2.4` 是本機中間包，未上架、不打 tag。不要把 2.2.6 打成 2.2.5、2.2.3 或 2.2.4。
- `v2-development` 是整合分支；不直接承接未分批的大型修改。2026-10-04 已快轉到與 `main` 對齊；日後若又落後 `main`，開新工作前先 fast-forward。
- 每項工作從 `v2-development` 建立 `codex/v2-<scope>` 短期分支，完成後合入整合分支，再依授權合入 `main`。
- 數量計算與建模小工具已不在本 repo。不要把那兩個產品的工作合進 `v2-development`。
- `v1.0.0` 是 1.x 歷史 tag。2.0 重構期間曾凍結以免誤傷；現已解凍。可改該 tag 的 README／Release 說明，讓 1.x 下載連到 `LoopFlow_v1.0.0.zip` 或 `/releases/tag/v1.0.0`，**不得**用 `/releases/latest`（會連到現行 2.0）。1.x 程式 hotfix 仍僅在使用者明確要求時才做。
- `v2.0.0` tag 與 Release 永不移動或覆寫。`v2.0.1` 是 Package Manager 清單修補（圖示與說明），不要覆寫。`v2.0.2` 是 Tag template manifest 修補，不要覆寫。`v2.0.3` 是指令套件路徑查找修補，不要覆寫。`v2.0.4` 是官方 Tag 圖塊與「文件\LoopFlow」升版重拷，不要覆寫。`v2.0.5` 是工具列群組修補，不要覆寫。`v2.0.6` 是結構層不寫物件 Metadata，不要覆寫。`v2.0.7` 是專案設定改放 `_LoopFlow_Config/loopflow/`，不要覆寫。`v2.1.0` 是重疊 Anchor Frame 由 Laser 選名，不要覆寫。`v2.1.1` 是 Rhino 8 工具列淺／深色 SVG，不要覆寫。`v2.2.0` 是 Rhino 9 相容性與新版工具列，不要覆寫。`v2.2.1` 把五顆 Rhino 9 剖切 SVG 內嵌回共用 RUI，並補回 `LFLanguage` 右鍵說明；Rhino 8／9 共用同一份 `rh8_0` yak，不要覆寫。R8 沒有 `AlignClippingDrawings`，按鈕只為外觀一致而保留。`v2.2.2` 只換工具列圖示與 Package Manager 圖示，指令不變；不要覆寫。`v2.2.3` 把套件清單縮圖改成淺色稿；不要覆寫。`v2.2.4` 是本機中間包，未上架、不打 tag。`v2.2.5` 在 Anchor Frame 後加 Anchor Update，並讓 Extract 帶出 Text Dot；不要覆寫。`v2.2.6` 只改 Package Manager 說明，指令與工具列不變；不要覆寫。`v2.4.0` 是安全防呆更新（功能檢查 39 項），指令與工具列不變；不要覆寫。`v2.5.0` 讓物件欄名跟著介面語言，指令與工具列不變；2.4.0 與更早的版本讀不懂英文欄名；不要覆寫。`v2.5.1` 修正 Laser、Worksession 參照與旋轉模型的檢核，指令與工具列不變；不要覆寫。`v2.6.0` 新增 AI 操作入口與隨附說明，修正 Anchor Update 外框與斜放物件的空間判定，指令與工具列不變；不要覆寫。

## 重構模式

- 2.0 已以乾淨重建一次切換發布。後續改動仍在 `v2/src/`、同一套 yak 建置與測試資料上進行。
- 舊版資料只留在既有 tag 與 Git 歷史，不放在現行版本的檔案清單。
- 新核心不長期保留 legacy alias、雙寫或 compatibility wrapper；舊專案轉換集中於獨立 migration 工具（2.0 不提供一鍵從 1.x 升級）。
- 每批仍提交並做自動測試；改到已實機過的主鏈時，須在文件標明是否已重跑 Rhino 實機。

## 文件與語言

- 維護、架構、設定、重構與進度文件一律使用繁體中文。
- 對外英文 README／使用指南是發布翻譯，可保留英文；若功能事實改變，必須與繁中版本同步。
- 已發布版本的使用者說明只寫根目錄 `CHANGELOG.md` 與 `CHANGELOG_zh-TW.md`。未上架的中間包不單獨成條。README 的系統需求不寫版本沿革。細則見 `v2/docs/發布與建置.md`「公開 Changelog」。
- 模組的完整責任、流程、資料契約與副作用寫入 `docs/`，不在程式檔頂端重複長篇說明。
- 新增或修改的 docstring、區塊註解與行內註解使用繁體中文；API 名稱、識別字、指令與第三方授權文字維持原文。
- 不為翻譯而一次改動所有程式。每次重構某個功能時，先確認其說明已進入 docs，再以同一批或緊接的獨立提交精簡標頭與翻譯必要註解。

## AI 作業流程

1. 確認 repo、branch、origin、upstream 與乾淨工作樹；只用 fast-forward pull。
2. 讀取上述文件；`重構進度.md` 先看現況、限制與「下一步」。
3. 建立短期工作分支，只處理一個範圍。
4. 命名契約與 2.0 主鏈已定案；不要重開契約波次，除非使用者明示要改契約。
5. 每段完成後執行自動測試與契約檢查；主要工作流串接後再以測試專案做 Rhino 端到端實機驗證。
6. 同步更新使用說明、相關實作文件與 `重構進度.md`；記錄檢查、限制和下一步。測試日期與結果只寫進 `重構進度.md`。
7. 檢查 diff 後提交、推送短期分支，再依使用者授權合入整合分支。

使用者不負責操作 Git 或自行推導技術步驟；AI 應直接完成安全、可逆的操作，並以簡短繁體中文回報結果。
