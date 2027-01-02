# LoopFlow 2 Commands

This guide explains what each command is for. For the overall drawing workflow, see the [Overview](./USER_GUIDE.md). For Dictionary fields, see the [Excel Dictionary Guide](./Dictionary_GUIDE.md). For Tag display fields, see the [Tag Block Reference](./TAG_BLOCKS.md).

Save your Rhino `.3dm` before you begin. You can enter these command names in the Rhino command line.

![LoopFlow 2 command reference](./images/guide/LoopFlow_v2_command.webp)

## Dictionary and model

<a id="01-open-official-dictionary"></a>
### `LFOpenDictionary` — Open the official Dictionary

Open the project's Excel Dictionary to review or edit layer and type information. This is the source used when syncing the model.

<a id="02-open-exported-dictionary"></a>
### `LFOpenDictExport` — Open the exported Dictionary

Open a Dictionary exported from the current model and compare it with the official one. The exported copy is for review, not for use as the official Dictionary.

<a id="03-export-dictionary"></a>
### `LFExportTypeLayers` — Export layer data

Export current Rhino layer information to Excel to see differences from the official Dictionary. You can then update the official Dictionary by hand.

<a id="04-nexus-project-console"></a>
### `LFNexus` — Project console

Bring Dictionary data into the Rhino model and prepare the storey, space, and object data used in drawings. The console has six actions:

1. Check the project
2. Sync Type Layers from the Dictionary
3. Register storey frames
4. Register space frames
5. <a id="5-write-model-metadata"></a>Write model data
6. Validate model data

Usually, register the frames before writing and validating object data. Validation checks the model without changing it.

Option 5 lists objects with uncertain IDs. Choose No to skip them and update the other objects. After assigning new IDs, check existing Grab/Laser Tags and run option 6. Resolve all ID conflicts before publishing.

After splitting or rebuilding objects, their original IDs may no longer match: run option 5 and confirm new IDs when asked, rebind the Tags that pointed to those objects, then run option 6 and publish. Do not edit an object's `_07_UUID` by hand.

For slanted objects, the space is decided from the actual outline; you are asked only when an object really sits in two spaces. Spaces with the same name have numbered entries. Select an entry to preview its boundary. If options 5 or 6 find objects outside registered spaces (EXT), the summary asks you to run options 3 and 4 first, and those objects stay selected.

### `LFPublishExchange` — Publish exchange data

Publish validated model data for use in 2D drawings. Publish again after model data changes so Tags can use the latest information.

Each project is published from one 3D main model only; do not publish from a drawing-only file. To switch or hand over the main model, use Save As on the original model and publish from the new file. Copying and pasting into a new file changes the object IDs, so existing data no longer matches.

## Sections and drawings

### Rhino Section / Clipping — Create sections

Use Rhino's built-in tools to create plans, elevations, or sections. LoopFlow works with the drawings these tools produce.

### `LFAnchorFrame` — Register a View

Link a 2D section to the 3D model so Laser Tags can find model sources from drawing positions. Run Anchor Frame for initial registration and after changing the cut position, rotating or mirroring the drawing. It reuses the frame linked to that Clipping Plane.

### `LFAnchorUpdate` — Update a View

When 3D dimensions change, rebuild the 2D section first, then run Anchor Update. The frame keeps the margin set at registration; if the margin of an older frame cannot be worked out, 50 is used and the frame is listed. If it cannot tell whether a frame belongs to the original or the extracted drawing, it lists the frame and leaves it unchanged. Run Anchor Frame on the intended drawing.

Keep the 3D file attached to the 2D file. When it is detached, Rhino empties the section linework on its own. Anchor Update skips empty sections and lists their names. To restore them, attach the 3D file again, select the Clipping Plane, and run `UpdateClippingDrawings`.

### `LFExtractCP` — Extract linework

Copy a Rhino section into independently editable linework for another drawing while keeping the original section. Text Dots in the section are placed on the `LoopFlow_Extract::Text` layer.

When run again, Add New is the default. Replace changes only the old drawing you choose, and deletes it only after the new copy is complete; manually edited drawings cannot be replaced.

## Layouts and drawing list

<a id="a4-duplicate-layout"></a>
### `LFDuplicateLayout` — Duplicate Layouts

