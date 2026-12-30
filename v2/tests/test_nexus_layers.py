# -*- coding: utf-8 -*-
"""NX-02 Type layer 同步：新建、保留、DNA_REF 取代、20_DW 排除、反向匯出。"""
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
from loopflow.features.dictionary.layer_paths import (
    DW_PLAN_LAYER,
    LAYER_CONSTRUCTION_KEY,
    LAYER_TYPE_ID_KEY,
    SYSTEM_LAYERS,
    color_for_layer_path,
    dna_ref_name,
    material_name_for_layer,
    to_full_path,
)
from loopflow.features.dictionary.loader import load_from_table
from loopflow.features.dictionary.sync import (
    EXPORT_FILENAME,
    EXPORT_HINT,
    export_dictionary,
    export_hint,
    export_layer_diff,
    sync_type_layers,
)
from loopflow.foundation.i18n import t
from loopflow.platform.excel import (
    DICTIONARY_FONT_NAME,
    DICTIONARY_FONT_NAME_EN,
    DICTIONARY_FONT_SIZE,
    DICTIONARY_HINT_FONT_SIZE,
    STATUS_FONT_COLORS,
    read_font_table,
    read_status_cell_colors,
    read_table,
    write_table,
)
from loopflow.platform.rhino.memory import MemorySession
from loopflow.platform.rhino.state import ObjectViewState

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_fixture import read_project_config, write_project_config  # noqa: E402


def _row(**overrides):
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
    values.update(overrides)
    for key, value in values.items():
        row[schema.MACHINE_KEYS.index(key)] = value
    return row


def _catalog(*rows):
    result = load_from_table(title=schema.TITLE_ROW, headers=list(schema.DISPLAY_COLUMNS), rows=list(rows))
    if not result.ok:
        raise AssertionError(result.message)
    return result.details["catalog"]


def _session() -> MemorySession:
    session = MemorySession()
    session.add_object("model-a", selected=True, name="Wall", layer="Default")
    session.set_object_user_text("model-a", "lf_remarks", "人工備註")
    session.set_document_modified(False)
    return session


def _bind(session: MemorySession, raw) -> Path:
    """3dm 存進工作資料夾，專案設定放同層的 _LoopFlow_Config。"""
    root = Path(raw)
    session.set_document_path(root / "a.3dm")
    write_project_config(root)
    return root


