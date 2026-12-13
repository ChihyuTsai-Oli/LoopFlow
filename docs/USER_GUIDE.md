# LoopFlow 2 overview

LoopFlow keeps Rhino model data connected to 2D drawings. You choose when to run each step. When the model changes, update its data and continue working with the existing drawings.

![LoopFlow 2 overview](./images/guide/LoopFlow_v2_overview.svg)

## Workflow

1. **Model and prepare the Dictionary:** Model in Rhino as usual, define finishes and work items in the Excel Dictionary, and place objects on the matching layers.
2. **Write and publish model data:** Use `LFNexus` to prepare storey, space, and object data. After validation, run `LFPublishExchange` to hand that data to the drawings.
3. **Make 2D drawings:** Use Rhino's Section / Clipping Drawing tools for plans, elevations, or sections. Then register Views, arrange Layouts, and place Tags.
4. **Show and check data:** Bind Tags, fill them with `LFInfuserPart` or `LFInfuserAll`, and use `LFTagO` to see which Tags need updating.

Data flows from the **3D model to the 2D drawing**. You still arrange sheet numbers, remarks, and other manual drawing content. You can pause after any stage and continue later.

## Project files

Save the `.3dm` first. Its folder is the project folder; keep the Excel Dictionary beside it. When changing computers, move the whole project folder so the model, Dictionary, and LoopFlow settings stay together.

## Where to go next

- What each command is for: [command reference](./COMMANDS.md)
- How to fill or review Excel: [Dictionary guide](./Dictionary_GUIDE.md)
- How to choose Tags and read automatic or manual fields: [Tag Block reference](./TAG_BLOCKS.md)

---

[Documentation index](./README.md) · Overview · [Excel Dictionary](./Dictionary_GUIDE.md) · [Commands](./COMMANDS.md) · [Tag Blocks](./TAG_BLOCKS.md)
