# Changelog

All notable changes to LoopFlow will be documented here.

[繁體中文版](./CHANGELOG_zh-TW.md)

---

## [2.6.0] - 2026-12-31

This version lets an AI operate LoopFlow through MCP. It also fixes the frame margin in Anchor Update and space detection for slanted objects. Commands, windows, and the toolbar are unchanged. Existing files open directly.

- Adds a guide for AI assistants. Ask the AI to run `LFDocument` through MCP to get it; you do not need to find any file. A copy, `AI_GUIDE.md`, is also in `Documents\LoopFlow`. See the README for how to connect and what to say
- The user manuals are installed for the AI to read, so you can ask it how a feature works or have it teach you step by step
- An AI can run every LoopFlow command. When information is missing, no window opens; it returns the question and the options, and nothing is written
- `LFAnchorUpdate`: keeps the frame margin set at registration. Previously, when the 3D model changed in two or more directions, it switched to 50 without telling you. Now, if the margin of an older frame cannot be worked out, the frame is listed
- `LFAnchorFrame` and `LFAnchorUpdate`: a section with no linework is no longer updated, and the message tells you how to restore it. Previously it was reported as updated
- Fixes toolbar buttons possibly running the older LoopFlow installed in Rhino 8 the first time Rhino 9 opens after an upgrade
- `LFNexus`: the space of slanted or rotated objects is decided from their actual outline, so you are no longer asked just because the bounding box touches the next room
- Quit Rhino completely after install, then reopen it

---

## [2.5.1] - 2026-12-30

Install this version. Fixes Laser binding to the wrong source, 3D references disappearing, and rotated models that could not be published. Commands and the toolbar are unchanged. Existing files open directly, and registered Anchor Frames do not need to be redone.

- `LFTaggerLaser`: Reflected ceiling plans in Rhino 9 bind to the ceiling instead of the floor; plans near the origin are no longer misaligned; clicking a door or window opening no longer lists the wall the ray did not touch. Please check Tags you bound earlier on ceiling plans or at openings
- `LFSyncWorksession`: waits until the 3D file has finished saving before refreshing; if a reference goes missing, it lists the file name and asks you to attach it again
- `LFNexus` and `LFPublishExchange`: after a model is rotated in plan, rooms that share a wall line are no longer reported as overlapping
- `LFNexus` Dictionary sync fills in a missing Type ID on existing layers and never changes existing values
- `LFCatalog`: if you changed the drawing name in a page name but have not run Layout ID, it stops and tells you instead of using the old name
- `LFTaggerLayoutID`: after updating the number, clears the red disconnected style left on `TAG_ELEV_0` by copied pages; locked Tags are unchanged; when it fails, each page is listed only once
- `LFExtractCP`: the list no longer includes the general 2D layer `M2D`
- After model data is written successfully, the message asks you to run option 6 to validate instead of saying the model cannot be published
- Rhino 9 is the main version for development and testing. Rhino 8 can still be installed but is no longer tested for every release; please report problems in Issues
- Quit Rhino completely after install, then reopen it

---

## [2.5.0] - 2026-12-28

Install this version. Language display fixes: field names on objects now follow the interface language. Commands and the toolbar are unchanged.

- With the English interface, object fields are written with English names such as `_03_Type ID`. Previously they were always written in Chinese
- After you choose a language in `LFLanguage`, LoopFlow field names in the open file change to that language right away; their values stay the same. Save the file afterward. For another file, open it and run the command again
- `LFNexus` option 5 and `LFPublishExchange` also change the objects they process to the current language. If the Chinese and English versions of a field hold different values, both are kept and the object is selected for you to decide
- Message punctuation, confirmation buttons, save dialogs, and Data Viewer follow the interface language; validation messages use the same field names as the objects
- Data Viewer no longer reports a missing Level ID on ordinary 3D objects
- The Item Tag number hint in the official `Tag_Blocks.3dm` is now `Code`

**Compatibility with earlier versions**

- Existing files open directly in 2.5.0 with no conversion. If you keep using the Chinese interface, field names do not change
- Once field names are in English, 2.4.0 and earlier cannot read them and treat those fields as empty. Update every computer that shares the files to 2.5.0 before switching to English
- If you must go back to an earlier version, first switch to 正體中文 with `LFLanguage` in 2.5.0 and save the file
- Quit Rhino completely after install, then reopen it

---

## [2.4.0] - 2026-12-21

Install this version. Safety update: fixes from a full feature review that prevent data loss and wrong drawings. Commands and the toolbar are unchanged.