Copy one or more Layouts to create new pages with the same arrangement. Number the copies and bind their Tags afterward.

<a id="07-sheet-numbering"></a>
### `LFTaggerLayoutID` — Number and name sheets

Use the Layout page names to assign drawing numbers and titles and create sheet data used by other drawing tools. Run it again after adding, removing, or reordering pages.

### `LFCatalog` — Create a drawing list

Use numbered Layouts to place drawing numbers and titles on a drawing-list page. You can also export the list as text. After changing a drawing number or name in a page name, run `LFTaggerLayoutID` first.

If the file contains several lists, choose one by page name and list ID. Assigning anchors, generating text, exporting and clearing apply only to that list. One list can span multiple pages. Run the command again to switch lists.

## Tag data

<a id="09-laser-projection"></a>
### `LFTaggerLaser` — Bind by drawing position

Click a position on the drawing to find the corresponding 3D model object and bind it to a Tag. Use it with a registered section View. Objects on `00_STR` structure layers are not Tag sources. Clicking a door or window opening finds the object behind it.

<a id="10-direct-grab"></a>
### `LFTaggerGrab` — Bind by selecting a source

Select an object, section curve, or furniture block directly as the Tag source. Objects on `00_STR` structure layers are not Tag sources. Furniture must be a block in the active drawing file. Linked or unverified furniture leaves the existing binding unchanged.

<a id="11-index-to-view"></a>
### `LFTaggerIndex` — Bind an index to a View

Bind a section or elevation index Tag to a Detail so the index points to the intended drawing.

Laser, Grab, and Index are different ways to bind Tags. Choose the one that fits the Tag and source.

<a id="1213-infuse-data"></a>
### `LFInfuserPart` — Update Tags on this page

Fill the display fields of Tags on the current Layout with published model and sheet data.

### `LFInfuserAll` — Update Tags on all pages

Fill Tag display fields across every Layout in the file. It does the same work as Part over a larger scope.

<a id="14-health-check-tag-o"></a>
### `LFTagO` — Check Tag status

Color bound Tags to show whether they are current, stale, or disconnected. It checks and colors them without repairing them automatically.

## Other tools

### `LFSyncWorksession` — Refresh reference models

Watch work files in the same folder and refresh Worksession references so drawings can show a newer model. The refresh waits until the 3D file has finished saving; if a reference goes missing, attach it again as prompted. Run it again to stop watching.

### `LFDataViewer` — View object data

Select an object to see its current ID, space, elevation, and other data without changing it.

### `LFDocument` — Open documentation

Open LoopFlow's public documentation entry and official templates folder.

### `LFLanguage` — Switch interface language

Switch the LoopFlow command interface between English and Traditional Chinese. LoopFlow field names on objects in the open file change to the same language; their values stay the same. Save the file afterward. For another file, open it and run this command again. Before switching to English, update every computer that shares the file to 2.5.0 or later; earlier versions cannot read English field names. You can also right-click the Document toolbar button.

## Using an AI

An AI does not press these buttons. It runs the same features by following the guide installed with LoopFlow. When an AI runs any `LF` command on the MCP command line, no window opens; it only receives that guide. Commands you run yourself are not affected. You can also ask the AI how the commands on this page work. For connecting and what to say, see [Working with AI](../README.md#working-with-ai).

| Category | Commands |
|---|---|
| The AI may run these directly; the model and drawings do not change | Answering questions and teaching, `LFNexus` project check and validation, `LFDataViewer` |
| The AI must explain and get your consent first | All other commands. `LFPublishExchange`, writing in `LFNexus`, `LFTaggerLayoutID`, replacing in `LFExtractCP`, and building or resetting in `LFCatalog` also list the details and ask again before running |
| You do these yourself | Create sections with Rhino, create Layouts, place Tag Blocks, and edit the Excel Dictionary |

---

[LoopFlow Navigation](./README.md) · [Overview](./USER_GUIDE.md) · [Excel Dictionary Guide](./Dictionary_GUIDE.md) · Commands · [Tag Block Reference](./TAG_BLOCKS.md) · [Working with AI](../README.md#working-with-ai) · [Tutorials](https://www.youtube.com/@Chihyu-Oli/playlists)
