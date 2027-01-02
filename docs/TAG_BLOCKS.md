# LoopFlow 2 Tag Block Reference

Use this page to choose a block from `Tag_Blocks.3dm` and see which on-drawing fields update automatically and which you fill yourself. For command purposes, see [Commands](./COMMANDS.md).

## Choose a block

| What to show | Block | Data source |
|---|---|---|
| Object elevation and finish | `TAG_HEIGHT_GRAB` / `TAG_HEIGHT_LASER` | Use Grab to pick a source directly; use Laser to find it from a section position |
| Finish or work item, without elevation | `TAG_FINISH_GRAB` / `TAG_FINISH_LASER` | Grab or Laser |
| Furniture or equipment block | `TAG_ITEM` | Grab |
| Door/window number, width, and height | `TAG_DW` | Fill all fields manually |
| Section-detail index | `TAG_SECTION_DETAIL` | Index, pointing to the target Detail |
| Elevation index | `TAG_ELEV_1`–`TAG_ELEV_4` | Index, pointing to the target Detail |
| Six-direction elevation plaque on this page | `TAG_ELEV_0` | Sheet numbering writes this-page number; fill direction fields manually |
| Title frame | Project frame such as `Sample_Frame` | Sheet numbering writes the number and title |

For what Grab, Laser, and Index do, see [Commands](./COMMANDS.md).

## Automatic and manual fields

**Automatic fields** update through data infuse or sheet numbering; do not edit them by hand. **Manual fields** keep the content you enter.

| Block | Automatic fields | Manual fields |
|---|---|---|
| Height Tag | Elevation basis and value; finish category, serial, and name | Remarks |
| Finish Tag | Finish category, serial, and name | Remarks |
| Item Tag | Furniture category, number, and name from the source block name | Remarks |
| DW Tag | — | Door/window number, width, and height |
| Index Tag | Target sheet number and Ref | Detail number |
| `TAG_ELEV_0` | Number of the sheet it sits on | Plaque number, elevation, and direction sheet numbers |
| Title frame | Drawing number and title | Scale |

Enter `x` or `X` in the lock field of a **Height, Finish, Item, or Index Tag** to pause binding and data updates. `TAG_ELEV_0` also has a lock field, which preserves its this-page number. Door/window Tags and title frames have no lock field.

## Status on the drawing

| Display | Meaning |
|---|---|
| `-` | No source bound yet |
| Orange `!` | Source still exists; infuse again to update the displayed data |
| Red `?` | Source is disconnected; bind it again, then infuse data |

After duplicating a Layout, the copy's Tag source bindings and manual fields are cleared except on `TAG_DW`. Rebind Tags and number the new sheet. Existing lock states and `TAG_DW` contents are kept.

---

[LoopFlow Navigation](./README.md) · [Overview](./USER_GUIDE.md) · [Excel Dictionary Guide](./Dictionary_GUIDE.md) · [Commands](./COMMANDS.md) · Tag Block Reference · [Working with AI](../README.md#working-with-ai) · [Tutorials](https://www.youtube.com/@Chihyu-Oli/playlists)
