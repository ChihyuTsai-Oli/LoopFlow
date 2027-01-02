# LoopFlow 2 Tag Block 說明

本頁幫你選擇 `Tag_Blocks.3dm` 裡的圖塊，並分辨哪些畫面欄位會自動更新、哪些要自己填。指令用途見 [指令逐項說明](./COMMANDS_TW.md)。

## 選哪一種圖塊

| 要標示的內容 | 圖塊 | 資料來源 |
|---|---|---|
| 物件高程與材質 | `TAG_HEIGHT_GRAB`／`TAG_HEIGHT_LASER` | 直接選來源用 Grab；從剖面位置尋找來源用 Laser |
| 材質或工項，不含高程 | `TAG_FINISH_GRAB`／`TAG_FINISH_LASER` | Grab 或 Laser |
| 家具或設備圖塊 | `TAG_ITEM` | Grab |
| 門窗編號、寬、高 | `TAG_DW` | 全部手動填寫 |
| 剖面詳圖索引 | `TAG_SECTION_DETAIL` | Index，指向目標 Detail |
| 立面索引 | `TAG_ELEV_1`～`TAG_ELEV_4` | Index，指向目標 Detail |
| 本頁六方向立面索引牌 | `TAG_ELEV_0` | 本頁圖號由圖號命名寫入；方向欄手動填寫 |
| 圖框 | 專案圖框，例如 `Sample_Frame` | 圖號與圖名由圖號命名寫入 |

Grab、Laser、Index 的用途與選取方式見 [指令逐項說明](./COMMANDS_TW.md)。

## 自動欄與手動欄

**自動欄**由資料注入或圖號命名更新，請不要手動改；**手動欄**保留你填寫的內容。常見欄位如下：

| 圖塊 | 自動欄 | 手動欄 |
|---|---|---|
| Height Tag | 高程基準、高程數值、材質類別／序號／名稱 | 備註 |
| Finish Tag | 材質類別／序號／名稱 | 備註 |
| Item Tag | 家具類別、編號、名稱（來自來源圖塊名稱） | 備註 |
| DW Tag | — | 門窗編號、寬、高 |
| Index Tag | 目標頁圖號、Ref | Detail 編號 |
| `TAG_ELEV_0` | 所在頁圖號 | 索引牌編號、立面與方向圖號 |
| 圖框 | 圖號、圖名 | 比例 |

**Height、Finish、Item、Index Tag** 的鎖定欄填 `x` 或 `X`，可暫停綁定與資料更新；`TAG_ELEV_0` 也有鎖定欄，可保留目前頁圖號。門窗 Tag 與圖框沒有鎖定欄。

## 畫面上的狀態

| 顯示 | 意思 |
|---|---|
| `-` | 尚未綁定來源 |
| 橘色 `!` | 來源仍在，顯示資料需要重新注入 |
| 紅色 `?` | 來源已斷連，需要重新綁定，再注入資料 |

複製 Layout 後，除 `TAG_DW` 外，複本的 Tag 來源綁定與手動欄位會清空；新頁需要重新綁定並編排圖號。原有鎖定狀態會保留，`TAG_DW` 的內容也會保留。

---

[LoopFlow 導覽](./README.md) · [使用說明總覽](./USER_GUIDE_TW.md) · [Excel 字典使用說明](./Dictionary_GUIDE_TW.md) · [指令逐項說明](./COMMANDS_TW.md) · Tag Block 說明 · [與 AI 協作](../README_zh-TW.md#可與-ai-協作) · [教學影片](https://www.youtube.com/@Chihyu-Oli/playlists)
