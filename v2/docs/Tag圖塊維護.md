# LoopFlow 2 — Tag 圖塊維護

本文件說明官方 Tag 圖塊的文字公式，以及怎麼改圖塊。欄位語意以 `資料契約.md` 的「顯示欄 owner」為準。

- 官方檔只有一份：`v2/docs/Tag_Blocks_3dm/Tag_Blocks.3dm`，檔內中英說明並列，不另做中／英兩個 3dm。
- 文件裡的「D08 Tag」指這套官方圖塊（顯示欄已改讀 `lf_*`）。
- 1.x 舊公式的逐行對照在 [`_archive/02_開發歷程/2026-08-19_D08_Tag圖塊欄位.md`](./_archive/02_開發歷程/2026-08-19_D08_Tag圖塊欄位.md)。
- 編輯在 Rhino 進行，AI 不直接改 `.3dm`。

## 公式格式

```text
%<UserText("block", "欄位名稱", "", "空值時的提示")>%
```

第四段只是空值時畫面上的提示，不是資料。官方圖塊的提示一律用英文。

例如鎖定欄：

```text
%<UserText("block", "lf_00_lock_state", "", "x to lock")>%
```

## 各圖塊的欄位

### 鎖定欄

`TAG_DW` 與圖框沒有鎖定欄，其餘 Tag 都有 `lf_00_lock_state`，提示 `x to lock`，由人工輸入 `x`／`X`。空著或只看到提示都不算鎖定。名稱中的 `00` 讓它在 Rhino 的屬性列表排最上面。

### Height（`Tag_Height_Grab`、`Tag_Height_Laser`）

| 欄位 | 提示 | 誰寫入 |
|---|---|---|
| `lf_elevation_basis` | `CH` | Infuser |
| `lf_elevation_display` | `000` | Infuser |
| `lf_type_category` | `PT` | Infuser |
| `lf_type_sequence` | `00` | Infuser |
| `lf_type_display_name` | `Type name` | Infuser |
| `lf_remarks_manual` | `Enter` | 人工 |

### Finish（`Tag_Finish_Grab`、`Tag_Finish_Laser`）

| 欄位 | 提示 | 誰寫入 |
|---|---|---|
| `lf_type_category` | `MT` | Infuser |
| `lf_type_sequence` | `00` | Infuser |
| `lf_type_display_name` | `Type name` | Infuser |
| `lf_remarks_manual` | `Enter` | 人工 |

### Item（`Tag_Item`）

| 欄位 | 提示 | 誰寫入 |
|---|---|---|
| `lf_item_category` | `FF` | Infuser |
| `lf_item_code` | `Code` | Infuser |
| `lf_item_name` | `Furniture` | Infuser |
| `lf_remarks_manual` | `Enter` | 人工 |

### 門窗（`TAG_DW`）

三欄都是人工輸入，任何指令都不覆寫。

| 欄位 | 提示 |
|---|---|
| `lf_dw_id` | `DW` |
| `lf_dw_width` | `Enter` |
| `lf_dw_height` | `Enter` |

### Index（`TAG_SECTION_DETAIL`、`TAG_ELEV_1`～`4`）

四個立面圖塊欄位相同，要改就一起改。提示都是空白。

| 欄位 | 誰寫入 |
|---|---|
| `lf_sheet_code` | Infuser（目標頁） |
| `lf_sheet_ref` | Infuser（目標頁） |
| `lf_detail_no` | 人工 |

### 立面方向（`TAG_ELEV_0`）

| 欄位 | 誰寫入 |
|---|---|
| `lf_sheet_code` | Layout ID（目前頁） |
| `lf_dir_num`、`lf_dir_elev`、`lf_dir_top`、`lf_dir_left`、`lf_dir_bottom`、`lf_dir_right` | 人工 |

### 圖框（`Sample_Frame` 與專案自己的圖框）

| 欄位 | 誰寫入 |
|---|---|
| `lf_drawing_no` | Layout ID |
| `lf_drawing_name` | Layout ID |
| `lf_scale` | 人工，每張自己填；任何指令都不寫 |

自訂圖框同樣要有這三個欄位，否則 Layout ID 寫了資料，畫面仍是空白。圖框上的專案名與日期是專案內容，不要改成提示文字。

## 怎麼改一個欄位

1. 先複製 `Tag_Blocks.3dm`，用 Rhino 8 開副本。不要直接改唯一那份。
2. 選畫面上該圖塊的一個實例，指令列輸入 `BlockEdit`。
3. 點選那一行**會變動的字**，在右側「內容 → 文字」找到公式。
4. 把整行換成新公式。第二段是欄位名稱，第四段是提示。
5. 關閉 BlockEdit 並儲存定義。
6. 在測試 `.3dm` 插入新圖塊，依下節確認。

## 已插入的舊圖塊

公式會跟著圖塊定義更新，但各張圖上已插入的實例仍帶舊欄位。不要逐個刪，也不要整批清掉 UserText。

在**副本**跑開發輔助 `LF_D08_Migrate_Display_Keys`：先把舊值抄到 `lf_*`（已有新欄不覆蓋），再刪舊名字。鎖定欄若寫 `x`／`X` 會抄過去，提示文字只刪不抄。取消則什麼都不改。

## 改完怎麼確認

1. 用 `v2/tools/擷取tag_block文字.py` 選各圖塊實例，確認公式都是 `lf_*`、提示是英文，沒有 `DWG_NO`、`Category`、`attr_*` 等舊名。
2. 插入新圖框並跑 Layout ID，圖號與圖名要有字。
3. 插入新 Tag，綁定後跑 Infuser，顯示欄要有字。
4. `v2/fixtures/schema/tag_templates.json` 的欄位要與圖塊一致。

## 常見現象

- 畫面出現 `####`：Rhino 找不到那個欄位。常見於 `lf_scale` 被刪掉，在 Attribute User Text 新增 `lf_scale` 並填比例即可。
- 屬性列表看不到鎖定欄：從未輸入過 `x` 的實例可能不會列出，這是 Rhino 行為。要它出現，插入新圖塊或手動新增 `lf_00_lock_state`。
- 屬性列表仍有舊名：欄位名稱來自圖塊裡的公式，先改公式再清實例。

## 不要做

- 不要改巢狀裝飾線、引線與固定標籤 `Grab`、`Laser`、`W.`、`H.`。
- 不要改歷史 tag 裡的舊版 `Tag_Blocks.3dm`，也不要把改好的檔覆寫進正式專案。
- 不要另存 `Tag_Blocks_TW.3dm`／`Tag_Blocks_EN.3dm`。
- `v2/fixtures/legacy/tag_block_text/` 保留 1.x 證據，不改成新公式。
