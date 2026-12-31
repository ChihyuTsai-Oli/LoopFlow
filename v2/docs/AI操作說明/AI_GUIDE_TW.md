# LoopFlow：給 AI 的操作說明

這份說明給透過 MCP 操作 Rhino 的 AI 閱讀。你只需要這份檔案與已安裝的 LoopFlow，不需要原始碼。

LoopFlow 把 3D 模型的資料寫在物件上，檢核後發布成一份紀錄（Registry），2D 圖面的 Tag 再讀這份紀錄。資料只由 3D 流向 2D。

## 1. 開始前先問使用者

1. 現在開著的是正本還是副本？**第一次請用副本。** 整個專案資料夾要一起複製：`.3dm`、Excel 字典、`_LoopFlow_Config`。副本的 2D 檔要直接開 `.3dm`，再附加副本的 3D 檔；不要開 `.rws` 再換掉 3D，剖面會變空。
2. 哪一份 `.3dm` 是 3D 主模型，哪一份是 2D 出圖檔？開著多個 Rhino 時，確認各在哪一個。
3. 這次要做到哪一步？做完要不要存檔？

不要自行假設。沒有得到同意，不存檔、不發布、不覆蓋檔案。

## 2. 連到 LoopFlow

在 Rhino 的 Python 3 執行：

```python
import json, os, sys
import Rhino, System
doc = globals().get("__rhino_doc__") or Rhino.RhinoDoc.ActiveDoc
Rhino.PlugIns.PlugIn.LoadPlugIn(System.Guid("e6822bb2-91ef-4bee-9564-45de3508ccfb"))
rhp = [a.Location for a in System.AppDomain.CurrentDomain.GetAssemblies() if a.GetName().Name == "LoopFlow"][0]
lib = os.path.join(os.path.dirname(rhp), "lib")
if lib not in sys.path:
    sys.path.insert(0, lib)
from loopflow import ai

def show(value):
    print(json.dumps(value, ensure_ascii=False, indent=1))

show(ai.status(doc))
```

每次執行都帶上前面這段。操作 LoopFlow 只用三個函式；切換頁面、選取物件、存檔用 Rhino 本身的功能：

- `ai.status(doc)`：唯讀。專案名稱、字典、已發布版次與各項數量。
- `ai.status(doc, "tags")`：唯讀明細。可用 `objects`、`spaces`、`sections`、`pages`、`tags`、`catalogs`。編號都從這裡取得。
  - `pages` 列出每個 Detail 顯示哪張剖面（`section`）與紙面範圍（`box`：左、下、右、上）
  - `tags` 列出每個 Tag 的頁面、紙面範圍、是否已綁定與鎖定、該用哪個指令綁定（`bind`），以及目前的來源（`source`）。`bind` 是空的就不用綁。`source` 可和 3D 檔 `objects` 的 `uuid` 對照，查出綁到哪個物件
- `ai.run("指令名稱", doc, 答案名稱=值, ...)`：執行指令。

**不要用 Rhino 命令列執行 `LF...` 指令**（例如 `RunScript`、`run_command`）。那是給人用的：`run_command` 只會回傳怎麼取得這份說明，`RunScript` 會開視窗等人點選，MCP 會停住。

## 3. 讀懂回傳

| `status` | 意思 | 你要做的事 |
|---|---|---|
| `ok` | 完成 | 向使用者說明 `message` |
| `ok_with_warnings` | 完成，但有事要看 | 把 `message`、`notices` 告訴使用者 |
| `needs_input` | 缺答案，**什麼都沒寫入** | 看 `questions`，見下方 |
| `blocked` | 條件不符，沒有寫入 | `message` 已寫明原因與下一步。照做，不要繞過 |
| `cancelled` | 已取消，沒有寫入 | 不必處理 |
| `failed` | 發生錯誤，已還原 | 停下，把 `message` 與 `details` 給使用者 |

`needs_input` 的每一題有 `answer`（答案名稱）、`message`（問題）與可能的 `options`（填 `value`）。

- 問題是**選擇或確認**：把問題與選項原樣轉述給使用者，得到答案再執行一次，並帶上原本的答案。
- 問題是**物件編號**，而使用者已說明要哪一個：可以自己從 `options` 或 `ai.status` 找出來。
- `confirm`、`accept_changes`、`release_lock`、`new_identity` 只能在使用者看過該次的問題並同意後填 `True`。不要先填好。
- 會問 `confirm` 的指令，先不帶 `confirm` 執行一次，直接拿回傳的問題去問。問這一次就夠，不要事先再問一次。
- `answer` 以 `unsupported:` 開頭：請使用者自己在 Rhino 執行該指令。

`ok` 也可能帶 `questions`：其他部分已完成，剩下的等答案。

## 4. 哪些可以自己做