class LayerSyncTests(unittest.TestCase):
    def test_creates_new_layer_with_defaults_and_dna_ref(self):
        session = _session()
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            result = sync_type_layers(session, catalog=catalog)
            stored = read_project_config(root)
        self.assertTrue(result.ok, result.message)
        full = to_full_path("00_STR_結構::Beam.樑")
        self.assertTrue(session.has_layer(full))
        self.assertEqual(session.get_layer_user_text(full, LAYER_TYPE_ID_KEY), "EX-01")
        self.assertEqual(session.get_layer_user_text(full, LAYER_CONSTRUCTION_KEY), "Existing")
        names = [session.object_name(oid) for oid in session.objects_on_layer(full)]
        self.assertEqual(names, [dna_ref_name("EX-01")])
        self.assertEqual(session.get_object_user_text("model-a", "lf_remarks"), "人工備註")
        self.assertIsNone(session.get_object_user_text("model-a", "lf_construction_status"))
        self.assertTrue(session.get_view_state("model-a").selected)
        self.assertEqual(stored["layer_prefix"], "M3D")
        self.assertEqual(stored["project_id"], "M3D")

    def test_layer_color_follows_prefix_map(self):
        self.assertEqual(color_for_layer_path("M3D::00_STR_結構::Beam.樑"), (202, 16, 16))
        self.assertEqual(color_for_layer_path("M3D::20_DW"), (206, 255, 0))
        self.assertEqual(color_for_layer_path(SYSTEM_LAYERS[0]), (0, 0, 0))
        self.assertEqual(
            material_name_for_layer("M3D::01_Ceiling_天花::Lighting_Box.燈盒"),
            "01_Ceiling_天花::Lighting_Box.燈盒",
        )

    def test_sync_applies_color_and_material_name(self):
        session = _session()
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            _bind(session, raw)
            result = sync_type_layers(session, catalog=catalog)
        self.assertTrue(result.ok, result.message)
        full = to_full_path("00_STR_結構::Beam.樑")
        self.assertEqual(session.layer_color(full), (202, 16, 16))
        self.assertEqual(session.layer_material_name(full), "00_STR_結構::Beam.樑")
        self.assertEqual(session.layer_material_name(full), material_name_for_layer(full))
        self.assertEqual(session.layer_color(SYSTEM_LAYERS[0]), (0, 0, 0))
        self.assertIsNone(session.layer_material_name(SYSTEM_LAYERS[0]))
        refs = session.objects_on_layer(full)
        self.assertEqual(len(refs), 1)
        self.assertEqual(session.placeholder_point(refs[0]), (0.0, 0.0, 0.0))

    def test_existing_layer_keeps_data(self):
        session = _session()
        full = to_full_path("00_STR_結構::Beam.樑")
        session.ensure_layer(full)
        session.set_layer_user_text(full, LAYER_CONSTRUCTION_KEY, "Demolished")
        session.set_layer_user_text(full, LAYER_TYPE_ID_KEY, "OLD")
        catalog = _catalog(_row(construction_default="Existing"))
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            _bind(session, raw)
            result = sync_type_layers(session, catalog=catalog)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(result.details["kept_type_ids"], ("EX-01",))
        self.assertEqual(session.get_layer_user_text(full, LAYER_CONSTRUCTION_KEY), "Demolished")
        self.assertEqual(session.get_layer_user_text(full, LAYER_TYPE_ID_KEY), "OLD")
        self.assertEqual(session.layer_color(full), (202, 16, 16))
        self.assertEqual(session.layer_material_name(full), "00_STR_結構::Beam.樑")

    def test_existing_layer_without_type_id_is_filled(self):
        """只補空的 Type ID；已有的值與建構狀態都不動。"""
        session = _session()
        beam = to_full_path("00_STR_結構::Beam.樑")
        column = to_full_path("00_STR_結構::Column.柱")
        session.ensure_layer(beam)
        session.set_layer_user_text(beam, LAYER_CONSTRUCTION_KEY, "Demolished")
        session.ensure_layer(column)
        session.set_layer_user_text(column, LAYER_TYPE_ID_KEY, "OLD")
        catalog = _catalog(_row(), _row(layer_path="00_STR_結構::Column.柱", type_id="EX-02"))
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            export_dictionary(session, catalog=catalog, show_message=lambda _m: None)
            before = [row[-1] for row in read_table(root / EXPORT_FILENAME).details["rows"]]
            result = sync_type_layers(session, catalog=catalog)
            again = sync_type_layers(session, catalog=catalog)
        self.assertEqual(before, ["modified", "modified"])
        self.assertTrue(result.ok, result.message)
        self.assertEqual(result.details["filled_type_ids"], ("EX-01",))
        self.assertIn(t("dictionary.049") % 1, result.message)
        self.assertEqual(session.get_layer_user_text(beam, LAYER_TYPE_ID_KEY), "EX-01")
        self.assertEqual(session.get_layer_user_text(beam, LAYER_CONSTRUCTION_KEY), "Demolished")
        self.assertEqual(session.get_layer_user_text(column, LAYER_TYPE_ID_KEY), "OLD")
        self.assertEqual(again.details["filled_type_ids"], ())

    def test_failed_sync_removes_filled_type_id(self):
        session = _session()
        full = to_full_path("00_STR_結構::Beam.樑")
        session.ensure_layer(full)
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            result = sync_type_layers(
                session, catalog=_catalog(_row()), export_path=root / "missing" / "diff.xlsx"
            )
        self.assertFalse(result.ok)
        self.assertFalse(session.get_layer_user_text(full, LAYER_TYPE_ID_KEY))

    def test_dna_ref_replaces_and_does_not_accumulate(self):
        session = _session()
        full = to_full_path("00_STR_結構::Beam.樑")
        session.ensure_layer(full)
        session.add_placeholder(layer=full, name="DNA_REF_舊名")
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            _bind(session, raw)
            first = sync_type_layers(session, catalog=catalog)
            second = sync_type_layers(session, catalog=catalog)
        self.assertTrue(first.ok and second.ok)
        names = [session.object_name(oid) for oid in session.objects_on_layer(full)]
        self.assertEqual(names, [dna_ref_name("EX-01")])

    def test_dw_child_layers_are_excluded(self):
        session = _session()
        session.ensure_layer(DW_PLAN_LAYER + "::Frame")
        catalog = _catalog(
            _row(layer_path="20_DW", type_id="DW-01", construction_default="New"),
            _row(layer_path="20_DW::Frame", type_id="DW-02", construction_default="New"),
        )
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            _bind(session, raw)
            result = sync_type_layers(session, catalog=catalog)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(result.details["skipped_dw_children"], ("20_DW::Frame",))
        self.assertTrue(session.has_layer(DW_PLAN_LAYER))
        self.assertIsNone(session.get_layer_user_text(DW_PLAN_LAYER + "::Frame", LAYER_TYPE_ID_KEY))

    def test_reverse_export_skips_object_usertext_and_official_dictionary(self):
        session = _session()
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            official = root / "LoopFlow_Dictionary.xlsx"
            write_table(official, schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_row()])
            before = official.read_bytes()
            diff = root / "layer_diff.xlsx"
            result = sync_type_layers(session, catalog=catalog, export_path=diff)
            blocked = export_layer_diff(session, catalog, official, dictionary_path=official)
            self.assertTrue(result.ok, result.message)
            self.assertTrue(diff.exists())
            self.assertEqual(official.read_bytes(), before)
            self.assertEqual(blocked.blocking, ("overwrite_dictionary_forbidden",))
            self.assertEqual(session.get_object_user_text("model-a", "lf_remarks"), "人工備註")

    def test_export_dictionary_writes_sidecar_not_official(self):
        session = _session()
        beam = to_full_path("00_STR_結構::Beam.樑")
        extra = to_full_path("99_EXTRA::Thing")
        session.ensure_layer(beam)
        session.set_layer_user_text(beam, LAYER_TYPE_ID_KEY, "OLD")
        session.set_layer_user_text(beam, LAYER_CONSTRUCTION_KEY, "Existing")
        session.ensure_layer(extra)
        catalog = _catalog(
            _row(),
            _row(layer_path="00_STR_結構::Column.柱", type_id="EX-02"),
        )
        popups = []
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            official = root / "LoopFlow_Dictionary.xlsx"
            write_table(official, schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_row()])
            before = official.read_bytes()
            result = export_dictionary(
                session,
                catalog=catalog,
                show_message=popups.append,
            )
            exported = root / EXPORT_FILENAME
            self.assertTrue(result.ok, result.message)
            self.assertTrue(exported.exists())
            self.assertEqual(official.read_bytes(), before)
            self.assertNotEqual(exported.resolve(), official.resolve())
            self.assertTrue(popups)
            table = read_table(exported)
            self.assertTrue(table.ok, table.message)
            self.assertEqual(table.details["title"], schema.TITLE_ROW)
            self.assertEqual(table.details["header_row"], 3)
            self.assertIn("diff_status", table.details["headers"])
            statuses = [row[-1] for row in table.details["rows"]]
            self.assertEqual(set(statuses), {"modified", "missing_in_rhino", "added_in_rhino"})
            fonts = read_font_table(exported)
            self.assertTrue(fonts)
            self.assertTrue(all(item["name"] == DICTIONARY_FONT_NAME for item in fonts))
            sizes = {item["size"] for item in fonts}
            self.assertIn(DICTIONARY_FONT_SIZE, sizes)
            self.assertIn(DICTIONARY_HINT_FONT_SIZE, sizes)
            self.assertTrue(any(item["color_rgb"] == "FFFF0000" for item in fonts))
            from zipfile import ZipFile

            with ZipFile(exported) as zf:
                shared = zf.read("xl/sharedStrings.xml").decode("utf-8")
            self.assertIn(EXPORT_HINT, shared)
            colors = read_status_cell_colors(exported)
            self.assertEqual(colors["missing_in_rhino"], STATUS_FONT_COLORS["missing_in_rhino"])
            self.assertEqual(colors["added_in_rhino"], STATUS_FONT_COLORS["added_in_rhino"])
            self.assertEqual(colors["modified"], STATUS_FONT_COLORS["modified"])

    def test_export_dictionary_keeps_english_headers(self):
        session = _session()
        beam = to_full_path("00_STR_結構::Beam.樑")
        session.ensure_layer(beam)
        session.set_layer_user_text(beam, LAYER_TYPE_ID_KEY, "EX-01")
        session.set_layer_user_text(beam, LAYER_CONSTRUCTION_KEY, "Existing")
        loaded = load_from_table(
            title=schema.TITLE_ROW,
            headers=list(schema.DISPLAY_COLUMNS_EN),
            rows=[_row(estimation_unit="ea")],
        )
        self.assertTrue(loaded.ok, loaded.message)
        catalog = loaded.details["catalog"]
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-en-") as raw:
            root = _bind(session, raw)
            official = root / "LoopFlow_Dictionary.xlsx"
            write_table(
                official,
                schema.TITLE_ROW,
                schema.DISPLAY_COLUMNS_EN,
                [_row(estimation_unit="ea")],
            )
            result = export_dictionary(session, catalog=catalog, show_message=lambda _m: None)
            exported = root / EXPORT_FILENAME
            self.assertTrue(result.ok, result.message)
            table = read_table(exported)
            self.assertTrue(table.ok, table.message)
            self.assertEqual(table.details["headers"][:15], list(schema.DISPLAY_COLUMNS_EN))
            fonts = read_font_table(exported)
            self.assertTrue(fonts)
            self.assertTrue(all(item["name"] == DICTIONARY_FONT_NAME_EN for item in fonts))
            from zipfile import ZipFile

            with ZipFile(exported) as zf:
                shared = zf.read("xl/sharedStrings.xml").decode("utf-8")
            expected = export_hint(official.name, schema.HEADER_DIALECT_EN)
            self.assertIn(expected, shared)
            self.assertIn("_03_Type ID", shared)
            self.assertNotIn("_03_ID編號", shared)
            self.assertNotIn("此檔只供核對", shared)

    def test_cancel_does_not_create_layers(self):
        session = _session()
        catalog = _catalog(_row())
        session.set_view_state(ObjectViewState("model-a", True, False, False, (0, 0, 0), True))
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            _bind(session, raw)
            result = sync_type_layers(session, catalog=catalog, cancel=True)
        self.assertEqual(result.status, "cancelled")
        self.assertFalse(session.has_layer(to_full_path("00_STR_結構::Beam.樑")))
        self.assertTrue(session.get_view_state("model-a").selected)

    def test_first_prefix_prompt_has_no_default(self):
        session = _session()
        catalog = _catalog(_row())
        seen = []

        def _ask(default):
            seen.append(default)
            return "大安邸"

        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            result = sync_type_layers(session, catalog=catalog, ask_prefix=_ask)
            stored = read_project_config(root)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(seen, [""])
        self.assertEqual(stored["layer_prefix"], "大安邸")

    def test_custom_prefix_is_stored_and_reused_as_default(self):
        session = _session()
        catalog = _catalog(_row())
        seen = []
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            first = sync_type_layers(session, catalog=catalog, layer_prefix="大安邸")
            self.assertTrue(first.ok, first.message)
            self.assertEqual(read_project_config(root)["layer_prefix"], "大安邸")
            self.assertTrue(session.has_layer("大安邸::00_STR_結構::Beam.樑"))
            self.assertTrue(session.has_layer("大安邸::_Data::Space_Boundaries"))
            self.assertFalse(session.has_layer(to_full_path("00_STR_結構::Beam.樑")))

            def _ask(default):
                seen.append(default)
                return default

            second = sync_type_layers(session, catalog=catalog, ask_prefix=_ask)
            stored = read_project_config(root)
        self.assertTrue(second.ok, second.message)
        self.assertEqual(seen, ["大安邸"])
        self.assertEqual(stored["layer_prefix"], "大安邸")

    def test_custom_dictionary_filename_is_stored_and_exported_beside(self):
        session = _session()
        catalog = _catalog(_row())
        seen = []

        def _ask(default):
            seen.append(default)
            return "TeamA.xlsx"

        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            custom = root / "TeamA.xlsx"
            write_table(custom, schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_row()])
            result = sync_type_layers(session, catalog=catalog, ask_dictionary=_ask)
            exported = export_dictionary(
                session,
                catalog=catalog,
                show_message=lambda _msg: None,
            )
            self.assertTrue(result.ok, result.message)
            self.assertEqual(seen, ["LoopFlow_Dictionary.xlsx"])
            self.assertEqual(read_project_config(root)["dictionary_filename"], "TeamA.xlsx")
            self.assertTrue(exported.ok, exported.message)
            self.assertTrue((root / "TeamA_Export.xlsx").exists())
            self.assertFalse((root / EXPORT_FILENAME).exists())
            self.assertTrue(custom.exists())

    def test_remembered_dictionary_skips_picker_until_file_missing(self):
        session = _session()
        catalog = _catalog(_row())
        seen = []

        def _ask(default):
            seen.append(default)
            return "TeamB.xlsx"

        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            write_project_config(root, dictionary_filename="TeamA.xlsx")
            write_table(root / "TeamA.xlsx", schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_row()])
            first = sync_type_layers(session, catalog=catalog, ask_dictionary=_ask)
            self.assertTrue(first.ok, first.message)
            self.assertEqual(seen, [])
            self.assertEqual(read_project_config(root)["dictionary_filename"], "TeamA.xlsx")

            # 字典改名（等同搬走）：再跑就要問，並記住新選的檔名。
            (root / "TeamA.xlsx").rename(root / "TeamB.xlsx")
            second = sync_type_layers(session, catalog=catalog, ask_dictionary=_ask)
            self.assertTrue(second.ok, second.message)
            self.assertEqual(seen, ["TeamA.xlsx"])
            self.assertEqual(read_project_config(root)["dictionary_filename"], "TeamB.xlsx")

    def test_invalid_prefix_blocks(self):
        session = _session()
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            root = _bind(session, raw)
            result = sync_type_layers(session, catalog=catalog, layer_prefix="A::B")
            stored = read_project_config(root)
        self.assertEqual(result.blocking, ("invalid_layer_prefix",))
        self.assertNotIn("layer_prefix", stored)


if __name__ == "__main__":
    unittest.main()
