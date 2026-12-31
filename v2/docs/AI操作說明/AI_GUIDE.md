# LoopFlow: guide for AI assistants

This guide is for an AI that operates Rhino through MCP. You need only this file and an installed copy of LoopFlow, not the source code.

LoopFlow writes data onto 3D model objects, checks it, and publishes it as a record (the Registry). Tags in the 2D drawings read that record. Data flows from 3D to 2D only.

## 1. Ask the user first

1. Is the open file the original or a copy? **Use a copy the first time.** Copy the whole project folder: the `.3dm` files, the Excel Dictionary, and `_LoopFlow_Config`. In the copy, open the 2D `.3dm` directly and attach the copied 3D file. Do not open the `.rws` and swap the 3D file; that empties the sections.
2. Which `.3dm` is the 3D main model, and which is the 2D drawing file? If several Rhino windows are open, confirm which file is in which.
3. How far should this session go? Should the file be saved at the end?

Do not assume. Without consent, do not save, publish, or overwrite files.

## 2. Connect to LoopFlow

Run this in Rhino's Python 3:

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

Start every script with this block. To operate LoopFlow you need three functions. To switch pages, select objects, or save, use Rhino itself:

- `ai.status(doc)`: read-only. Project name, Dictionary, published revision, and counts.
- `ai.status(doc, "tags")`: read-only details. Use `objects`, `spaces`, `sections`, `pages`, `tags`, or `catalogs`. Get all IDs from here.
  - `pages` lists which section each Detail shows (`section`) and its paper extents (`box`: left, bottom, right, top)
  - `tags` lists each Tag's page, paper extents, whether it is bound or locked, which command binds it (`bind`), and its current source (`source`). If `bind` is empty, the Tag needs no binding. Match `source` with `uuid` under `objects` in the 3D file to see which object it is bound to
- `ai.run("CommandName", doc, answer_name=value, ...)`: run a command.

**Do not run `LF...` commands through the Rhino command line** (such as `RunScript` or `run_command`). Those are for people. `run_command` only returns how to get this guide; `RunScript` opens windows that wait for clicks, and MCP will hang.

## 3. Read the result

| `status` | Meaning | What to do |
|---|---|---|
| `ok` | Done | Tell the user what `message` says |
| `ok_with_warnings` | Done, with something to look at | Pass on `message` and `notices` |
| `needs_input` | An answer is missing. **Nothing was written** | Read `questions`; see below |
| `blocked` | A condition is not met. Nothing was written | `message` gives the cause and the next step. Follow it; do not work around it |
| `cancelled` | Cancelled. Nothing was written | Nothing |
| `failed` | An error occurred and changes were rolled back | Stop, and give the user `message` and `details` |

Each question in `needs_input` has `answer` (the answer name), `message` (the question), and sometimes `options` (pass the `value`).

- If it is a **choice or a confirmation**, relay the question and options to the user as they are. Then run again with the new answer plus the earlier ones.
- If it asks for **object IDs** and the user has already said which object, you may find it yourself in `options` or `ai.status`.
- Set `confirm`, `accept_changes`, `release_lock`, or `new_identity` to `True` only after the user has seen that question and agreed. Never fill them in ahead of time.
- For commands that ask for `confirm`, run once without `confirm` and relay the question you get back. Asking that once is enough; do not ask beforehand as well.
- If `answer` starts with `unsupported:`, ask the user to run that command in Rhino.

A result with `ok` can also carry `questions`: the rest is done, and those items still need an answer.

## 4. What you may do on your own

**Run directly**: `ai.status`, `LFNexus` with `check` or `verify`, `LFDataViewer`. They do not change the model, the drawings, or the published record; `verify` selects objects that have problems. Only in a brand-new project, the first `check` or `verify` creates the settings file `_LoopFlow_Config\loopflow\LoopFlow_Project.json`.

**Explain what will change and get consent first**: everything else. Publishing, replacing linework, renumbering sheets, and clearing a drawing index also ask for `confirm`.

**Leave to the user**: installing and updating LoopFlow, creating sections with Rhino (Clipping Drawing), creating Layouts and placing Tag Blocks, and deciding materials and space names.