- Publishing is safer: a failed publish never touches the backup; checking a lock no longer closes another Rhino; a lock left by another computer is offered for release only after 30 seconds; publishing from a drawing-only file, replacing most objects, or publishing from a different 3D file stops or asks first; after Save As, the main model continues publishing
- A damaged Registry, a renamed project, or a missing Registry stops with clear next steps
- Extract defaults to Add New; Replace changes only the old drawing you choose and deletes it only after the new copy is complete
- Choosing a broken Dictionary no longer changes the project settings; settings are written safely
- Tags are not marked disconnected while the Registry is temporarily unavailable; rebinding, a different revision, or a different project shows them as out of date
- Index Tags follow the sheet ID; after inserting or deleting pages or changing the start number, you are asked to run Layout ID first; duplicate drawing numbers are flagged
- Several drawing lists can be kept separately; spaces use the actual boundaries; ID conflicts skip only the affected objects; Anchor no longer mismatches sections or creates extra frames
- Every stop message explains the next step, in Traditional Chinese and English
- After installing: the first TAG-O run shows older Tags as out of date; run Infuser once. Tags that were wrongly marked disconnected before still need rebinding. Quit Rhino completely after install

---

## [2.3.0] - 2026-12-13

This GitHub tag organizes the source and public documentation: the current file list no longer includes the older source and packaging script, and the command guide is shorter for first-time users. Rhino commands and the toolbar are unchanged. The current Package Manager package remains 2.2.6.

---

## [2.2.6] - 2026-12-03

Install this version. Same workflow as 2.2.5, plus:

- The Package Manager description now reads: LoopFlow for Rhino: A semi-automated design and documentation workflow from SD through DD to CD.
- Commands and the toolbar are unchanged
- Do not overwrite `v2.2.5`. Quit Rhino completely after install

---

## [2.2.5] - 2026-11-23

Install this version. Same workflow as 2.2.3, plus:

- Anchor Update sits after Anchor Frame. After the 3D model changes size and the 2D section is rebuilt, it updates the existing frames so Laser stays aligned
- Extract copies section Text Dots to `LoopFlow_Extract::Text`, so Anchor Frame can name the extracted drawing
- Do not overwrite `v2.2.3`. Quit Rhino completely after install

---

## [2.2.3] - 2026-11-17

Install this version. Same workflow as 2.2.2, plus:

- The Package Manager thumbnail is the light icon. Toolbar icons and commands are unchanged
- Do not overwrite `v2.2.2`. Quit Rhino completely after install

---

## [2.2.2] - 2026-11-17

Install this version. Same workflow as 2.2.1, plus:

- Toolbar icons and the Package Manager icon are replaced. Commands are unchanged
- Do not overwrite `v2.2.1`. Quit Rhino completely after install

---

## [2.2.1] - 2026-11-17

Install this version. Same workflow as 2.2.0, plus:

- The five Rhino 9 clipping toolbar icons are embedded, so Rhino 8 shows the same artwork
- The Document button’s right-click tooltip is `Language`
- Rhino 8 keeps the Align clipping drawings button so the toolbar matches Rhino 9. That command does not run on Rhino 8
- Do not overwrite `v2.2.0`. Quit Rhino completely after install

---

## [2.2.0] - 2026-11-17

Install this version. Rhino 8 and Rhino 9 share one package.

- Rhino 9 section blocks can be registered, extracted, and used by Grab and Laser without exploding them
- For ceiling drawings, Anchor Frame asks whether the drawing was flipped by hand or made with Rhino 9 Reflected projection
- Nexus can restore a UUID copied by `MatchProperties` when it can confirm the original object
- The package includes the updated LoopFlow toolbar
- Do not overwrite `v2.1.1`. Quit Rhino completely after install

---

## [2.1.1] - 2026-11-10

Install this version. Same workflow as 2.1.0, plus:

- Toolbar buttons now have dedicated light and dark SVG artwork for Rhino 8 themes
- Do not overwrite `v2.1.0`. Quit Rhino completely after install

---

## [2.1.0] - 2026-10-12

Install this version. Same workflow as 2.0.7, plus:

- Stacked plan drawings: when a Laser click hits more than one Anchor Frame, choose the frame by its Text Dot name, then continue to the existing material choice
- Run Anchor Frame again on an older frame to store that name. Until then, the list shows the frame's object name. Index still stops when more than one frame matches
- Do not overwrite `v2.0.0`–`v2.0.7`. Quit Rhino completely after install

---

## [2.0.7] - 2026-08-26

Install this version. Same workflow as 2.0.6, plus:

- Project files now live in `_LoopFlow_Config/loopflow/` next to the saved `.3dm` (`LoopFlow_Project.json`, Registry, logs)
- Opening a 2.0.6 project once moves the old root-level config, Registry folders, and logs into `loopflow/`. Older `exchange/` registries are not moved; publish again
- Do not mix 1.x and 2.0. Do not overwrite `v2.0.0`–`v2.0.6`. Quit Rhino completely after install

---

