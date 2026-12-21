# -*- coding: utf-8 -*-
"""D06 Infuser Part：當頁注入顯示欄；鎖定／門窗／人工欄零覆寫。"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.command_catalog import get_command
from loopflow.features.infuser.keys import (
    BROKEN_DISPLAY,
    DETAIL_NO_KEY,
    DW_ID_KEY,
    ELEVATION_BASIS_KEY,
    ELEVATION_DISPLAY_KEY,
    ITEM_CATEGORY_KEY,
    ITEM_CODE_KEY,
    ITEM_NAME_KEY,
    LEGACY_DISPLAY_KEYS,
    MISSING_DISPLAY,
    REMARKS_MANUAL_KEY,
    SHEET_CODE_KEY,
    SHEET_REF_KEY,
    TYPE_CATEGORY_KEY,
    TYPE_DISPLAY_NAME_KEY,
    TYPE_SEQUENCE_KEY,
)
from loopflow.features.health.appearance import COLOR_BROKEN_RGB
from loopflow.features.infuser.part import run_infuser_part
from loopflow.features.infuser.reader import load_published_registry
from loopflow.features.sheet.keys import DRAWING_NAME_KEY, DRAWING_NO_KEY, SCALE_KEY, SHEET_ID_KEY
from loopflow.features.sheet.metadata import write_sheet_metadata
from loopflow.features.tagger.keys import (
    HEALTH_STATE_KEY,
    HOST_SHEET_ID_KEY,
    LAST_SYNCED_REVISION_KEY,
    LOCK_STATE_KEY,
    SOURCE_BLOCK_NAME_KEY,
    SOURCE_OBJECT_ID_KEY,
    TARGET_LAYOUT_KEY,
    TARGET_SHEET_ID_KEY,
    TARGET_VIEW_ID_KEY,
)
from loopflow.features.tagger.templates import load_tag_templates
from loopflow.features.view.keys import SCHEMA_ID_KEY, VIEW_ID_KEY, VIEW_SCHEMA_ID
from loopflow.foundation.usertext import (
    ELEVATION_BASIS_KEY as MODEL_ELEVATION_BASIS_KEY,
    ELEVATION_DISPLAY_KEY as MODEL_ELEVATION_DISPLAY_KEY,
    OBJECT_ID_KEY,
    TYPE_CATEGORY_KEY as MODEL_TYPE_CATEGORY_KEY,
    TYPE_ID_KEY,
    TYPE_SEQUENCE_KEY as MODEL_TYPE_SEQUENCE_KEY,
)
from loopflow.foundation.paths import CONFIG_DIR_NAME
from loopflow.platform.rhino.memory import MemorySession

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_fixture import bind_project, read_project_config, registry_dir  # noqa: E402

PROJECT_ID = "大安邸"
OBJECT_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
SHEET_ID = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
TARGET_SHEET_ID = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"
VIEW_ID = "eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"
PAGE = "IN__201__立面"
OTHER = "IN__202__平面"


def _catalog():
    loaded = load_tag_templates()
    if not loaded.ok:
        raise AssertionError(loaded.message)
    return loaded.details["catalog"]


def _type_row():
    return {
        "type_id": "PT-01",
        "type_category": "PT",
        "type_sequence": "01",
        "type_display_name": "Paint",
        "layer_path": "M3D::01_FIN_裝修::PT.油漆",
        "estimation_unit": "m2",
        "measurement_rule": "AREA_WD",
        "elevation_basis": "CH",
        "construction_default": "new",
        "remarks_default": None,
    }


def _payload(objects=None, revision=2):
    return {
        "schema_id": "loopflow.registry",
        "schema_version": 1,
        "project_id": PROJECT_ID,
        "registry_revision": revision,
        "published_at": "2026-08-19T00:00:00Z",
        "model_unit": "Centimeters",
        "types": [_type_row()],
        "spaces": [{"space_id": "EXT", "level_id": None, "space_display": "EXT"}],
        "objects": objects if objects is not None else [_object_row()],
        "extension": {},
    }


def _object_row(**overrides):
    row = {
        "object_id": OBJECT_ID,
        "type_id": "PT-01",
        "type_category": "PT",
        "type_sequence": "01",
        "type_display_name": "Paint",
        "construction_status": "new",
        "space_id": "EXT",
        "space_display": "EXT",
        "elevation_basis": "CH",
        "elevation_value": 0,
        "elevation_display": "000",
        "remarks": None,
        "data_revision": 1,
    }
    row.update(overrides)
    return row


def _session(root=None, *, write_config: bool = True) -> MemorySession:
    session = MemorySession()
    bind_project(session, root, write_config=write_config, project_id=PROJECT_ID)
    session.set_layout_pages([PAGE, OTHER])
    session.set_current_layout_page(PAGE)
    session.add_object("frame", name="Frame", layer="M2D")
    session.set_block("frame", (0, 0, 0), name="Sample_Frame")
    session.set_object_user_text("frame", SHEET_ID_KEY, SHEET_ID)
    session.set_object_user_text("frame", DRAWING_NO_KEY, "IN 201")
    session.set_object_user_text("frame", DRAWING_NAME_KEY, "立面")
    session.set_object_user_text("frame", SCALE_KEY, "1:50")
    session.add_object_to_layout_page(PAGE, "frame")
    write_sheet_metadata(
        session,
        SHEET_ID,
        {
            "drawing_no": "IN 201",
            "drawing_name": "立面",
            "series": "IN",
            "sequence": "201",
            "page_position": 1,
        },
    )
    write_sheet_metadata(
        session,
        TARGET_SHEET_ID,
        {
            "drawing_no": "IN 101.01",
            "drawing_name": "平面",
            "series": "IN",
            "sequence": "101.01",
            "page_position": 2,
        },
    )
    session.set_document_modified(False)
    return session


def _add_live_source(session, object_id=OBJECT_ID, **user_text):
    rhino_id = "src-" + object_id[:8]
    session.add_object(rhino_id, name="wall", layer="M3D::01_FIN")
    defaults = {
        OBJECT_ID_KEY: object_id,
        TYPE_ID_KEY: "PT-01",
        MODEL_TYPE_CATEGORY_KEY: "PT",
        MODEL_TYPE_SEQUENCE_KEY: "01",
        MODEL_ELEVATION_BASIS_KEY: "CH",
        MODEL_ELEVATION_DISPLAY_KEY: "320",
    }
    defaults.update(user_text)
    for key, value in defaults.items():
        session.set_object_user_text(rhino_id, key, value)
    return rhino_id


def _add_block(session, object_id, block_name, page=PAGE, user_text=None):
    session.add_object(object_id, name=block_name, layer="M2D::Tags")
    session.set_block(object_id, (0, 0, 0), name=block_name)
    for key, value in dict(user_text or {}).items():
        session.set_object_user_text(object_id, key, value)
    session.add_object_to_layout_page(page, object_id)


def _add_target_frame(session, page=OTHER, frame="other_frame", sheet_id=TARGET_SHEET_ID):
    """目標頁上放一個帶 sheet_id 的圖框。"""
    session.add_object(frame, name="TargetFrame", layer="M2D")
    session.set_block(frame, (0, 0, 0), name="Sample_Frame")
    session.set_object_user_text(frame, SHEET_ID_KEY, sheet_id)
    session.add_object_to_layout_page(page, frame)


def _snapshot(session: MemorySession) -> dict:
    return {
        "document": dict(session._document_text),
        "modified": session.document_modified(),
        "objects": copy.deepcopy(session._object_meta),
    }


def _run(session, **kwargs):
    kwargs.setdefault("catalog", _catalog())
    kwargs.setdefault("registry", _payload())
    return run_infuser_part(session, **kwargs)


class CatalogTests(unittest.TestCase):
    def test_part_is_ready(self):
        part = get_command("LF_Infuser_Part")
        self.assertEqual(part["status"], "ready")
        self.assertEqual(part["task"], "D06")


class GuardTests(unittest.TestCase):
    def test_model_space_zero_write(self):
        session = _session()
        _add_block(session, "tag", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        session.set_layout_active(False)
        before = _snapshot(session)
        result = _run(session)
        self.assertFalse(result.ok)
        self.assertEqual(result.blocking, ("not_on_layout",))
        self.assertEqual(session._object_meta, before["objects"])

    def test_missing_schema_is_filled_and_continues(self):
        session = _session(write_config=False)
        root = Path(session.document_path()).parent
        _add_block(session, "tag", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        stored = read_project_config(root)
        self.assertEqual(stored["schema_id"], "loopflow.project")
        self.assertEqual(stored["schema_version"], 1)
        self.assertEqual(session.get_object_user_text("tag", TYPE_CATEGORY_KEY), "PT")


class InjectTests(unittest.TestCase):
    def test_height_writes_registry_fields_and_stamp(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_HEIGHT_GRAB",
            user_text={
                SOURCE_OBJECT_ID_KEY: OBJECT_ID,
                REMARKS_MANUAL_KEY: "手寫備註",
            },
        )
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", ELEVATION_BASIS_KEY), "CH")
        self.assertEqual(session.get_object_user_text("tag", ELEVATION_DISPLAY_KEY), "000")
        self.assertEqual(session.get_object_user_text("tag", TYPE_CATEGORY_KEY), "PT")
        self.assertEqual(session.get_object_user_text("tag", TYPE_SEQUENCE_KEY), "01")
        self.assertEqual(session.get_object_user_text("tag", TYPE_DISPLAY_NAME_KEY), "Paint")
        self.assertEqual(session.get_object_user_text("tag", REMARKS_MANUAL_KEY), "手寫備註")
        self.assertEqual(session.get_object_user_text("tag", HOST_SHEET_ID_KEY), SHEET_ID)
        self.assertEqual(session.get_object_user_text("tag", LAST_SYNCED_REVISION_KEY), "2")
        for key in LEGACY_DISPLAY_KEYS:
            self.assertIsNone(session.get_object_user_text("tag", key))

    def test_finish_does_not_write_elevation(self):
        session = _session()
        _add_block(session, "tag", "TAG_FINISH_LASER", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", TYPE_DISPLAY_NAME_KEY), "Paint")
        self.assertIsNone(session.get_object_user_text("tag", ELEVATION_BASIS_KEY))
        self.assertIsNone(session.get_object_user_text("tag", ELEVATION_DISPLAY_KEY))

    def test_item_parses_block_name(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_ITEM",
            user_text={SOURCE_BLOCK_NAME_KEY: "FF-01__Chair-1"},
        )
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", ITEM_CATEGORY_KEY), "FF")
        self.assertEqual(session.get_object_user_text("tag", ITEM_CODE_KEY), "01")
        self.assertEqual(session.get_object_user_text("tag", ITEM_NAME_KEY), "Chair-1")

    def test_item_reads_live_block_name_after_rename(self):
        session = _session()
        session.add_object("chair", name="Chair", layer="M3D::FF")
        session.set_block("chair", (1, 0, 0), name="FF-01__Chair-1")
        _add_block(
            session,
            "tag",
            "TAG_ITEM",
            user_text={
                SOURCE_BLOCK_NAME_KEY: "FF-01__Chair-1",
                SOURCE_OBJECT_ID_KEY: "chair",
            },
        )
        first = _run(session)
        self.assertTrue(first.ok, first.message)
        self.assertEqual(session.get_object_user_text("tag", ITEM_NAME_KEY), "Chair-1")
        session.set_block("chair", (1, 0, 0), name="FF-01__Chair-2")
        second = _run(session)
        self.assertTrue(second.ok, second.message)
        self.assertEqual(session.get_object_user_text("tag", ITEM_NAME_KEY), "Chair-2")
        self.assertEqual(
            session.get_object_user_text("tag", SOURCE_BLOCK_NAME_KEY),
            "FF-01__Chair-2",
        )

    def test_item_deleted_instance_writes_dash(self):
        session = _session()
        session.add_object("chair", name="Chair", layer="M3D::FF")
        session.set_block("chair", (1, 0, 0), name="FF-01__Chair-1")
        _add_block(
            session,
            "tag",
            "TAG_ITEM",
            user_text={
                SOURCE_BLOCK_NAME_KEY: "FF-01__Chair-1",
                SOURCE_OBJECT_ID_KEY: "chair",
            },
        )
        session.delete_object("chair")
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertIn("orphaned", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", ITEM_NAME_KEY), BROKEN_DISPLAY)
        state = session.get_view_state("tag")
        self.assertEqual(state.color, COLOR_BROKEN_RGB)
        self.assertFalse(state.color_by_layer)

    def test_item_bad_name_writes_dash(self):
        session = _session()
        _add_block(session, "tag", "TAG_ITEM", user_text={SOURCE_BLOCK_NAME_KEY: "Chair"})
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertIn("invalid_block_name", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", ITEM_CATEGORY_KEY), MISSING_DISPLAY)

    def test_index_from_target_sheet_id(self):
        session = _session()
        _add_target_frame(session)
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            user_text={
                TARGET_SHEET_ID_KEY: TARGET_SHEET_ID,
                DETAIL_NO_KEY: "A",
            },
        )
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "IN")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")
        self.assertEqual(session.get_object_user_text("tag", DETAIL_NO_KEY), "A")

    def test_index_sheet_id_target_deleted_does_not_fill_old_number(self):
        """fc-33：目標頁刪除後不會填入舊圖號，也不會改指同名的其他頁。"""
        session = _session()
        _add_target_frame(session, sheet_id="ffffffff-ffff-4fff-8fff-ffffffffffff")
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            user_text={TARGET_SHEET_ID_KEY: TARGET_SHEET_ID, TARGET_LAYOUT_KEY: OTHER},
        )
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertIn("missing_target", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), BROKEN_DISPLAY)

    def test_old_index_tag_backfills_sheet_id_when_page_name_is_unique(self):
        session = _session()
        _add_target_frame(session)
        _add_block(session, "tag", "TAG_SECTION_DETAIL", user_text={TARGET_LAYOUT_KEY: OTHER})
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")
        self.assertEqual(session.get_object_user_text("tag", TARGET_SHEET_ID_KEY), TARGET_SHEET_ID)

    def test_duplicate_sheet_id_pages_stop_and_ask_for_layout_id(self):
        session = _session()
        third = "IN__203__複本"
        session.set_layout_pages([PAGE, OTHER, third])
        _add_target_frame(session)
        _add_target_frame(session, page=third, frame="copied_frame")
        _add_block(session, "tag", "TAG_SECTION_DETAIL", user_text={TARGET_SHEET_ID_KEY: TARGET_SHEET_ID})
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertIn("ambiguous", result.warnings)
        self.assertIn("Layout ID", result.message)
        self.assertNotEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")

    def test_inserted_page_makes_index_stale_but_height_still_updates(self):
        """fc-18：插頁後直接跑 Infuser，Index 圖號不更新、標過期並提示 Layout ID；高程照常更新。"""
        session = _session()
        session.set_layout_pages([PAGE, "新插頁", OTHER])
        _add_target_frame(session)
        _add_block(
            session,
            "index",
            "TAG_SECTION_DETAIL",
            user_text={TARGET_SHEET_ID_KEY: TARGET_SHEET_ID, SHEET_REF_KEY: "舊值"},
        )
        _add_block(session, "height", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertIn("stale_sheet", result.warnings)
        self.assertIn("Layout ID", result.message)
        self.assertNotEqual(session.get_object_user_text("index", SHEET_REF_KEY), "101.01")
        self.assertEqual(session.get_object_user_text("index", TARGET_SHEET_ID_KEY), TARGET_SHEET_ID)
        self.assertEqual(session.get_object_user_text("height", TYPE_DISPLAY_NAME_KEY), "Paint")

    def test_index_binding_writes_target_sheet_id(self):
        from loopflow.features.tagger.index import bind_index_view

        session = _session()
        _add_target_frame(session)
        _add_block(session, "tag", "TAG_SECTION_DETAIL")
        bound = bind_index_view(session, "tag", VIEW_ID, _catalog(), layout=OTHER)
        self.assertTrue(bound.ok, bound.message)
        self.assertEqual(session.get_object_user_text("tag", TARGET_SHEET_ID_KEY), TARGET_SHEET_ID)

    def test_index_from_target_view(self):
        session = _session()
        _add_block(session, "tag", "TAG_ELEV_1", user_text={TARGET_VIEW_ID_KEY: VIEW_ID})
        session.add_object("other_frame", name="TargetFrame", layer="M2D")
        session.set_block("other_frame", (0, 0, 0), name="Sample_Frame")
        session.set_object_user_text("other_frame", SHEET_ID_KEY, TARGET_SHEET_ID)
        session.add_object_to_layout_page(OTHER, "other_frame")
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": OTHER,
                    "page_number": 2,
                    "detail_id": "dv-1",
                    "dv_name": "A-A",
                },
            )
        )
        session.set_detail_model_point("dv-1", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "IN")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")

    def test_height_matches_uppercase_and_braced_uuid(self):
        session = _session()
        _add_block(
            session,
            "upper",
            "TAG_HEIGHT_GRAB",
            user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID.upper()},
        )
        _add_block(
            session,
            "braced",
            "TAG_FINISH_LASER",
            user_text={SOURCE_OBJECT_ID_KEY: "{%s}" % OBJECT_ID},
        )
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("upper", TYPE_DISPLAY_NAME_KEY), "Paint")
        self.assertEqual(session.get_object_user_text("braced", TYPE_DISPLAY_NAME_KEY), "Paint")

    def test_height_reads_live_object_when_not_in_registry(self):
        session = _session()
        _add_live_source(session)
        _add_block(
            session,
            "tag",
            "TAG_HEIGHT_GRAB",
            user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID},
        )
        result = _run(session, registry=_payload(objects=[]))
        self.assertTrue(result.ok, result.message)
        self.assertIn("used_live_object", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", ELEVATION_BASIS_KEY), "CH")
        self.assertEqual(session.get_object_user_text("tag", ELEVATION_DISPLAY_KEY), "320")
        self.assertEqual(session.get_object_user_text("tag", TYPE_CATEGORY_KEY), "PT")
        self.assertEqual(session.get_object_user_text("tag", TYPE_SEQUENCE_KEY), "01")
        self.assertEqual(session.get_object_user_text("tag", TYPE_DISPLAY_NAME_KEY), "Paint")

    def test_index_from_uppercase_target_view(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_ELEV_1",
            user_text={TARGET_VIEW_ID_KEY: VIEW_ID.upper()},
        )
        session.add_object("other_frame", name="TargetFrame", layer="M2D")
        session.set_block("other_frame", (0, 0, 0), name="Sample_Frame")
        session.set_object_user_text("other_frame", SHEET_ID_KEY, TARGET_SHEET_ID)
        session.add_object_to_layout_page(OTHER, "other_frame")
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": OTHER,
                    "page_number": 2,
                    "detail_id": "dv-1",
                    "dv_name": "A-A",
                },
            )
        )
        session.set_detail_model_point("dv-1", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "IN")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")

    def test_height_prefers_live_object_with_type_fields(self):
        session = _session()
        session.add_object("curve", name="section-2d", layer="LoopFlow_Extract")
        session.set_object_user_text("curve", OBJECT_ID_KEY, OBJECT_ID)
        _add_live_source(session)
        _add_block(
            session,
            "tag",
            "TAG_HEIGHT_LASER",
            user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID},
        )
        result = _run(session, registry=_payload(objects=[]))
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", ELEVATION_DISPLAY_KEY), "320")
        self.assertEqual(session.get_object_user_text("tag", TYPE_CATEGORY_KEY), "PT")
        self.assertEqual(session.get_object_user_text("tag", TYPE_DISPLAY_NAME_KEY), "Paint")

    def test_index_from_target_view_page_name_without_frame(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            user_text={TARGET_VIEW_ID_KEY: VIEW_ID},
        )
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": OTHER,
                    "page_number": 2,
                    "detail_id": "dv-1",
                    "dv_name": "A-A",
                },
            )
        )
        session.set_detail_model_point("dv-1", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "IN")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "202")

    def test_index_prefers_target_page_when_host_detail_also_hits_view(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            user_text={
                TARGET_VIEW_ID_KEY: VIEW_ID,
                DETAIL_NO_KEY: "A",
            },
        )
        session.add_object("other_frame", name="TargetFrame", layer="M2D")
        session.set_block("other_frame", (0, 0, 0), name="Sample_Frame")
        session.set_object_user_text("other_frame", SHEET_ID_KEY, TARGET_SHEET_ID)
        session.add_object_to_layout_page(OTHER, "other_frame")
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": PAGE,
                    "page_number": 1,
                    "detail_id": "dv-host",
                    "dv_name": "Host",
                },
                {
                    "layout": OTHER,
                    "page_number": 2,
                    "detail_id": "dv-1",
                    "dv_name": "A-A",
                },
            )
        )
        session.set_detail_model_point("dv-host", (50, 50, 0))
        session.set_detail_model_point("dv-1", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertNotIn("ambiguous", result.warnings or ())
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "IN")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")
        self.assertEqual(session.get_object_user_text("tag", DETAIL_NO_KEY), "A")

    def test_index_does_not_write_detail_no(self):
        session = _session()
        _add_target_frame(session)
        _add_block(
            session,
            "tag",
            "TAG_ELEV_1",
            user_text={TARGET_SHEET_ID_KEY: TARGET_SHEET_ID},
        )
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")
        self.assertIsNone(session.get_object_user_text("tag", DETAIL_NO_KEY))

    def test_index_from_dc_page_name_with_letter_suffix(self):
        session = _session()
        page = "DC__201.a2"
        session.set_layout_pages([PAGE, page])
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            user_text={TARGET_VIEW_ID_KEY: VIEW_ID},
        )
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": page,
                    "page_number": 2,
                    "detail_id": "dv-1",
                    "dv_name": "A-A",
                },
            )
        )
        session.set_detail_model_point("dv-1", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "DC")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "201.a2")

    def test_index_from_dc_page_name_ending_with_letter(self):
        session = _session()
        page = "DC__201.2a"
        session.set_layout_pages([PAGE, page])
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            user_text={TARGET_VIEW_ID_KEY: VIEW_ID},
        )
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": page,
                    "page_number": 2,
                    "detail_id": "dv-1",
                    "dv_name": "A-A",
                },
            )
        )
        session.set_detail_model_point("dv-1", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "DC")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "201.2a")

    def test_index_falls_back_to_host_when_other_hits_are_unnumbered(self):
        host = "DC__201.a2"
        cover = "封面"
        session = _session()
        session.set_layout_pages([host, cover, PAGE, OTHER])
        session.set_current_layout_page(host)
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            page=host,
            user_text={TARGET_VIEW_ID_KEY: VIEW_ID},
        )
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": host,
                    "page_number": 1,
                    "detail_id": "dv-host",
                    "dv_name": "Host",
                },
                {
                    "layout": cover,
                    "page_number": 2,
                    "detail_id": "dv-cover",
                    "dv_name": "Cover",
                },
            )
        )
        session.set_detail_model_point("dv-host", (50, 50, 0))
        session.set_detail_model_point("dv-cover", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertNotIn("missing_sheet", result.warnings or ())
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "DC")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "201.a2")

    def test_index_uses_stored_layout_when_two_sheets_hit_view(self):
        index_page = "目錄"
        session = _session()
        session.set_layout_pages([PAGE, OTHER, index_page])
        session.set_current_layout_page(index_page)
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            page=index_page,
            user_text={
                TARGET_VIEW_ID_KEY: VIEW_ID,
                TARGET_LAYOUT_KEY: OTHER,
            },
        )
        session.add_object("other_frame", name="TargetFrame", layer="M2D")
        session.set_block("other_frame", (0, 0, 0), name="Sample_Frame")
        session.set_object_user_text("other_frame", SHEET_ID_KEY, TARGET_SHEET_ID)
        session.add_object_to_layout_page(OTHER, "other_frame")
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": PAGE,
                    "page_number": 1,
                    "detail_id": "dv-a",
                    "dv_name": "A",
                },
                {
                    "layout": OTHER,
                    "page_number": 2,
                    "detail_id": "dv-b",
                    "dv_name": "B",
                },
                {
                    "layout": index_page,
                    "page_number": 3,
                    "detail_id": "dv-host",
                    "dv_name": "Host",
                },
            )
        )
        session.set_detail_model_point("dv-a", (50, 50, 0))
        session.set_detail_model_point("dv-b", (50, 50, 0))
        session.set_detail_model_point("dv-host", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertNotIn("ambiguous", result.warnings or ())
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "IN")
        self.assertEqual(session.get_object_user_text("tag", SHEET_REF_KEY), "101.01")

    def test_index_missing_layout_does_not_remap(self):
        index_page = "目錄"
        session = _session()
        session.set_layout_pages([PAGE, OTHER, index_page])
        session.set_current_layout_page(index_page)
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            page=index_page,
            user_text={
                TARGET_VIEW_ID_KEY: VIEW_ID,
                TARGET_LAYOUT_KEY: OTHER,
                SHEET_CODE_KEY: "IN",
                SHEET_REF_KEY: "101.01",
            },
        )
        session.add_object("other_frame", name="TargetFrame", layer="M2D")
        session.set_block("other_frame", (0, 0, 0), name="Sample_Frame")
        session.set_object_user_text("other_frame", SHEET_ID_KEY, TARGET_SHEET_ID)
        session.add_object_to_layout_page(OTHER, "other_frame")
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": PAGE,
                    "page_number": 1,
                    "detail_id": "dv-a",
                    "dv_name": "A",
                },
                {
                    "layout": OTHER,
                    "page_number": 2,
                    "detail_id": "dv-b",
                    "dv_name": "B",
                },
                {
                    "layout": index_page,
                    "page_number": 3,
                    "detail_id": "dv-host",
                    "dv_name": "Host",
                },
            )
        )
        session.set_detail_model_point("dv-a", (50, 50, 0))
        session.set_detail_model_point("dv-b", (50, 50, 0))
        session.set_detail_model_point("dv-host", (50, 50, 0))
        session.set_layout_pages([PAGE, index_page])
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertIn("missing_target", result.warnings or ())
        self.assertIn("目標消失", result.message)
        self.assertEqual(
            session.get_object_user_text("tag", SHEET_CODE_KEY), BROKEN_DISPLAY
        )
        self.assertEqual(
            session.get_object_user_text("tag", SHEET_REF_KEY), BROKEN_DISPLAY
        )

    def test_index_missing_detail_does_not_remap(self):
        index_page = "目錄"
        session = _session()
        session.set_layout_pages([PAGE, OTHER, index_page])
        session.set_current_layout_page(index_page)
        _add_block(
            session,
            "tag",
            "TAG_SECTION_DETAIL",
            page=index_page,
            user_text={
                TARGET_VIEW_ID_KEY: VIEW_ID,
                TARGET_LAYOUT_KEY: OTHER,
                SHEET_CODE_KEY: "IN",
                SHEET_REF_KEY: "101.01",
            },
        )
        session.add_object("other_frame", name="TargetFrame", layer="M2D")
        session.set_block("other_frame", (0, 0, 0), name="Sample_Frame")
        session.set_object_user_text("other_frame", SHEET_ID_KEY, TARGET_SHEET_ID)
        session.add_object_to_layout_page(OTHER, "other_frame")
        session.add_object("view", name="A-A", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("view", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("view", VIEW_ID_KEY, VIEW_ID)
        session.set_bbox("view", (0, 0, 0), (100, 100, 0))
        session.set_layout_details(
            (
                {
                    "layout": PAGE,
                    "page_number": 1,
                    "detail_id": "dv-a",
                    "dv_name": "A",
                },
                {
                    "layout": index_page,
                    "page_number": 3,
                    "detail_id": "dv-host",
                    "dv_name": "Host",
                },
            )
        )
        session.set_detail_model_point("dv-a", (50, 50, 0))
        session.set_detail_model_point("dv-host", (50, 50, 0))
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertIn("missing_target", result.warnings or ())
        self.assertIn("目標消失", result.message)
        self.assertEqual(
            session.get_object_user_text("tag", SHEET_CODE_KEY), BROKEN_DISPLAY
        )
        self.assertEqual(
            session.get_object_user_text("tag", SHEET_REF_KEY), BROKEN_DISPLAY
        )

    def test_other_page_not_touched(self):
        session = _session()
        _add_block(
            session,
            "here",
            "TAG_HEIGHT_GRAB",
            user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID},
        )
        _add_block(
            session,
            "there",
            "TAG_HEIGHT_GRAB",
            page=OTHER,
            user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID},
        )
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("here", TYPE_CATEGORY_KEY), "PT")
        self.assertIsNone(session.get_object_user_text("there", TYPE_CATEGORY_KEY))


class SkipTests(unittest.TestCase):
    def test_locked_tag_not_overwritten(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_HEIGHT_GRAB",
            user_text={
                SOURCE_OBJECT_ID_KEY: OBJECT_ID,
                LOCK_STATE_KEY: "x",
                ELEVATION_BASIS_KEY: "OLD",
                REMARKS_MANUAL_KEY: "留著",
            },
        )
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertEqual(result.details["counts"]["skipped_locked"], 1)
        self.assertEqual(session.get_object_user_text("tag", ELEVATION_BASIS_KEY), "OLD")
        self.assertEqual(session.get_object_user_text("tag", REMARKS_MANUAL_KEY), "留著")
        self.assertIsNone(session.get_object_user_text("tag", HOST_SHEET_ID_KEY))

    def test_tag_dw_not_overwritten(self):
        session = _session()
        _add_block(session, "tag", "TAG_DW", user_text={DW_ID_KEY: "D01"})
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertEqual(session.get_object_user_text("tag", DW_ID_KEY), "D01")
        self.assertIsNone(session.get_object_user_text("tag", HOST_SHEET_ID_KEY))

    def test_title_frame_scale_and_drawing_untouched(self):
        session = _session()
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertEqual(session.get_object_user_text("frame", SCALE_KEY), "1:50")
        self.assertEqual(session.get_object_user_text("frame", DRAWING_NO_KEY), "IN 201")
        self.assertEqual(session.get_object_user_text("frame", DRAWING_NAME_KEY), "立面")

    def test_elev_0_sheet_code_untouched(self):
        session = _session()
        _add_block(session, "tag", "TAG_ELEV_0", user_text={SHEET_CODE_KEY: "201"})
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertEqual(session.get_object_user_text("tag", SHEET_CODE_KEY), "201")
        self.assertIsNone(session.get_object_user_text("tag", HOST_SHEET_ID_KEY))

    def test_missing_source_writes_dash(self):
        session = _session()
        _add_block(session, "tag", "TAG_HEIGHT_GRAB")
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertIn("missing_source", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", ELEVATION_BASIS_KEY), MISSING_DISPLAY)
        self.assertEqual(session.get_object_user_text("tag", HOST_SHEET_ID_KEY), SHEET_ID)

    def test_orphaned_object_writes_dash(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_HEIGHT_GRAB",
            user_text={SOURCE_OBJECT_ID_KEY: "ffffffff-ffff-4fff-8fff-ffffffffffff"},
        )
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertIn("orphaned", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", TYPE_CATEGORY_KEY), BROKEN_DISPLAY)
        state = session.get_view_state("tag")
        self.assertEqual(state.color, COLOR_BROKEN_RGB)

    def test_broken_tag_is_not_refilled(self):
        session = _session()
        _add_block(
            session,
            "tag",
            "TAG_HEIGHT_GRAB",
            user_text={
                SOURCE_OBJECT_ID_KEY: OBJECT_ID,
                TYPE_CATEGORY_KEY: BROKEN_DISPLAY,
                HEALTH_STATE_KEY: "broken",
            },
        )
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertIn("skipped_broken", result.warnings)
        self.assertEqual(
            session.get_object_user_text("tag", TYPE_CATEGORY_KEY), BROKEN_DISPLAY
        )
        self.assertNotEqual(
            session.get_object_user_text("tag", TYPE_DISPLAY_NAME_KEY), "Paint"
        )

    def test_unknown_block_zero_write(self):
        session = _session()
        _add_block(session, "tag", "RANDOM_BLOCK")
        before = dict(session._object_meta["tag"]["user_text"])
        result = _run(session)
        self.assertTrue(result.ok)
        self.assertNotIn("unknown_template", result.warnings or ())
        self.assertEqual(session._object_meta["tag"]["user_text"], before)

    def test_ambiguous_duplicate_object_id(self):
        session = _session()
        _add_block(session, "tag", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        payload = _payload(objects=[_object_row(), _object_row(type_display_name="Other")])
        result = _run(session, registry=payload)
        self.assertTrue(result.ok)
        self.assertIn("ambiguous", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", TYPE_DISPLAY_NAME_KEY), MISSING_DISPLAY)


class RegistryFileTests(unittest.TestCase):
    """Registry 檔在 .3dm 同層的 `_LoopFlow_Config/loopflow/<專案名稱>/`。"""

    def _project(self):
        session = _session()
        root = Path(session.document_path()).parent
        return session, root, registry_dir(root, PROJECT_ID)

    def test_uses_last_good_when_official_missing(self):
        session, root, folder = self._project()
        last_good = folder / "Project_Registry.last-good.json"
        last_good.write_text(json.dumps(_payload(revision=3), ensure_ascii=False), encoding="utf-8")
        _add_block(session, "tag", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        result = run_infuser_part(session, catalog=_catalog())
        self.assertTrue(result.ok, result.message)
        self.assertIn("used_last_good", result.warnings)
        self.assertEqual(session.get_object_user_text("tag", TYPE_DISPLAY_NAME_KEY), "Paint")
        self.assertEqual(session.get_object_user_text("tag", LAST_SYNCED_REVISION_KEY), "3")
        self.assertFalse((folder / "Project_Registry.json").exists())

    def test_corrupt_official_stops_and_does_not_write(self):
        session, root, folder = self._project()
        (folder / "Project_Registry.json").write_text("{not json", encoding="utf-8")
        _add_block(session, "tag", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        before = _snapshot(session)
        result = run_infuser_part(session, catalog=_catalog())
        self.assertFalse(result.ok)
        self.assertIsNone(session.get_object_user_text("tag", TYPE_CATEGORY_KEY))
        self.assertEqual(session._object_meta["tag"]["user_text"], before["objects"]["tag"]["user_text"])

    def test_missing_registry_item_still_injects(self):
        session, root, folder = self._project()
        _add_block(
            session,
            "item",
            "TAG_ITEM",
            user_text={SOURCE_BLOCK_NAME_KEY: "FF-01__Chair-1"},
        )
        _add_block(session, "height", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        result = run_infuser_part(session, catalog=_catalog())
        self.assertTrue(result.ok)
        self.assertIn("missing_registry", result.warnings)
        self.assertEqual(session.get_object_user_text("item", ITEM_NAME_KEY), "Chair-1")
        # fc-16：查不到資料不等於斷連；保留原值，只列為待檢查。
        self.assertIsNone(session.get_object_user_text("height", TYPE_CATEGORY_KEY))
        self.assertNotEqual(session.get_object_user_text("height", HEALTH_STATE_KEY), "broken")
        self.assertFalse((folder / "Project_Registry.json").exists())

    def test_registry_moved_away_and_back_keeps_tag_without_rebind(self):
        """fc-16：Registry 暫時移走再放回，Tag 可正常更新，不需重綁。"""
        session, root, folder = self._project()
        _add_block(
            session,
            "height",
            "TAG_HEIGHT_GRAB",
            user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID, TYPE_CATEGORY_KEY: "PT", TYPE_DISPLAY_NAME_KEY: "舊值"},
        )
        before = dict(session._object_meta["height"]["user_text"])
        away = run_infuser_part(session, catalog=_catalog())
        self.assertTrue(away.ok, away.message)
        self.assertEqual(away.details["counts"]["missing_registry"], 1)
        self.assertEqual(session._object_meta["height"]["user_text"], before)
        (folder / "Project_Registry.json").write_text(json.dumps(_payload(revision=4), ensure_ascii=False), encoding="utf-8")
        back = run_infuser_part(session, catalog=_catalog())
        self.assertTrue(back.ok, back.message)
        self.assertEqual(back.details["counts"]["updated"], 1)
        self.assertEqual(session.get_object_user_text("height", TYPE_DISPLAY_NAME_KEY), "Paint")
        self.assertEqual(session.get_object_user_text("height", LAST_SYNCED_REVISION_KEY), "4")

    def test_missing_registry_height_reads_live_object(self):
        session, root, folder = self._project()
        _add_live_source(session)
        _add_block(
            session,
            "item",
            "TAG_ITEM",
            user_text={SOURCE_BLOCK_NAME_KEY: "FF-01__Chair-1"},
        )
        _add_block(session, "height", "TAG_HEIGHT_GRAB", user_text={SOURCE_OBJECT_ID_KEY: OBJECT_ID})
        result = run_infuser_part(session, catalog=_catalog())
        self.assertTrue(result.ok, result.message)
        self.assertIn("missing_registry", result.warnings)
        self.assertEqual(session.get_object_user_text("item", ITEM_NAME_KEY), "Chair-1")
        self.assertEqual(session.get_object_user_text("height", TYPE_CATEGORY_KEY), "PT")
        self.assertEqual(session.get_object_user_text("height", ELEVATION_DISPLAY_KEY), "320")
        self.assertEqual(session.get_object_user_text("height", TYPE_DISPLAY_NAME_KEY), MISSING_DISPLAY)
        self.assertFalse((folder / "Project_Registry.json").exists())

    def test_reader_does_not_create_files(self):
        root = Path(tempfile.mkdtemp())
        result = load_published_registry(PROJECT_ID, document_path=str(root / "model.3dm"))
        self.assertTrue(result.ok)
        self.assertIn("missing_registry", result.warnings)
        self.assertFalse((root / CONFIG_DIR_NAME).exists())


if __name__ == "__main__":
    unittest.main()