## 5. Workflow

In the 3D main model:

1. `ai.run("LFNexus", doc, step="check")`
2. `step="sync"`: create layers from the Dictionary. The first time it asks for `prefix` (project name) and `dictionary`
3. `step="level"`: storey frames. Give `kind` (`FFL` or `FL`), `objects` (closed curves), and `datum` (elevation value)
4. `step="space"`: space frames. Give `objects` and `name`. Each frame must lie completely inside one storey frame
5. `step="write"`: write object data. It may also ask for `spaces`, `new_identity`, or `registry`
6. `step="verify"`: validate
7. `ai.run("LFPublishExchange", doc)`: publish. Publish only from the 3D main model, never from the 2D file

In the 2D drawing file:

8. The user creates sections with Rhino
9. `LFAnchorFrame`: link each section to the 3D model. After 3D dimensions change and the sections are regenerated, run `LFAnchorUpdate` instead
10. `LFTaggerLayoutID`: number the sheets. It returns a table of the changes first
11. Bind Tags: `LFTaggerLaser` (by drawing position), `LFTaggerGrab` (by source object), `LFTaggerIndex` (section and elevation index). How to choose: use Laser for objects that are not cut and whose surface is visible, such as floors; use Grab for objects that are cut, such as wall finish lines; always use Grab for furniture. If you are not sure which object to tag, ask the user. The Laser point must be inside a Detail and on the object to tag. Tags often sit outside the Detail, so do not use the Tag's own position. If you do not know the coordinates, switch to the page, select the Tag, and ask the user to run `LFTaggerLaser` and click; then check `source`
12. `LFInfuserPart` or `LFInfuserAll`: fill Tags with the published data
13. `LFTagO`: find outdated or disconnected Tags. It marks the drawing: outdated Tags show `!` in orange, disconnected Tags show `?` in red. `unbound` means the Tag has no source now, not that its binding is broken; it also shows `?` on the drawing
14. Use `LFCatalog` for a drawing index when needed

After the model changes, repeat from step 5, then run steps 12 and 13 again.

## 6. Commands and answers

Unknown answer names are rejected. `ai.commands()` prints the full list.

| Command | Answers |
|---|---|
| `LFNexus` | `step`: `check`, `sync`, `level`, `space`, `write`, `verify`. See section 5 for the rest. `spaces` is `{object ID: space name}`; `registry` is `reuse` (continue the old project record) or `new` |
| `LFPublishExchange` | `confirm`; asks `accept_changes` or `release_lock` when something needs a decision |
| `LFExportTypeLayers` | None. Exports the current layers to Excel |
| `LFOpenDictionary`, `LFOpenDictExport` | None. Opens Excel on the user's computer |
| `LFDataViewer` | `objects`. For 3D objects. A Tag shows many missing values here, which is normal; for Tags, use `ai.status(doc, "tags")` |
| `LFAnchorFrame` | `objects`: the Block ID of one section. `offset`: frame margin, 50 by default. `ceiling`: asked for ceiling plans only; `reflected` for Rhino's reflected ceiling, `manual` if it was mirrored by hand |
| `LFAnchorUpdate` | None |
| `LFExtractCP` | `sections`, `mode` (`add`, `replace`, `skip`); replacing also asks for `drawing` and `confirm` |
| `LFDuplicateLayout` | `pages`, `count` (1 by default) |
| `LFTaggerLayoutID` | `confirm`; asks `title_frames` when there are unregistered Blocks |
| `LFTaggerLaser` | `tag`, plus `point` (2D model coordinates `[x, y]`) or `page_point` (Layout paper coordinates). Asks `source` or `frame` when several overlap |
| `LFTaggerGrab` | `tag`, `source` |
| `LFTaggerIndex` | `tag`, `detail` |
| `LFInfuserPart` | `page`; uses the current Layout page if omitted |
| `LFInfuserAll`, `LFTagO` | None |
| `LFCatalog` | `action`: `number_points`, `name_points` (with `points`), `build` (with `sheets`, `confirm`), `reset` (`confirm`), `export` (`path` is optional). Give `catalog` when there are several |
| `LFSyncWorksession` | `watch`: `True` to start watching, `False` to stop. Give `True` again while watching, and `last` in `details` shows the latest refresh result |
| `LFLanguage` | `language`: `zh-TW` or `en`. Renames the object fields in the current file |
| `LFDocument` | None. Opens the documentation page and the template folder on the user's computer, so run it only when the user wants to look at them. If the user asks you to run it to get the guide, you are already reading it and do not need to run it; use `ai.guide()` to read it again |

