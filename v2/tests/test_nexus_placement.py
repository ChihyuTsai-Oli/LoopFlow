# -*- coding: utf-8 -*-
"""NX-05 Space 命中與高程：EXT 四因、不取第一個、BC 非 Block 阻擋。"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.features.dictionary import schema
from loopflow.features.dictionary.layer_paths import SYSTEM_LAYERS, to_full_path
from loopflow.features.dictionary.loader import TypeCatalog, TypeRecord, load_from_table
from loopflow.features.model_data.identity import apply_identity
from loopflow.features.model_data.placement import (
    ELEVATION_BASIS_KEY,
    ELEVATION_VALUE_KEY,
    apply_placement,
    scan_placement,
)
from loopflow.features.model_data.space import (
    SPACE_BOUNDARY_LAYER,
    SPACE_DISPLAY_KEY,
    SPACE_FRAME_DISPLAY_KEY,
    SPACE_ID_KEY,
)
from loopflow.features.model_data.verify import verify_model_data
from loopflow.foundation.usertext import LEVEL_DATUM_KEY, LEVEL_ID_KEY
from loopflow.platform.rhino.memory import MemorySession

LAYER = "02_Wall_牆面::_Partition_Lightweight.輕隔間"
FULL = to_full_path(LAYER)
SPACE_A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
SPACE_B = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
LEVEL_1 = "11111111-1111-4111-8111-111111111111"
LEVEL_2 = "22222222-2222-4222-8222-222222222222"


def _row(**overrides):
    row = [None] * len(schema.DISPLAY_COLUMNS)
    values = {
        "layer_path": LAYER,
        "construction_default": "New",
        "type_id": "WL-01",
        "type_display_name": "輕隔間牆",
        "estimation_unit": "cm",
        "measurement_rule": "LEN_W",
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
    session.ensure_layer(FULL)
    return session


def _add_space(session, object_id, polygon, space_id, display, level_id=LEVEL_1):
    session.ensure_layer(SPACE_BOUNDARY_LAYER)
    session.add_object(object_id, name=display, layer=SPACE_BOUNDARY_LAYER)
    session.set_curve(object_id, polygon, closed=True)
    session.set_object_user_text(object_id, SPACE_ID_KEY, space_id)
    session.set_object_user_text(object_id, SPACE_FRAME_DISPLAY_KEY, display)
    session.set_object_user_text(object_id, LEVEL_ID_KEY, level_id)


def _add_level(session, object_id, polygon, level_id, datum="0"):
    layer = SYSTEM_LAYERS[1]
    session.ensure_layer(layer)
    session.add_object(object_id, name=str(datum), layer=layer)
    session.set_curve(object_id, polygon, closed=True)
    session.set_object_user_text(object_id, LEVEL_ID_KEY, level_id)
    session.set_object_user_text(object_id, LEVEL_DATUM_KEY, str(datum))


def _add_model(session, object_id, *, bbox=None, block=None):
    session.add_object(object_id, layer=FULL)
    if bbox:
        session.set_bbox(object_id, bbox[0], bbox[1])
    if block:
        session.set_block(object_id, block)


class PlacementTests(unittest.TestCase):
    def test_ext_four_reasons(self):
        catalog = _catalog(_row())
        missing_layer = _session()
        _add_model(missing_layer, "a", bbox=((1, 1, 0), (2, 2, 3)))
        self.assertFalse(missing_layer.has_layer(SPACE_BOUNDARY_LAYER))
        r1 = scan_placement(missing_layer, catalog=catalog)
        self.assertEqual(r1.details["ext"][0]["reason"], "no_boundary_layer")

        empty = _session()
        empty.ensure_layer(SPACE_BOUNDARY_LAYER)
        _add_model(empty, "a", bbox=((1, 1, 0), (2, 2, 3)))
        r2 = scan_placement(empty, catalog=catalog)
        self.assertEqual(r2.details["ext"][0]["reason"], "layer_without_boundary")

        no_bbox = _session()
        _add_space(no_bbox, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(no_bbox, "a")
        r3 = scan_placement(no_bbox, catalog=catalog)
        self.assertEqual(r3.details["ext"][0]["reason"], "bbox_unavailable")

        miss = _session()
        _add_space(miss, "s1", [[0, 0], [4, 0], [4, 4], [0, 4]], SPACE_A, "客廳")
        _add_model(miss, "a", bbox=((20, 20, 0), (21, 21, 3)))
        r4 = scan_placement(miss, catalog=catalog)
        self.assertEqual(r4.details["ext"][0]["reason"], "outside_all_boundaries")

    def test_hit_writes_space_and_bh(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session, "wall", bbox=((2, 2, 0), (3, 3, 270)))
        catalog = _catalog(_row(elevation_basis="BH"))
        applied = apply_placement(session, catalog=catalog)
        self.assertTrue(applied.ok, applied.message)
        self.assertEqual(session.get_object_user_text("wall", SPACE_ID_KEY), SPACE_A)
        self.assertEqual(session.get_object_user_text("wall", SPACE_DISPLAY_KEY), "客廳")
        self.assertEqual(session.get_object_user_text("wall", ELEVATION_BASIS_KEY), "BH")
        self.assertEqual(session.get_object_user_text("wall", ELEVATION_VALUE_KEY), "0")
        self.assertIsNone(session.get_object_user_text("wall", "Q_01_寬度W"))
        self.assertFalse(applied.details["publish_ready"])

    def test_th_ch_and_bc(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session, "th", bbox=((1, 1, 10), (2, 2, 40)))
        catalog_th = _catalog(_row(elevation_basis="TH"))
        apply_placement(session, catalog=catalog_th)
        self.assertEqual(session.get_object_user_text("th", ELEVATION_VALUE_KEY), "40")

        session2 = _session()
        _add_space(session2, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session2, "ch", bbox=((1, 1, 250), (2, 2, 270)))
        apply_placement(session2, catalog=_catalog(_row(elevation_basis="CH")))
        self.assertEqual(session2.get_object_user_text("ch", ELEVATION_VALUE_KEY), "250")

        session3 = _session()
        _add_space(session3, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session3, "blk", bbox=((1, 1, 0), (2, 2, 10)), block=(1.5, 1.5, 15))
        apply_placement(session3, catalog=_catalog(_row(elevation_basis="BC")))
        self.assertEqual(session3.get_object_user_text("blk", ELEVATION_VALUE_KEY), "15")

    def test_bc_on_non_block_blocks_elevation(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session, "wall", bbox=((1, 1, 0), (2, 2, 10)))
        result = apply_placement(session, catalog=_catalog(_row(elevation_basis="BC")))
        self.assertIn("wall", result.details["remaining"])
        self.assertEqual(session.get_object_user_text("wall", SPACE_ID_KEY), SPACE_A)
        self.assertIsNone(session.get_object_user_text("wall", ELEVATION_BASIS_KEY))

    def test_legacy_th_bh_is_migration_only(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session, "wall", bbox=((1, 1, 0), (2, 2, 10)))
        catalog = TypeCatalog(
            schema_id=schema.SCHEMA_ID,
            schema_version=schema.SCHEMA_VERSION,
            title=schema.TITLE_ROW,
            types=(
                TypeRecord(
                    layer_path=LAYER,
                    type_id="EX-01",
                    type_category="EX",
                    type_sequence="01",
                    type_display_name="鋼筋混凝土",
                    construction_default="Existing",
                    estimation_unit="樘",
                    measurement_rule="COUNT",
                    elevation_basis="TH/BH",
                    remarks_default=None,
                ),
            ),
        )
        scanned = scan_placement(session, catalog=catalog)
        self.assertIn("migration_th_bh", scanned.warnings)
        applied = apply_placement(session, catalog=catalog)
        self.assertEqual(session.get_object_user_text("wall", SPACE_ID_KEY), SPACE_A)
        self.assertIsNone(session.get_object_user_text("wall", ELEVATION_BASIS_KEY))

    def test_multi_level_same_xy_does_not_pick_first(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "1F客廳", LEVEL_1)
        _add_space(session, "s2", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_B, "2F臥室", LEVEL_2)
        _add_model(session, "wall", bbox=((2, 2, 0), (3, 3, 3)))
        scanned = scan_placement(session, catalog=_catalog(_row()))
        item = scanned.details["items"][0]
        self.assertIn("ambiguous_space", item["issues"])
        self.assertIsNone(item["space_id"])
        applied = apply_placement(session, catalog=_catalog(_row()))
        self.assertIsNone(session.get_object_user_text("wall", SPACE_ID_KEY))
        self.assertIn("wall", applied.details["remaining"])

    def test_shared_edge_rooms_hit_interior(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [5, 0], [5, 4], [0, 4]], SPACE_A, "客廳")
        _add_space(session, "s2", [[5, 0], [10, 0], [10, 4], [5, 4]], SPACE_B, "餐廳")
        _add_model(session, "left", bbox=((1, 1, 0), (2, 2, 3)))
        _add_model(session, "right", bbox=((7, 1, 0), (8, 2, 3)))
        apply_placement(session, catalog=_catalog(_row()))
        self.assertEqual(session.get_object_user_text("left", SPACE_ID_KEY), SPACE_A)
        self.assertEqual(session.get_object_user_text("right", SPACE_ID_KEY), SPACE_B)

    def test_named_curve_off_boundary_layer_is_ignored(self):
        """只有 Space_Boundaries 圖層上的曲線算 Space；登記（選單 3）會自動搬層。"""
        session = _session()
        session.add_object("hall", name="廊道", layer=FULL)
        session.set_curve("hall", [[0, 0], [10, 0], [10, 8], [0, 8]], closed=True)
        session.set_object_user_text("hall", SPACE_ID_KEY, SPACE_A)
        session.set_object_user_text("hall", SPACE_DISPLAY_KEY, "廊道")
        _add_model(session, "floor", bbox=((2, 2, 0), (3, 3, 1)))
        applied = apply_placement(session, catalog=_catalog(_row()))
        self.assertTrue(applied.ok, applied.message)
        self.assertEqual(session.get_object_user_text("floor", SPACE_ID_KEY), "EXT")

    def test_wall_outside_center_hits_by_corner(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "衛浴")
        _add_model(session, "wall", bbox=((-1, 2, 0), (0.4, 3, 270)))
        applied = apply_placement(session, catalog=_catalog(_row()))
        self.assertTrue(applied.ok, applied.message)
        self.assertEqual(session.get_object_user_text("wall", SPACE_DISPLAY_KEY), "衛浴")

    def _slanted(self, *polygons, outline, saved=None):
        """斜放物件：外接矩形取輪廓的極值，輪廓另外給。"""
        session = _session()
        for index, (polygon, space_id, name) in enumerate(polygons):
            _add_space(session, "s%s" % index, polygon, space_id, name)
        xs, ys = [p[0] for p in outline], [p[1] for p in outline]
        _add_model(session, "item", bbox=((min(xs), min(ys), 0), (max(xs), max(ys), 3)))
        session.set_outline("item", outline)
        if saved:
            session.set_object_user_text("item", SPACE_ID_KEY, saved)
        return session

    ROOM_A = ([[0, 0], [10, 0], [10, 10], [0, 10]], SPACE_A, "客廳")
    ROOM_B = ([[10, 0], [20, 0], [20, 10], [10, 10]], SPACE_B, "餐廳")

    def test_slanted_object_is_judged_by_its_outline(self):
        """平行四邊形：外接矩形的角落在隔壁，物件本身完全在客廳。"""
        room = ([[0, 0], [10, 0], [14, 10], [4, 10]], SPACE_A, "客廳")
        beside = ([[10, 0], [20, 0], [24, 10], [14, 10]], SPACE_B, "餐廳")
        outline = ((8, 1), (9, 1), (12.5, 9), (11.5, 9))
        for saved in (None, SPACE_A, SPACE_B):
            with self.subTest(saved=saved):
                session = self._slanted(room, beside, outline=outline, saved=saved)
                asked = []
                applied = apply_placement(
                    session, catalog=_catalog(_row()), ask_space=lambda *a: asked.append(a)
                )
                self.assertTrue(applied.ok, applied.message)
                self.assertEqual(asked, [])
                self.assertEqual(session.get_object_user_text("item", SPACE_ID_KEY), SPACE_A)

    def test_outline_really_in_two_rooms_still_asks(self):
        session = self._slanted(self.ROOM_A, self.ROOM_B, outline=((8, 5), (10, 3), (13, 6), (11, 8)))
        item = scan_placement(session, catalog=_catalog(_row())).details["items"][0]
        self.assertIn("ambiguous_space", item["issues"])
        self.assertEqual({row["space_id"] for row in item["candidate_spaces"]}, {SPACE_A, SPACE_B})

    def test_saved_choice_is_kept_when_outline_touches_both(self):
        session = self._slanted(
            self.ROOM_A, self.ROOM_B, outline=((8, 5), (10, 3), (13, 6), (11, 8)), saved=SPACE_B
        )
        item = scan_placement(session, catalog=_catalog(_row())).details["items"][0]
        self.assertEqual((item["space_id"], item["issues"]), (SPACE_B, ()))

    def test_same_room_at_every_angle(self):
        """貼著共用牆線的矩形，轉到任何角度都判到同一個房間。"""
        import math

        flush = ((4, 2), (10, 2), (10, 6), (4, 6))
        for degree in range(360):
            angle = math.radians(degree)
            cos, sin = math.cos(angle), math.sin(angle)

            def turn(points):
                return [[x * cos - y * sin + 731.3, x * sin + y * cos - 412.7] for x, y in points]

            rooms = [(turn(poly), sid, name) for poly, sid, name in (self.ROOM_A, self.ROOM_B)]
            session = self._slanted(*rooms, outline=turn(flush))
            item = scan_placement(session, catalog=_catalog(_row())).details["items"][0]
            self.assertEqual((degree, item["space_id"], item["issues"]), (degree, SPACE_A, ()))

    def test_unusable_outline_keeps_bounding_box_result(self):
        for outline in (None, (), ((-5, -5), (-4, -4))):
            with self.subTest(outline=outline):
                session = _session()
                for name, room in (("s1", self.ROOM_A), ("s2", self.ROOM_B)):
                    _add_space(session, name, *room)
                _add_model(session, "item", bbox=((8, 3, 0), (13, 8, 3)))
                session.set_outline("item", outline)
                item = scan_placement(session, catalog=_catalog(_row())).details["items"][0]
                self.assertIn("ambiguous_space", item["issues"])

    def test_level_datum_overrides_world_z(self):
        session = _session()
        _add_level(session, "lv", [[-1, -1], [20, -1], [20, 20], [-1, 20]], LEVEL_1, "50")
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session, "slab", bbox=((2, 2, 0), (3, 3, 20)))
        applied = apply_placement(session, catalog=_catalog(_row(elevation_basis="BH")))
        self.assertTrue(applied.ok, applied.message)
        self.assertEqual(session.get_object_user_text("slab", ELEVATION_VALUE_KEY), "50")
        session.set_object_user_text("lv", LEVEL_DATUM_KEY, "80")
        applied = apply_placement(session, catalog=_catalog(_row(elevation_basis="BH")))
        self.assertEqual(session.get_object_user_text("slab", ELEVATION_VALUE_KEY), "80")

    def test_level_datum_plus_relative_height(self):
        session = _session()
        _add_level(session, "lv", [[-1, -1], [20, -1], [20, 20], [-1, 20]], LEVEL_1, "50")
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session, "sill", bbox=((2, 2, 100), (3, 3, 120)))
        applied = apply_placement(session, catalog=_catalog(_row(elevation_basis="BH")))
        self.assertTrue(applied.ok, applied.message)
        self.assertEqual(session.get_object_user_text("sill", ELEVATION_VALUE_KEY), "150")

    def test_same_name_highlights_frame_and_uses_space_id(self):
        from unittest.mock import patch

        session = _session()
        _add_space(session, "s1", [(0, 0), (5, 0), (5, 8), (0, 8)], SPACE_A, "廊道")
        _add_space(session, "s2", [(5, 0), (10, 0), (10, 8), (5, 8)], SPACE_B, "廊道")
        _add_model(session, "wall", bbox=((3, 2, 0), (7, 3, 3)))

        def choose(items, on_select, **kwargs):
            self.assertEqual(len({row["label"] for row in items}), 2)
            for row in items:
                self.assertIn("廊道", row["label"])
                on_select(row)
                self.assertTrue(session.get_view_state(row["object_id"]).selected)
            return next(row for row in items if row["space_id"] == SPACE_B)

        with patch("loopflow.platform.rhino.prompts.ask_layout_detail_choice", side_effect=choose) as picker:
            result = apply_placement(session, catalog=_catalog(_row()))
            picker.assert_called_once()
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("wall", SPACE_ID_KEY), SPACE_B)
        self.assertEqual(session.get_object_user_text("wall", SPACE_DISPLAY_KEY), "廊道")
        self.assertFalse(session.get_view_state("s2").selected)
        self.assertEqual(scan_placement(session, catalog=_catalog(_row())).details["items"][0]["space_id"], SPACE_B)

    def test_same_name_cancel_does_not_pick_a_floor(self):
        session = _session()
        for oid, sid, level in (("a", SPACE_A, LEVEL_1), ("b", SPACE_B, LEVEL_2)):
            _add_space(session, oid, [(0, 0), (10, 0), (10, 8), (0, 8)], sid, "衛浴", level)
        _add_model(session, "wall", bbox=((2, 2, 0), (3, 3, 3)))
        asked = []
        result = apply_placement(session, catalog=_catalog(_row()), ask_space=lambda _, names: asked.append(names))
        self.assertEqual(len(asked), 1)
        self.assertEqual(len(set(asked[0])), 2)
        self.assertIn("wall", result.details["remaining"])
        self.assertIsNone(session.get_object_user_text("wall", SPACE_ID_KEY))

    def test_ambiguous_prompt_zooms_and_writes_chosen_space(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳", LEVEL_1)
        _add_space(session, "s2", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_B, "廊道", LEVEL_2)
        _add_model(session, "a", bbox=((2, 2, 0), (3, 3, 3)))
        _add_model(session, "b", bbox=((4, 4, 0), (5, 5, 3)))
        asked = []

        def ask(object_id, names):
            asked.append((object_id, tuple(names)))
            return "客廳"

        applied = apply_placement(session, catalog=_catalog(_row()), ask_space=ask)
        self.assertTrue(applied.ok, applied.message)
        self.assertEqual([item[0] for item in asked], ["a", "b"])
        self.assertEqual(session.zoomed_object_ids, ["a", "b"])
        self.assertEqual(session.get_object_user_text("a", SPACE_ID_KEY), SPACE_A)
        self.assertEqual(session.get_object_user_text("b", SPACE_DISPLAY_KEY), "客廳")
        asked.clear()
        session.zoomed_object_ids = []
        session.set_layer_user_text(FULL, "lf_type_id", "WL-01")
        apply_identity(session, catalog=_catalog(_row()))
        again = apply_placement(session, catalog=_catalog(_row()), ask_space=ask)
        self.assertTrue(again.ok, again.message)
        self.assertEqual(asked, [])
        self.assertEqual(session.zoomed_object_ids, [])
        popups = []
        verified = verify_model_data(
            session,
            catalog=_catalog(_row()),
            show_message=popups.append,
        )
        self.assertTrue(verified.ok, verified.message)
        self.assertEqual(verified.details["mismatch_count"], 0)

    def test_ambiguous_wrong_name_skips_object(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_space(session, "s2", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_B, "廊道")
        _add_model(session, "wall", bbox=((2, 2, 0), (3, 3, 3)))
        applied = apply_placement(
            session,
            catalog=_catalog(_row()),
            ask_space=lambda _oid, _names: "書房",
        )
        self.assertIsNone(session.get_object_user_text("wall", SPACE_ID_KEY))
        self.assertIn("wall", applied.details["remaining"])

    def test_structure_object_is_skipped(self):
        session = _session()
        _add_space(session, "s1", [[0, 0], [10, 0], [10, 8], [0, 8]], SPACE_A, "客廳")
        _add_model(session, "wall", bbox=((1, 1, 0), (2, 2, 10)))
        structure = to_full_path("00_STR_結構::Beam.樑")
        session.ensure_layer(structure)
        session.add_object("beam", layer=structure)
        session.set_bbox("beam", (4, 4, 0), (5, 5, 10))
        scanned = scan_placement(session, catalog=_catalog(_row()))
        ids = [item["rhino_id"] for item in scanned.details["items"]]
        self.assertEqual(ids, ["wall"])
        self.assertNotIn("beam", ids)


if __name__ == "__main__":
    unittest.main()