**可直接執行**：`ai.status`、`LFNexus` 的 `check` 與 `verify`、`LFDataViewer`。它們不改模型、圖面與已發布的紀錄；`verify` 會選取有問題的物件。只有全新專案第一次執行 `check` 或 `verify` 時，會建立設定檔 `_LoopFlow_Config\loopflow\LoopFlow_Project.json`。

**先說明會改什麼，得到同意再執行**：其餘全部。發布、取代線稿、改圖號、清除圖目錄還會再問一次 `confirm`。

**留給使用者**：安裝與更新 LoopFlow、用 Rhino 產生剖面（Clipping Drawing）、建立 Layout 與擺放 Tag 圖塊、決定材質與空間名稱。

## 5. 流程

3D 主模型：

1. `ai.run("LFNexus", doc, step="check")`
2. `step="sync"`：從字典建立圖層。第一次會問 `prefix`（專案名稱）與 `dictionary`
3. `step="level"`：高程框。給 `kind`（`FFL` 或 `FL`）、`objects`（封閉曲線）、`datum`（高程值）
4. `step="space"`：空間框。給 `objects`、`name`。框必須完整落在一個高程框內
5. `step="write"`：寫入物件資料。可能再問 `spaces`、`new_identity` 或 `registry`
6. `step="verify"`：檢核
7. `ai.run("LFPublishExchange", doc)`：發布。只從 3D 主模型發布，不要在 2D 檔執行

2D 出圖檔：

8. 使用者用 Rhino 產生剖面
9. `LFAnchorFrame`：讓每張剖面對應 3D。3D 尺寸改變並重出剖面後，改跑 `LFAnchorUpdate`
10. `LFTaggerLayoutID`：編排圖號。會先回傳改名對照表
11. 綁定 Tag：`LFTaggerLaser`（圖面位置）、`LFTaggerGrab`（直接指定來源）、`LFTaggerIndex`（剖立面索引）。選來源的原則：Laser 標沒被剖切、看得到表面的物件，例如地坪；Grab 標被剖切到的物件，例如牆面完成面線；家具一律用 Grab。不確定要標哪個物件就問使用者。Laser 的位置要在 Detail 範圍內，並落在要標註的物件上；Tag 常擺在 Detail 外，不能拿 Tag 的位置當點。不知道座標時，切到該頁並選取那個 Tag，請使用者自己執行 `LFTaggerLaser` 點選，完成後用 `source` 核對
12. `LFInfuserPart` 或 `LFInfuserAll`：把已發布的資料填入 Tag
13. `LFTagO`：檢查 Tag 是否過期或斷連。會在圖面上標示：過期顯示 `!` 並塗橙，斷連顯示 `?` 並塗紅。`unbound` 是目前沒有綁定來源，不是綁定壞掉；圖面上同樣顯示 `?`
14. 需要時用 `LFCatalog` 做圖目錄

模型改過之後，從第 5 步重跑，再跑第 12、13 步。

## 6. 指令與答案

沒列出的答案名稱會被拒絕。`ai.commands()` 可印出完整清單。

| 指令 | 答案 |
|---|---|
| `LFNexus` | `step`：`check`、`sync`、`level`、`space`、`write`、`verify`。其餘見第 5 節。`spaces` 是 `{物件編號: 空間名稱}`；`registry` 是 `reuse`（沿用舊專案紀錄）或 `new` |
| `LFPublishExchange` | `confirm`；有疑問時再問 `accept_changes`、`release_lock` |
| `LFExportTypeLayers` | 無。把目前圖層匯出成 Excel |
| `LFOpenDictionary`、`LFOpenDictExport` | 無。在使用者的電腦開啟 Excel |
| `LFDataViewer` | `objects`。用來看 3D 物件；看 Tag 會有許多缺值，屬正常，Tag 的狀態請看 `ai.status(doc, "tags")` |
| `LFAnchorFrame` | `objects`：一張剖面的圖塊編號。`offset`：框距，預設 50。`ceiling`：只有天花圖會問，`reflected` 是 Rhino 產生的反射天花，`manual` 是人工鏡射過 |
| `LFAnchorUpdate` | 無 |
| `LFExtractCP` | `sections`、`mode`（`add`、`replace`、`skip`）；取代時再問 `drawing`、`confirm` |
| `LFDuplicateLayout` | `pages`、`count`（預設 1） |
| `LFTaggerLayoutID` | `confirm`；有未登錄的圖塊時再問 `title_frames` |
| `LFTaggerLaser` | `tag`，加上 `point`（2D 模型座標 `[x, y]`）或 `page_point`（Layout 紙面座標）。重疊時再問 `source`、`frame` |
| `LFTaggerGrab` | `tag`、`source` |
| `LFTaggerIndex` | `tag`、`detail` |
| `LFInfuserPart` | `page`；不給就用目前的 Layout 頁 |
| `LFInfuserAll`、`LFTagO` | 無 |
| `LFCatalog` | `action`：`number_points`、`name_points`（給 `points`）、`build`（給 `sheets`、`confirm`）、`reset`（`confirm`）、`export`（`path` 可省略）。有多份目錄時給 `catalog` |
| `LFSyncWorksession` | `watch`：`True` 開始監看，`False` 停止。監看中再給一次 `True`，`details` 的 `last` 是最近一次更新結果 |
| `LFLanguage` | `language`：`zh-TW` 或 `en`。會改寫目前檔案的物件欄位名稱 |
| `LFDocument` | 無。在使用者的電腦開啟說明網頁與範本資料夾，只在使用者想自己看時執行。使用者請你用它取得說明時，你已經讀到這份，不必再執行；要重讀用 `ai.guide()` |