If no interface language has been chosen on this computer, every call asks for `language` first. Ask the user, then add `language="en"` or `"zh-TW"` to the same call.

## 7. Data on objects

Data is stored as Attribute User Text. Field names differ between the Chinese and English interfaces, but the meaning is the same.

**The user may edit** fields whose names end in `*`, such as `_02_Construction*` and `_08_Remarks*` (in Chinese, `_02_建構狀態*` and `_08_備註*`). Change the object's User Text in Rhino, then write, validate, and publish again.

**Never edit directly**:

- `_07_UUID`, `_03_Type ID`, `_09_Space ID`, and every field starting with `lf_`
- Any file in the `_LoopFlow_Config` folder, including `Project_Registry.json`
- Tag display fields filled by LoopFlow. Change the 3D source, then publish and fill the Tags again

Damaging these disconnects Tags from their sources. To change a material type, edit the Dictionary or move the object to the correct layer, then repeat steps 5, 6, and 7.

Do not move the model into a new file by copy and paste or import and then publish from it; object IDs would change. To switch the main model, have the user use Save As.

## 8. When using MCP

- **Do not detach the 3D reference in the 2D file.** As soon as it is detached, Rhino empties the section linework on its own, without a message. To refresh references, start watching with `LFSyncWorksession` **before** the 3D file is saved, then check `last` a few seconds after the save.
- Before saving the 2D file, check `empty_sections` in `ai.status(doc)`. If it is not 0, do not save. Tell the user which section is empty (`ai.status(doc, "sections")`), and ask them to attach the 3D file, select the Clipping Plane, and run `UpdateClippingDrawings`.
- If two Rhino windows are open, name the one you mean in every call, and check `document` in `ai.status` first.
- Do not create a new file, clear the document, or import in place of opening while the user's file is loaded.
- Let the user open the `.rws` and any second file.
- LoopFlow does not save the file for you. Publishing and Dictionary sync write to the project folder at once, and Rhino's Undo cannot reverse that.
- Work one step at a time, and report each result before the next step.

## 9. When you finish

Tell the user which steps ran, the published revision, which Tags are still outdated or unbound, whether the file was saved, and what is left for them to do.

## 10. When the user asks how something works

The user may ask what a feature does, what to watch out for, or ask you to teach them. Read the matching manual before you answer:

- `ai.guide("overview")`: workflow overview and project files
- `ai.guide("commands")`: what each command is for
- `ai.guide("dictionary")`: how to fill in the Excel Dictionary
- `ai.guide("tags")`: Tag Blocks and the status shown on drawings

When you answer:

- Start with these manuals and this guide. They match the version the user has installed.
- If that is not enough, you may look at LoopFlow on GitHub: <https://github.com/ChihyuTsai-Oli/LoopFlow>. It has illustrations, release notes, and discussions. The website describes the latest version, so if it differs from the installed manuals, follow the manuals, and tell the user when an answer comes from the website.
- If nothing covers it, or you cannot go online, say you are not sure. Do not guess. Point the user to <https://github.com/ChihyuTsai-Oli/LoopFlow/discussions> for questions, or <https://github.com/ChihyuTsai-Oli/LoopFlow/issues> if it looks like a bug. Do not post for them.
- Describe steps for people with toolbar buttons or command names. Do not tell the user to run `ai.run`.
- Do not modify files when the user is only asking. You may use `ai.status(doc)` to look at the current project and use it as the example.

If the user wants to learn the whole workflow, first ask what they want to do and how far they have got. Then teach one step at a time: why it is needed and what they will see afterward. Ask one short question to check each step before moving on. For hands-on practice, confirm it is a copy as in section 1, and let the user choose whether to do it themselves or have you do it.
