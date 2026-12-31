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

Starting with 2.6.0, LoopFlow installs with a guide written for AI assistants. Through MCP, an AI can run every LoopFlow command in Rhino 9. When information is missing, it asks you first instead of opening a window. You can hand over at any stage and take back control at any time.

You still create sections with Rhino and place the Tag Blocks yourself. The AI must get your consent before publishing, replacing linework, or renumbering sheets.

1. In Rhino 9, install McNeel's `Rhino-MCP-Platform` from `PackageManager`, then follow the [official instructions](https://mcneel.github.io/RhinoAI/) to connect your AI.
2. Run any LoopFlow command once so the guide is copied to `Documents\LoopFlow`.
3. Copy the whole project folder. In Rhino, open the copied `.3dm` files directly, then attach the copied 3D file to the 2D file. Do not open the `.rws` and swap the 3D file; that empties the section linework.
4. Tell the AI:

> Read `Documents\LoopFlow\AI_GUIDE.md` first, then follow it to work on the Rhino file I have open. Start by telling me the current project status. Do not change anything.

You can then say "Validate the model data, and if it passes, ask me whether to publish" or "Update the Tags on this page and list the ones that are not bound."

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