## [2.0.6] - 2026-08-26

Install this version. Same workflow as 2.0.5, plus:

- Objects on `00_STR` structure layers no longer get 2.0 object metadata. The next Write Model Metadata run clears leftover UserText on those objects. Type layers and layer `lf_type_id` are still created
- Grab and Laser do not bind Tags to structure objects
- Grab `TAG_ITEM` needs the furniture Block in the same `.3dm` as the Tag. A 2D/3D worksession split cannot pick furniture from a linked file
- Quit Rhino completely after install. Do not mix 1.x and 2.0. Do not overwrite `v2.0.0`–`v2.0.5`

---

## [2.0.5] - 2026-08-25

Install this version. Same workflow as 2.0.4.

- The LoopFlow toolbar file now includes a visible group, so the buttons can appear after Package Manager install
- If the toolbar is still blank, change Toolbars back to Default, open the package `LoopFlow.rui`, and check LoopFlow
- Do not mix 1.x and 2.0 in the same project. Do not overwrite `v2.0.0`, `v2.0.1`, `v2.0.2`, `v2.0.3`, or `v2.0.4`

---

## [2.0.4] - 2026-08-25

Install this version. Same workflow as 2.0.3.

- Updated official `Tag_Blocks.3dm`
- After a version change, the next product command replaces official files in `Documents\LoopFlow` so they match the installed package. Extra files in that folder are left alone. Copy them into each project again if you need the new Tag blocks
- Do not mix 1.x and 2.0 in the same project. Do not overwrite `v2.0.0`, `v2.0.1`, `v2.0.2`, or `v2.0.3`

---

## [2.0.3] - 2026-08-23

Install this version. Same workflow as 2.0.2.

- Tag and other commands find the installed package after Rhino copies the script to a temp folder
- Do not mix 1.x and 2.0 in the same project. Do not overwrite `v2.0.0`, `v2.0.1`, or `v2.0.2`

---

## [2.0.2] - 2026-08-23

Install this version. Same workflow as 2.0.0 / 2.0.1.

- Include `tag_templates.json` in the yak so Laser, Grab, Index, Infuser, and TAG-O can find Tag templates after a Package Manager install
- Do not mix 1.x and 2.0 in the same project. Do not overwrite `v2.0.0` or `v2.0.1`

---

## [2.0.1] - 2026-08-22

Package Manager listing only. Same product as 2.0.0.

- Package icon and a short purpose description
- Install from Package Manager or the `v2.0.1` yak. Do not mix 1.x and 2.0 in the same project

---

## [2.0.0] - 2026-08-22

Rebuild for Rhino 8. Install with one `.yak`. Do not mix 1.x and 2.0 in the same project.

- Excel Dictionary (Chinese or English headers), Type layers, space frames, write/validate metadata, and a published Registry
- Tags, Layout ID, Catalog, Infuser, TAG-O (marks stale or disconnected tags; no auto-repair)
- Anchor Frame, Extract, Duplicate Layout, Worksession, bilingual UI
- Official `Tag_Blocks.3dm` and Dictionary templates copy to `Documents\LoopFlow` on first command
- Cabinets, 2D tools, and quantity takeoff are not in 2.0

---

## [1.0.0] - 2026-04-23

First public release.

### Commands
- **LF_Nexus** — Data hub: Dict. to Layer, SpaceBoundary, TagTrigger, TagChecker, Layer to Dict.
- **LF_Cabinet_Suite** — Cabinet generator (30 combinations) with BOM dimension data
- **LF_Push_3D_to_JSON** — Push 3D object data to Project_Registry.json
- **LF_Anchor_Frame** — Generate anchor frame for Tagger commands
- **LF_Tagger_Layout_ID** — Auto-number Layout sheets and write to title blocks
- **LF_Tagger_Laser / LF_Tagger_Grab** — Link material/furniture/door Tag Blocks to 2D drawing data
- **LF_Tagger_Index** — Link elevation/section index Tag Blocks to Detail Views
- **LF_Infuser_Part / LF_Infuser_All** — Write data into Tag Blocks
- **LF_2D_DW_Gen** — Generate 2D door/window symbols (8 door + 3 window styles)
- **LF_2D_Cabinet_Gen** — Generate 2D cabinet symbols
- **LF_2D_Shelf_Gap** — Generate equally spaced shelf dividers
- **LF_Sync_Worksession** — Multi-user worksession sync
- **LF_Dictionary_Editor** — Open dictionary Excel directly
- **LF_Data_Viewer** — Inspect UserText data on 3D objects
- **LF_Extract_CP** — Extract Section Tools output by color to new layers
- **LF_Duplicate_Layout** — Duplicate selected Layouts in batch
- **LF_TAG-O** — View all Tag Block states (linked / unlinked / broken)
