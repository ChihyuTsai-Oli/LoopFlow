# -*- coding: utf-8 -*-
"""NX-01 Console 開案檢查：缺設定停止、非 cm 可進入、取消不改 Rhino 狀態。"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.features.dictionary import schema
from loopflow.features.dictionary.layer_paths import SYSTEM_LAYERS
from loopflow.features.project.console import open_console
from loopflow.features.project.menu import parse_menu_choice, run_nexus_console
from loopflow.foundation.paths import CONFIG_DIR_NAME, PRODUCT_DIR_NAME
from loopflow.foundation.usertext import LEVEL_DATUM_KEY, LEVEL_ID_KEY, OBJECT_ID_KEY, SPACE_ID_KEY
from loopflow.platform.excel import write_table
from loopflow.platform.rhino.memory import MemorySession
from loopflow.platform.rhino.state import ObjectViewState

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_fixture import read_project_config, write_project_config  # noqa: E402

PROJECT_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"


def _valid_row():
    row = [None] * len(schema.DISPLAY_COLUMNS)
    values = {
        "layer_path": "00_STR_結構::Beam.樑",
        "construction_default": "Existing",
        "type_id": "EX-01",
        "type_display_name": "鋼筋混凝土",
        "estimation_unit": "樘",
        "measurement_rule": "COUNT",
        "elevation_basis": "BH",
        "remarks_default": "(手動輸入備註)",
    }
    for key, value in values.items():
        row[schema.MACHINE_KEYS.index(key)] = value
    return row


def _write_dictionary(root: Path) -> Path:
    path = root / "LoopFlow_Dictionary.xlsx"
    written = write_table(path, schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_valid_row()])
    if not written.ok:
        raise AssertionError(written.message)
    return path


def _session(root=None, **kwargs) -> MemorySession:
    """3dm 存在工作資料夾內；專案設定寫在同層的 _LoopFlow_Config/loopflow。"""
    unsaved = kwargs.pop("unsaved", False)
    config = kwargs.pop("config", {"project_id": PROJECT_ID})
    document_path = None
    if not unsaved:
        folder = Path(root if root is not None else tempfile.gettempdir())
        document_path = str(folder / "loopflow-nexus.3dm")
        if config is not None:
            write_project_config(folder, **config)
    session = MemorySession(
        document_text=kwargs.pop("document_text", {}),
        document_path=document_path,
        **kwargs,
    )
    session.add_object("a", selected=True, locked=False, hidden=False, color=(10, 20, 30), color_by_layer=False)
    session.set_document_modified(False)
    return session


class ConsoleOpenCheckTests(unittest.TestCase):
    def test_no_rhino_stops_without_creating(self):
        before = set(Path(tempfile.gettempdir()).iterdir())
        result = open_console()
        after = set(Path(tempfile.gettempdir()).iterdir())
        self.assertFalse(result.ok)
        self.assertEqual(result.stage, "rhino_session")
        self.assertEqual(before, after)

    def test_unsaved_document_blocks(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root, unsaved=True)
            result = open_console(session)
            self.assertFalse(result.ok)
            self.assertEqual(result.status, "blocked")
            self.assertEqual(result.blocking, ("unsaved_document",))
            self.assertFalse((root / CONFIG_DIR_NAME).exists())

    def test_missing_project_id_still_enters(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root, config=None)
            result = open_console(session)
            self.assertTrue(result.ok, result.message)
            self.assertIsNone(result.details["project_id"])
            stored = read_project_config(root)
            self.assertEqual(stored["schema_id"], "loopflow.project")
            self.assertEqual(stored["schema_version"], 1)
            self.assertTrue(any("選單 2" in item for item in result.warnings))

    def test_cm_session_lists_steps_and_does_not_write(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            result = open_console(session)
            self.assertTrue(result.ok, result.message)
            self.assertEqual(result.stage, "open_check")
            self.assertEqual(result.details["project_id"], PROJECT_ID)
            self.assertEqual(result.details["type_count"], 1)
            self.assertEqual(
                result.details["executable_steps"],
                (
                    "open_check",
                    "sync_type_layers",
                    "level_boundary",
                    "space_boundary",
                    "scan_apply_verify",
                ),
            )
            step_ids = [step["id"] for step in result.details["steps"]]
            self.assertEqual(
                step_ids,
                [
                    "open_check",
                    "sync_type_layers",
                    "level_boundary",
                    "space_boundary",
                    "scan_apply_verify",
                ],
            )
            self.assertTrue(all(step["status"] == "available" for step in result.details["steps"]))
            self.assertEqual(result.details["project_folder"], str(root))
            self.assertEqual(result.details["config_dir"], str(root / CONFIG_DIR_NAME / PRODUCT_DIR_NAME))
            self.assertFalse(result.details["registry_exists"])
            self.assertFalse((root / CONFIG_DIR_NAME / PRODUCT_DIR_NAME / "logs").exists())
            self.assertTrue(session.get_view_state("a").selected)

    def test_open_check_uses_stored_custom_dictionary_filename(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            custom = root / "TeamA.xlsx"
            written = write_table(custom, schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_valid_row()])
            self.assertTrue(written.ok)
            session = _session(
                root,
                config={"project_id": PROJECT_ID, "dictionary_filename": "TeamA.xlsx"},
            )
            result = open_console(session)
            self.assertTrue(result.ok, result.message)
            self.assertEqual(result.details["dictionary_filename"], "TeamA.xlsx")

    def test_open_check_missing_dictionary_warns_and_still_enters(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            session = _session(root)
            seen = []

            def _ask(default):
                seen.append(default)
                return "TeamA.xlsx"

            result = open_console(session, ask_dictionary=_ask)
            self.assertTrue(result.ok, result.message)
            self.assertEqual(result.status, "ok_with_warnings")
            self.assertTrue(any("放回" in item for item in result.warnings))
            self.assertEqual(seen, [])
            self.assertNotIn("dictionary_filename", read_project_config(root))
            self.assertIn("open_check", result.details["executable_steps"])

    def test_non_cm_warns_but_still_enters(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root, model_unit="Millimeters")
            result = open_console(session)
            self.assertTrue(result.ok)
            self.assertEqual(result.status, "ok_with_warnings")
            self.assertTrue(any("不是 cm" in item for item in result.warnings))
            self.assertEqual(result.details["steps"][0]["id"], "open_check")

    def test_unknown_schema_version_stops(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root, config={"project_id": PROJECT_ID, "schema_version": 99})
            result = open_console(session)
            self.assertFalse(result.ok)
            self.assertEqual(result.stage, "check_schema")

    def test_cancel_restores_rhino_state(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx01-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            session.set_view_state(ObjectViewState("a", False, True, True, (0, 0, 0), True))
            session.set_document_modified(True)
            # 先把狀態改回去當「檢查前」基準，再在 cancel 路徑驗證還原。
            session.set_view_state(ObjectViewState("a", True, False, False, (10, 20, 30), False))
            session.set_document_modified(False)
            result = open_console(session, cancel=True)
            self.assertEqual(result.status, "cancelled")
            self.assertTrue(session.get_view_state("a").selected)
            self.assertFalse(session.get_view_state("a").locked)
            self.assertFalse(session.document_modified())
            self.assertFalse((root / CONFIG_DIR_NAME / PROJECT_ID).exists())


class ConsoleMenuTests(unittest.TestCase):
    def test_parse_menu_choice(self):
        self.assertEqual(parse_menu_choice("5"), ("scan_apply_verify", "apply"))
        self.assertEqual(parse_menu_choice("5  寫入模型 Metadata"), ("scan_apply_verify", "apply"))
        self.assertEqual(parse_menu_choice("6"), ("scan_apply_verify", "verify"))
        self.assertEqual(parse_menu_choice("6  檢核模型 Metadata（不寫入）"), ("scan_apply_verify", "verify"))
        self.assertIsNone(parse_menu_choice("7"))
        self.assertIsNone(parse_menu_choice("8"))
        self.assertIsNone(parse_menu_choice("9"))
        self.assertEqual(parse_menu_choice("3"), ("level_boundary", "scan"))
        self.assertEqual(parse_menu_choice("3  登記高程框（封閉曲線）"), ("level_boundary", "scan"))
        self.assertEqual(parse_menu_choice("4"), ("space_boundary", "scan"))
        self.assertEqual(parse_menu_choice("2"), ("sync_type_layers", "scan"))
        self.assertEqual(parse_menu_choice("2  從字典同步 Type Layers"), ("sync_type_layers", "scan"))
        self.assertIsNone(parse_menu_choice(None))
        self.assertIsNone(parse_menu_choice("取消"))

    def test_choosing_broken_excel_keeps_settings_and_next_open_works(self):
        """fc-14：選到壞掉的 Excel 後，設定與同步前相同，下次可正常開案。"""
        with tempfile.TemporaryDirectory(prefix="loopflow-nx14-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            (root / "Broken.xlsx").write_bytes(b"this is not an excel file")
            session = _session(root)
            before_config = read_project_config(root)
            before_layers = set(session.layer_paths())
            result = open_console(
                session,
                step="sync_type_layers",
                ask_prefix=lambda _default: "新專案",
                ask_dictionary=lambda _default: "Broken.xlsx",
                show_message=lambda _msg: None,
            )
            self.assertFalse(result.ok)
            self.assertEqual(read_project_config(root), before_config)
            self.assertEqual(set(session.layer_paths()), before_layers)
            again = open_console(session)
            self.assertTrue(again.ok, again.message)

    def test_broken_remembered_dictionary_menu_can_pick_another(self):
        """已記住的字典損壞時，選單仍要能重新選檔。"""
        with tempfile.TemporaryDirectory(prefix="loopflow-nx14-") as raw:
            root = Path(raw)
            good = root / "Good.xlsx"
            self.assertTrue(write_table(good, schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_valid_row()]).ok)
            (root / "Team.xlsx").write_bytes(b"broken")
            session = _session(root, config={"project_id": PROJECT_ID, "dictionary_filename": "Team.xlsx"})
            popups = []
            asked = []
            result = run_nexus_console(
                session,
                interactive=True,
                chooser=lambda _labels: "2",
                show_message=popups.append,
                ask_prefix=lambda default: default or PROJECT_ID,
                ask_dictionary=lambda default: asked.append(default) or "Good.xlsx",
            )
            self.assertTrue(result.ok, result.message)
            self.assertEqual(asked, ["Team.xlsx"])
            self.assertEqual(read_project_config(root)["dictionary_filename"], "Good.xlsx")
            self.assertTrue(any("選單 2" in item for item in popups), popups)
            self.assertTrue(open_console(session).ok)

    def test_settings_are_saved_only_after_sync_succeeds(self):
        from unittest import mock

        from loopflow.features.dictionary import sync as sync_module

        with tempfile.TemporaryDirectory(prefix="loopflow-nx14-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            before_config = read_project_config(root)
            with mock.patch.object(sync_module, "_ensure_dna_ref", side_effect=RuntimeError("layer failure")):
                result = open_console(
                    session,
                    step="sync_type_layers",
                    ask_prefix=lambda _default: "新專案",
                    ask_dictionary=lambda _default: "LoopFlow_Dictionary.xlsx",
                    show_message=lambda _msg: None,
                )
            self.assertFalse(result.ok)
            self.assertEqual(read_project_config(root), before_config)

    def test_dictionary_duplicate_id_popup_lists_row(self):
        extra = _valid_row()
        extra[schema.MACHINE_KEYS.index("layer_path")] = "02_Wall_牆面::Timber.木紋_new"
        popups = []
        with tempfile.TemporaryDirectory(prefix="loopflow-dict-dup-") as raw:
            root = Path(raw)
            written = write_table(
                root / "LoopFlow_Dictionary.xlsx",
                schema.TITLE_ROW,
                schema.DISPLAY_COLUMNS,
                [_valid_row(), extra],
            )
            self.assertTrue(written.ok, written.message)
            session = _session(root)
            result = run_nexus_console(
                session,
                interactive=False,
                show_message=popups.append,
            )
            self.assertFalse(result.ok)
            self.assertIn("duplicate_type_id", result.blocking)
            self.assertTrue(popups)
            self.assertIn("重複", popups[0])
            self.assertIn("EX-01", popups[0])
            self.assertIn("第 4 列", popups[0])

    def test_interactive_cancel_keeps_open_check(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-menu-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            result = run_nexus_console(
                session,
                interactive=True,
                chooser=lambda _labels: None,
            )
            self.assertEqual(result.status, "cancelled")
            self.assertEqual(result.details["project_id"], PROJECT_ID)
            self.assertFalse(session.document_modified())

    def test_interactive_verify_does_not_write(self):
        popups = []
        with tempfile.TemporaryDirectory(prefix="loopflow-menu-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            result = run_nexus_console(
                session,
                interactive=True,
                chooser=lambda _labels: "6",
                show_message=popups.append,
            )
            self.assertTrue(result.ok, result.message)
            self.assertEqual(result.stage, "verify_model")
            self.assertFalse(result.details["publish_ready"])
            self.assertIsNone(session.get_object_user_text("a", "Q_01_寬度W"))
            self.assertNotIn("已 Apply", result.message)
            self.assertTrue(popups)

    def test_ext_after_summary_selects_only_checked_objects(self):
        from unittest.mock import patch
        from loopflow.features.dictionary.layer_paths import to_full_path, system_layers

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            layer = to_full_path("02_Wall_牆面::_Partition_Lightweight.輕隔間")
            session.ensure_layer(layer)
            session.set_layer_user_text(layer, "lf_type_id", "EX-01")
            session.add_object("outside", layer=layer)
            session.add_object("no_box", layer=layer)
            session.set_bbox("outside", (20, 20, 0), (21, 21, 3))
            space, level = system_layers("M3D")[:2]
            messages = []
            def run(mode, reason, cancel=False):
                messages.clear()
                def pick(items, message, **kwargs):
                    self.assertIn("EXT", messages[-1])
                    self.assertEqual(len(items), 2)
                    self.assertIn(reason, "".join(items))
                    return None if cancel else [next(label for label in items if "outside" in label)]

                with patch("loopflow.platform.rhino.prompts.ask_checklist", side_effect=pick) as picker:
                    result = open_console(session, step="scan_apply_verify", identity_action=mode,
                                          show_message=messages.append)
                    self.assertTrue(result.ok, result.message)
                    picker.assert_called_once()
                self.assertTrue(session.get_view_state("outside").selected)
                self.assertEqual(session.get_view_state("no_box").selected, cancel)

            run("verify", "找不到空間框圖層", cancel=True)
            session.ensure_layer(space)
            run("verify", "沒有已登記的空間框")
            session.ensure_layer(level)
            for oid, path in (("room", space), ("level", level)):
                session.add_object(oid, layer=path)
                session.set_curve(oid, [(0, 0), (8, 0), (8, 8), (0, 8)], closed=True)
                session.set_object_user_text(oid, LEVEL_ID_KEY, "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
            session.set_object_user_text("level", LEVEL_DATUM_KEY, "0")
            session.set_object_user_text("room", SPACE_ID_KEY, "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")
            run("apply", "未命中任何空間框")
            run("verify", "取不到物件外接框")

    def test_apply_without_boundaries_blocks(self):
        from loopflow.features.dictionary.layer_paths import to_full_path

        full = to_full_path("00_STR_結構::Beam.樑")
        with tempfile.TemporaryDirectory(prefix="loopflow-nx05-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            session.ensure_layer(full)
            session.set_layer_user_text(full, "lf_type_id", "EX-01")
            session.add_object("beam", layer=full)
            session.set_bbox("beam", (0, 0, 0), (90, 40, 210))
            applied = open_console(
                session,
                step="scan_apply_verify",
                identity_action="apply",
            )
            self.assertFalse(applied.ok)
            self.assertEqual(applied.blocking, ("missing_level_or_space_boundary",))
            self.assertIsNone(session.get_object_user_text("beam", OBJECT_ID_KEY))
            self.assertIn("高程框", applied.message)

    def test_apply_without_boundaries_popup(self):
        from loopflow.features.dictionary.layer_paths import to_full_path

        full = to_full_path("00_STR_結構::Beam.樑")
        popups = []
        with tempfile.TemporaryDirectory(prefix="loopflow-nx05-popup-") as raw:
            root = Path(raw)
            _write_dictionary(root)
            session = _session(root)
            session.ensure_layer(full)
            session.set_layer_user_text(full, "lf_type_id", "EX-01")
            session.add_object("beam", layer=full)
            session.set_bbox("beam", (0, 0, 0), (90, 40, 210))
            applied = run_nexus_console(
                session,
                interactive=True,
                chooser=lambda _labels: "5",
                show_message=popups.append,
            )
            self.assertFalse(applied.ok)
            self.assertEqual(applied.blocking, ("missing_level_or_space_boundary",))
            self.assertTrue(any("高程框" in msg for msg in popups))

    def test_apply_writes_id_space_not_dimensions(self):
        from loopflow.features.dictionary.layer_paths import to_full_path
        from loopflow.platform.excel import write_table

        full = to_full_path("02_Wall_牆面::_Partition_Lightweight.輕隔間")
        space_layer = SYSTEM_LAYERS[0]
        ffl_layer = SYSTEM_LAYERS[1]
        space_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        level_id = "11111111-1111-4111-8111-111111111111"
        wall_row = [None] * len(schema.DISPLAY_COLUMNS)
        wall_values = {
            "layer_path": "02_Wall_牆面::_Partition_Lightweight.輕隔間",
            "construction_default": "New",
            "type_id": "WL-01",
            "type_display_name": "輕隔間牆",
            "estimation_unit": "cm",
            "measurement_rule": "LEN_W",
            "elevation_basis": "BH",
            "remarks_default": "(手動輸入備註)",
        }
        for key, value in wall_values.items():
            wall_row[schema.MACHINE_KEYS.index(key)] = value
        with tempfile.TemporaryDirectory(prefix="loopflow-nx05-") as raw:
            root = Path(raw)
            written = write_table(
                root / "LoopFlow_Dictionary.xlsx",
                schema.TITLE_ROW,
                schema.DISPLAY_COLUMNS,
                [wall_row],
            )
            if not written.ok:
                raise AssertionError(written.message)
            session = _session(root)
            session.ensure_layer(full)
            session.set_layer_user_text(full, "lf_type_id", "WL-01")
            session.ensure_layer(ffl_layer)
            session.add_object("level", layer=ffl_layer)
            session.set_curve("level", [[-1, -1], [20, -1], [20, 20], [-1, 20]], closed=True)
            session.set_object_user_text("level", LEVEL_ID_KEY, level_id)
            session.set_object_user_text("level", LEVEL_DATUM_KEY, "50")
            session.ensure_layer(space_layer)
            session.add_object("space", layer=space_layer)
            session.set_curve("space", [[0, 0], [10, 0], [10, 8], [0, 8]], closed=True)
            session.set_object_user_text("space", SPACE_ID_KEY, space_id)
            session.set_object_user_text("space", "_01_空間名稱", "客廳")
            session.set_object_user_text("space", LEVEL_ID_KEY, level_id)
            session.add_object("beam", layer=full)
            session.set_bbox("beam", (2, 2, 0), (3, 3, 210))
            session.set_object_user_text("beam", "_05_寬度W", "90")
            applied = open_console(
                session,
                step="scan_apply_verify",
                identity_action="apply",
            )
            self.assertTrue(applied.ok, applied.message)
            self.assertFalse(applied.details["publish_ready"])
            self.assertIn("ID／Type", applied.message)
            self.assertIn("空間／高程", applied.message)
            self.assertNotIn("尺寸", applied.message)
            self.assertIsNotNone(session.get_object_user_text("beam", OBJECT_ID_KEY))
            self.assertEqual(session.get_object_user_text("beam", SPACE_ID_KEY), space_id)
            self.assertEqual(session.get_object_user_text("beam", "_06_高程計算"), "50")
            self.assertIsNone(session.get_object_user_text("beam", "_05_寬度W"))
            self.assertIsNone(session.get_object_user_text("beam", "Q_01_寬度W"))


            duplicate_id = session.get_object_user_text("beam", OBJECT_ID_KEY)
            session.add_object("copy", layer=full)
            session.set_bbox("copy", (2, 2, 0), (3, 3, 210))
            session.set_object_user_text("copy", OBJECT_ID_KEY, duplicate_id)
            session.add_object("other", layer=full)
            session.set_bbox("other", (2, 2, 0), (3, 3, 210))
            messages = []
            def reject(rows):
                self.assertEqual({row["rhino_id"] for row in rows}, {"beam", "copy"})
                self.assertFalse(session.get_object_user_text("other", OBJECT_ID_KEY))
                return False

            def run(mode, confirm=None):
                return open_console(session, step="scan_apply_verify", identity_action=mode,
                                    confirm_conflicts=confirm, show_message=messages.append)

            partial = run("apply", reject)
            self.assertEqual(partial.details["applied"], ("other",))
            self.assertIsNone(session.get_object_user_text("copy", SPACE_ID_KEY))
            self.assertEqual(session.get_object_user_text("other", SPACE_ID_KEY), space_id)
            self.assertIn("Tag", messages[-1])
            self.assertTrue(session.get_view_state("copy").selected)
            checked = run("verify")
            self.assertEqual(set(checked.details["conflict_ids"]), {"beam", "copy"})
            self.assertTrue(session.get_view_state("beam").selected)
            self.assertIn(duplicate_id, messages[-1])
            self.assertIn("Tag", messages[-1])
            self.assertEqual(session.get_object_user_text("copy", OBJECT_ID_KEY), duplicate_id)
            resolved = run("apply", lambda rows: True)
            self.assertFalse(resolved.details["conflict_ids"])
            ids = {session.get_object_user_text(oid, OBJECT_ID_KEY) for oid in ("beam", "copy")}
            self.assertEqual(len(ids), 2)
            self.assertNotIn(duplicate_id, ids)
            self.assertEqual(run("verify").details["mismatch_count"], 0)


if __name__ == "__main__":
    unittest.main()