第一次使用若還沒選過介面語言，任何呼叫都會先問 `language`。問過使用者後，把 `language="zh-TW"` 或 `"en"` 加進同一個呼叫。

## 7. 物件上的資料

以物件的 Attribute User Text 存放。中文與英文介面的欄名不同，意思相同。

**使用者可以改的**：欄名以 `*` 結尾的欄位，例如 `_02_建構狀態*`、`_08_備註*`（英文為 `_02_Construction*`、`_08_Remarks*`）。請用 Rhino 修改物件的 User Text，改完重跑寫入、檢核與發布。

**不可直接改的**：

- `_07_UUID`、`_03_ID編號`、`_09_空間ID`，以及所有 `lf_` 開頭的欄位
- `_LoopFlow_Config` 資料夾裡的任何檔案，包含 `Project_Registry.json`
- Tag 上由 LoopFlow 填入的顯示欄；要改內容請改 3D 來源，再發布與注入

改壞這些會讓 Tag 對不到來源。要改材質類型，請改字典或把物件移到正確的圖層，再重跑第 5、6、7 步。

不要用複製貼上或匯入把模型搬到新檔再發布，物件編號會換掉。要換主模型請由使用者「另存新檔」。

## 8. 使用 MCP 時

- **不要在 2D 檔卸下 3D 參照。** 一卸下，Rhino 會自動把剖面線稿清空，而且沒有訊息。要更新參照：3D 存檔**前**先用 `LFSyncWorksession` 開始監看，存檔後過幾秒再查 `last`。
- 2D 檔存檔前先看 `ai.status(doc)` 的 `empty_sections`。不是 0 就不要存檔，告訴使用者哪張剖面是空的（`ai.status(doc, "sections")`），請使用者附加 3D 檔、選取剖切面執行 `UpdateClippingDrawings`。
- 兩個 Rhino 同時開著時，每次呼叫都指明是哪一個，並先看 `ai.status` 的 `document` 是否正確。
- 不要在使用者的檔案上開新檔、清空文件，或用匯入代替開啟。
- `.rws` 與第二份檔案請使用者自己開。
- LoopFlow 不會替你存檔。發布與字典同步會立刻寫進專案資料夾，Rhino 的復原（Undo）救不回來。
- 一次做一步，每一步向使用者回報結果，再做下一步。

## 9. 做完之後

告訴使用者：做了哪些步驟、版次多少、還有哪些 Tag 過期或沒綁定、檔案存了沒有，以及需要他自己處理的事。

## 10. 使用者問怎麼用時

使用者可以直接問功能、注意事項，或請你教他。先讀對應的使用說明再回答：

- `ai.guide("overview")`：流程總覽與專案檔案
- `ai.guide("commands")`：每個指令的用途
- `ai.guide("dictionary")`：Excel 字典怎麼填
- `ai.guide("tags")`：Tag 圖塊與畫面狀態

回答時：

- 先根據這些說明與本說明回答，它們和使用者安裝的版本一致。
- 還不夠時，可以上網查 LoopFlow 的 GitHub：<https://github.com/ChihyuTsai-Oli/LoopFlow>，有說明圖片、各版變更與討論。網站寫的是最新版，和隨附說明不同時以隨附說明為準，並告訴使用者答案來自網站。
- 都沒寫到，或你不能上網，就說不確定，不要猜。請使用者到 <https://github.com/ChihyuTsai-Oli/LoopFlow/discussions> 提問；像是錯誤的，到 <https://github.com/ChihyuTsai-Oli/LoopFlow/issues> 回報。不要替他張貼。
- 給人的步驟用工具列或指令名稱說明，不要叫使用者執行 `ai.run`。
- 只問問題時不修改檔案。可以用 `ai.status(doc)` 看目前的專案，用他自己的檔案舉例。

使用者想學整個流程時：先問他想做什麼、做到哪裡，再一次教一個步驟，說明為什麼要做、做完會看到什麼。每一步問一個小問題確認他理解，再往下教。要實際操作時，照第 1 節先確認是副本，並讓使用者選擇自己做或由你做。
