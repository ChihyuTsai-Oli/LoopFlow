# LoopFlow 2.0（出圖）

此資料夾是 LoopFlow 2 出圖產品的原始碼、測試與實作文件。正式套件仍以 Package Manager 安裝；數量計算在獨立 repo `LoopFlow_QTY`。

```text
v2/
  docs/             # 有效規格、操作、進度與歷史封存；見 docs/README.md
  src/              # 2.0 原始碼（骨架、foundation、Rhino platform、Dictionary、Nexus、Registry、Viewer、Tagger、Infuser、Health、Sheet、View、Drawing／Extract、Catalog、Worksession、Document）
  packaging/        # G02 安裝套件來源；g02-spike 登錄全部正式指令並附 LoopFlow.rui
  tests/            # 自動測試
  fixtures/         # 可提交、不含私人資料的測試資料
  tools/            # 文件產生器、契約檢查器與開發輔助工具
```

大型 Rhino 工作檔、人工測試輸出與 Dropbox 素材不放進 repo。工作資料夾就是測試 `.3dm` 所在的資料夾（Dictionary 與 `_LoopFlow_Config/` 同層）；雙機的 Dropbox 素材位置見工作區根目錄 `工作檔路徑.md`。

## 實作文件

文件清單、閱讀順序與各自責任見 [`docs/README.md`](./docs/README.md)。歷史決策、舊日誌與已完成任務在 [`docs/_archive/`](./docs/_archive/README.md)，不作為實作規格。

## 測試證據

Rhino Block 文字擷取結果位於 `fixtures/legacy/tag_block_text/`。A04 的 Registry／Tag manifest 位於 `fixtures/schema/`。A06 的合法／錯誤案例位於 `fixtures/contract/`，以 `tools/check_contract_fixtures.py` 驗證。這些是契約與 migration 的來源，不是實作說明。
