[繁體中文版](./README_zh-TW.md)

An open-source workflow automation tool developed by [**蔡智聿 (Chihyu Tsai)**](https://intro.chihyu-tsai.com).

---

# LoopFlow

> **Embrace the loop. Let it flow.**

LoopFlow 2 is a Rhino 8/9-based, semi-automated design and documentation workflow built to carry a project from schematic design (SD), through design development (DD), to construction documentation (CD).

It is not another BIM system, but a workflow built on conventional CAD practices that selectively incorporates BIM concepts of data relationships and synchronization. LoopFlow does not require fixed templates or a parametric modeling workflow. You remain in control of every step while LoopFlow assists with data updates, drawing synchronization, and other repetitive work.

The main workflow stays inside Rhino, allowing model data, drawings, and Layout documentation to evolve continuously with the design. LoopFlow has been used on multiple real-world design projects. Its goal is to preserve Rhino's design freedom while reducing repetitive cleanup after design changes.

[Explore the design concept and use cases on ATLAS](https://chihyu-tsai.com/loopflow/lf/).

## Features

- Model in Rhino the way you already work. Define finishes and work items in an Excel Dictionary, then write that data into the model.
- After the model changes, write and validate again, then hand the passed revision to the drawings. 3D is not rewritten from the sheets.
- Cut plans, elevations, or sections with Rhino Section, then arrange sheet numbers, material tags, and elevation or section indexes.
- Stale or missing sources are marked on the drawing. You decide whether to rebind or update. LoopFlow does not change things on its own.
- When two computers or several people draw from the same folder, LoopFlow can watch the 3D files for updates.
- You decide when each step runs, and you can stop at any time. It is not a black box and will not run the whole chain by itself.

For complete command and workflow instructions, see the [LoopFlow Navigation](./docs/README.md).

## Quick start

- [Tutorial playlists](https://www.youtube.com/@Chihyu-Oli/playlists) (not all videos have been updated for LoopFlow 2 yet)

### Installation

1. Open Rhino 8 or 9, run `PackageManager`, search for `LoopFlow`, and install 2.6.0.
2. **Quit Rhino completely and reopen it.**

You can also download `loopflow-2.6.0-rh8_0-win.yak` from [Releases](https://github.com/ChihyuTsai-Oli/LoopFlow/releases/latest) and install from file.

After install:

- The first LoopFlow command asks English / 正體中文 if this computer has not chosen a language yet.
- Official `Tag_Blocks.3dm`, both Dictionary workbooks, and the AI guide copy to `Documents\LoopFlow`. If that default folder is missing (for example you moved it), any formal command copies it again. After you install a new version, the next command replaces those official files so they match the package. Extra files in that folder are left alone. Copy what you need beside your saved `.3dm`.
- If the toolbar does not appear after restart: **Tools → Options → Plug-ins**, enable **LoopFlow**. If it still does not show, type `LFDocument` once.
- If the toolbar is blank, in Toolbars change the file back to Default, then File > Open the package `LoopFlow.rui` and check LoopFlow.

## Basic workflow

1. Sync Type layers from the project Dictionary and write data into the Rhino model.
2. After validation passes, publish a Registry revision.
3. Create sections, elevations, or plans with Rhino Section Tools.
4. Create Layout numbers, material tags, and elevation or section index tags.
5. Infuse the published data into Tag Blocks so the model, drawings, and sheets point at the same revision.

Each step can pause, rerun, or continue later. You do not have to finish the chain in one sitting.

## Working with AI

Starting with 2.6.0, an AI can run every LoopFlow command in Rhino 9 through MCP, and explain how the features work. You can hand over at any stage and take back control at any time.

- **Operating**: when information is missing, the AI asks you first instead of opening a window. It must get your consent before publishing, replacing linework, or renumbering sheets
- **Questions and lessons**: ask how a feature works or what to watch out for, or have the AI teach you step by step with your own file
- **Your part**: create sections with Rhino, create Layouts, and place the Tag Blocks. When binding a Tag with Laser, the AI may ask you to click the position on the drawing

To get started:

1. In Rhino 9, install McNeel's `Rhino-MCP-Platform` from `PackageManager`, then follow the [official instructions](https://mcneel.github.io/RhinoAI/) to connect your AI.
2. Copy the whole project folder. In Rhino, open the copied `.3dm` files directly, then attach the copied 3D file to the 2D file. Do not open the `.rws` and swap the 3D file; that empties the section linework.
3. Run `MCPStart` in every open Rhino.
4. Give the AI the prompt below.

**In every new AI conversation, first have the AI run any `LF` command.** Connecting through MCP does not give the AI the guide. Running one does. The feature itself does not run and your files are not touched. Once the AI has the guide, ask your questions or have it work for you. Your own work is not affected.

> Use MCP to run `LFDocument` in the Rhino I have open, get the LoopFlow guide for AI, and follow it. Start by telling me the current project status. Do not change anything.

You do not need to find the guide file yourself. If that does not work, ask it to read `Documents\LoopFlow\AI_GUIDE.md`.

You can then say:

- "Validate the model data, and if it passes, ask me whether to publish."
- "Update the Tags on this page and list the ones that are not bound."
- "What is the difference between Laser and Grab? Which one fits the floor on this plan?"
- "I am new to LoopFlow. Teach me, starting with the Dictionary."

An AI can modify files, and publishing cannot be undone, so try it on a copy first. For the steps that ask you first, see [Commands](./docs/COMMANDS.md#using-an-ai).

## System requirements

- **Rhino 8 or Rhino 9** (2D drawings use native Section / Clipping Drawing). Rhino 9 is the main version for development and testing. Rhino 8 can still be installed but is no longer tested for every release; please report problems in [Issues](https://github.com/ChihyuTsai-Oli/LoopFlow/issues)
- Windows 10 or Windows 11

Bilingual interface: English / Traditional Chinese. Field names on objects follow the interface language; computers that share files should run the same LoopFlow version

## Support

- [Discussions](https://github.com/ChihyuTsai-Oli/LoopFlow/discussions): ask questions and share your experience
- [Issues](https://github.com/ChihyuTsai-Oli/LoopFlow/issues): report bugs or suggest improvements
- [Changelog](./CHANGELOG.md): review released changes

LoopFlow is a solo project designed and developed by an architect and interior designer through real-world practice. AI assists with coding and documentation, while workflow requirements, design decisions, and production validation remain grounded in the author's own professional experience.

Maintenance and response times vary with project workload.

## Related projects

These are separate projects and are not included with LoopFlow itself:

- [LoopFlow｜Rhino to Blender Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync)
- [LoopFlow｜Rhino to Octane Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync)
- [LoopFlow｜Rhino to MEP Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-MEP-Sync)
- [LoopFlow｜R2X Toolbar](https://github.com/ChihyuTsai-Oli/LoopFlow_R2X)

## License and credits

LoopFlow is released under the [MIT License](./LICENSE). See [CREDITS](./CREDITS.md) for the project background and acknowledgments.
