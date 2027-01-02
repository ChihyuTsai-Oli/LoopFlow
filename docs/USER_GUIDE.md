# LoopFlow 2 Overview

LoopFlow keeps Rhino model data connected to 2D drawings. You choose when to run each step. When the model changes, update its data and continue working with the existing drawings.

![LoopFlow 2 overview](./images/guide/LoopFlow_v2_overview.webp)

## Workflow

1. **Model and prepare the Dictionary:** Model in Rhino as usual, define finishes and work items in the Excel Dictionary, and place objects on the matching layers.
2. **Write and publish model data:** Use `LFNexus` to prepare storey, space, and object data. After validation, run `LFPublishExchange` to hand that data to the drawings.
3. **Make 2D drawings:** Use Rhino's Section / Clipping Drawing tools for plans, elevations, or sections. Then register Views, arrange Layouts, and place Tags.
4. **Show and check data:** Bind Tags, fill them with `LFInfuserPart` or `LFInfuserAll`, and use `LFTagO` to see which Tags need updating.

Data flows from the **3D model to the 2D drawing**. You still arrange sheet numbers, remarks, and other manual drawing content. You can pause after any stage and continue later.

## Project files

Save the `.3dm` first. Its folder is the project folder; keep the Excel Dictionary beside it. When changing computers, move the whole project folder so the model, Dictionary, and LoopFlow settings stay together.

## Things to remember

- Each project is published from one 3D main model only. To switch or hand over the main model, use Save As on the original; do not copy and paste into a new file.
- After 3D dimensions change, rebuild the 2D section first, then run `LFAnchorUpdate`.
- Text Dots from Extract are on the `LoopFlow_Extract::Text` layer.
- Objects on `00_STR` structure layers are not Tag sources.
- When several computers share files, use the same LoopFlow version and interface language on all of them. Field names follow the language, and 2.4.0 or earlier cannot read English field names.
- After splitting or rebuilding objects, run `LFNexus` option 5 and follow the prompts, rebind the affected Tags, then validate and publish. Do not edit `_07_UUID` by hand.

---

[LoopFlow Navigation](./README.md) · Overview · [Excel Dictionary Guide](./Dictionary_GUIDE.md) · [Commands](./COMMANDS.md) · [Tag Block Reference](./TAG_BLOCKS.md) · [Working with AI](../README.md#working-with-ai) · [Tutorials](https://www.youtube.com/@Chihyu-Oli/playlists)
