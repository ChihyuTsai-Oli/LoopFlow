# -*- coding: utf-8 -*-
"""E02 Extract CP：複製 Section 線稿、辨識前次產出、寫來源索引。"""
from __future__ import annotations

import copy
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.features.drawing import keys as drawing_keys
from loopflow.features.drawing.extract import (
    classify_sources,
    listed_section_roots,
    match_view_for_root,
    run_extract_cp,
    target_layer_for,
)
from loopflow.features.view.keys import (
    SCHEMA_ID_KEY,
    SCHEMA_VERSION_KEY,
    VIEW_ID_KEY,
    VIEW_SCHEMA_ID,
    VIEW_SCHEMA_VERSION,
)
from loopflow.foundation.usertext import OBJECT_ID_KEY
from loopflow.platform.rhino.memory import MemorySession

VIEW_ID = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
SOURCE_A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
SOURCE_B = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
CASES_PATH = WIP / "fixtures" / "contract" / "drawing" / "provenance_cases.json"


def _session() -> MemorySession:
    session = MemorySession()
    session.set_layout_active(False)
    for path, rgb in (
        ("A-A::Visible", drawing_keys.COLOR_VISIBLE),
        ("A-A::Hatch", drawing_keys.COLOR_HATCH),
        ("A-A::Curve_Red", (255, 0, 0)),
    ):
        session.ensure_layer(path)
        session.set_layer_appearance(path, rgb)
    session.add_object(
        "vis",
        layer="A-A::Visible",
        color=drawing_keys.COLOR_VISIBLE,
        user_text={
            OBJECT_ID_KEY: SOURCE_A,
            "_01_空間名稱": "廊道",
        },
    )
    session.add_object("hat", layer="A-A::Hatch", color=drawing_keys.COLOR_HATCH)
    session.add_object(
        "crv",
        layer="A-A::Curve_Red",
        color=(255, 0, 0),
        color_by_layer=False,
        user_text={
            drawing_keys.SOURCE_OBJECT_IDS_KEY: json.dumps([SOURCE_A, SOURCE_B]),
        },
    )
    session.add_object(
        "frame",
        name="A-A",
        layer="LoopFlow::Anchor_Frame",
        user_text={
            SCHEMA_ID_KEY: VIEW_SCHEMA_ID,
            SCHEMA_VERSION_KEY: VIEW_SCHEMA_VERSION,
            VIEW_ID_KEY: VIEW_ID,
        },
    )
    session.set_layer_locked("A-A::Visible", True)
    session.set_document_modified(False)
    return session


def _snapshot(session: MemorySession) -> dict:
    return {
        "ids": set(session.iter_object_ids()),
        "modified": session.document_modified(),
        "objects": copy.deepcopy(session._object_meta),
        "layers": copy.deepcopy(session._layers),
        "locked": session.layer_locked("A-A::Visible"),
    }


def _extract_ids(session: MemorySession):
    return [
        object_id
        for object_id in session.iter_object_ids()
        if str(session.object_layer(object_id) or "").startswith(
            drawing_keys.EXTRACT_LAYER_ROOT
        )
    ]


def _run(session, roots=("A-A",), mode="add", pick_target=None, confirm_replace=None):
    messages = []

    def _pick_roots(_current, _available):
        return tuple(roots)

    def _pick_mode(_current, _info):
        return mode

    return run_extract_cp(
        session,
        pick_roots=_pick_roots,
        pick_mode=_pick_mode,
        pick_target=pick_target,
        confirm_replace=confirm_replace or (lambda _current, _info: True),
        show_message=messages.append,
    ), messages


def _drawings(session):
    """drawing_id → 物件集合。"""
    groups = {}
    for object_id in _extract_ids(session):
        key = session.get_object_user_text(object_id, drawing_keys.DRAWING_ID_KEY)
        groups.setdefault(key, set()).add(object_id)
    return groups


class ContractFixtureTests(unittest.TestCase):
    def test_provenance_cases_match_classifier(self):
        cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
        by_id = {item["id"]: item for item in cases}
        for required in (
            "zero-source",
            "one-source",
            "many-sources",
            "manual-edit-not-current",
            "incomplete-index-still-produces",
        ):
            self.assertIn(required, by_id)
        state, coverage, _method = classify_sources([])
        self.assertEqual(coverage, "unindexed")
        self.assertEqual(state, drawing_keys.STATE_UNINDEXED)
        state, coverage, _method = classify_sources([SOURCE_A])
        self.assertEqual(coverage, "indexed")
        self.assertEqual(state, drawing_keys.STATE_CURRENT)
        state, coverage, _method = classify_sources([SOURCE_A, SOURCE_B])
        self.assertEqual(coverage, "ambiguous")
        self.assertEqual(state, drawing_keys.STATE_AMBIGUOUS)
        self.assertEqual(
            by_id["manual-edit-not-current"]["provenance_state"],
            drawing_keys.STATE_MODIFIED,
        )
        self.assertFalse(by_id["incomplete-index-still-produces"].get("block_drawing"))


class ExtractTests(unittest.TestCase):
    def test_lists_section_roots_and_curve_hex_layer(self):
        session = _session()
        session.ensure_layer("//_M2D::Visible")
        self.assertEqual(listed_section_roots(session), ("A-A",))
        self.assertEqual(
            target_layer_for(drawing_keys.KIND_CURVE, (255, 0, 0)),
            "LoopFlow_Extract::Curve_#FF0000",
        )

    def test_general_2d_layers_are_not_section_roots(self):
        session = _session()
        for path in ("M2D::Section::MS_8_HATCH", "m2d::Curve", "M2D_A::Hatch", "SEC_1::Section::Hatches"):
            session.ensure_layer(path)
        self.assertEqual(listed_section_roots(session), ("A-A", "M2D_A", "SEC_1"))

    def test_copies_visible_hatch_curve_and_writes_ids(self):
        session = _session()
        result, messages = _run(session)
        self.assertTrue(result.ok, result.message)
        ids = _extract_ids(session)
        self.assertEqual(len(ids), 3)
        layers = {session.object_layer(object_id) for object_id in ids}
        self.assertEqual(
            layers,
            {
                drawing_keys.LAYER_VISIBLE,
                drawing_keys.LAYER_HATCH,
                "LoopFlow_Extract::Curve_#FF0000",
            },
        )
        self.assertTrue(session.layer_printable(drawing_keys.EXTRACT_LAYER_ROOT))
        self.assertTrue(session.layer_printable(drawing_keys.LAYER_VISIBLE))
        self.assertEqual(
            session.layer_print_color(drawing_keys.LAYER_VISIBLE),
            drawing_keys.COLOR_PRINT_GRAY,
        )
        self.assertEqual(
            session.layer_print_color(drawing_keys.LAYER_HATCH),
            drawing_keys.COLOR_PRINT_GRAY,
        )
        self.assertEqual(
            session.layer_print_color(drawing_keys.EXTRACT_LAYER_ROOT),
            drawing_keys.COLOR_PRINT_BLACK,
        )
        self.assertEqual(
            session.layer_print_color("LoopFlow_Extract::Curve_#FF0000"),
            drawing_keys.COLOR_PRINT_BLACK,
        )
        drawing_ids = {
            session.get_object_user_text(object_id, drawing_keys.DRAWING_ID_KEY)
            for object_id in ids
        }
        self.assertEqual(len(drawing_ids), 1)
        view_ids = {
            session.get_object_user_text(object_id, VIEW_ID_KEY) for object_id in ids
        }
        self.assertEqual(view_ids, {VIEW_ID})
        vis = next(
            object_id
            for object_id in ids
            if session.object_layer(object_id) == drawing_keys.LAYER_VISIBLE
        )
        self.assertIsNone(session.get_object_user_text(vis, OBJECT_ID_KEY))
        self.assertIsNone(session.get_object_user_text(vis, "_01_空間名稱"))
        for key in session.object_user_text_keys(vis):
            self.assertTrue(str(key).startswith("lf_"), key)
        self.assertIn(
            SOURCE_A,
            session.get_object_user_text(vis, drawing_keys.SOURCE_OBJECT_IDS_KEY),
        )
        self.assertEqual(
            session.get_object_user_text(vis, drawing_keys.PROVENANCE_STATE_KEY),
            drawing_keys.STATE_CURRENT,
        )
        crv = next(
            object_id
            for object_id in ids
            if "Curve_" in str(session.object_layer(object_id))
        )
        self.assertEqual(
            session.get_object_user_text(crv, drawing_keys.PROVENANCE_STATE_KEY),
            drawing_keys.STATE_AMBIGUOUS,
        )
        counts = result.details["counts"]
        self.assertEqual(counts["copied"], 3)
        self.assertEqual(counts["indexed"], 1)
        self.assertEqual(counts["unindexed"], 1)
        self.assertEqual(counts["ambiguous"], 1)
        self.assertTrue(result.details["coverage_incomplete"])
        self.assertTrue(messages)
        self.assertEqual(session.object_layer("vis"), "A-A::Visible")

    def test_extract_before_register_prompts_for_the_original_three(self):
        from loopflow.features.view.register import register_view

        session = _session()
        session.delete_object("frame")
        session.set_bbox("crv", (0, 0, 0), (10, 10, 0))
        self.assertTrue(_run(session)[0].ok)
        first = set(_extract_ids(session))
        self.assertEqual(len(first), 3)
        session.add_text_dot("dot", "A-A")
        session.add_clipping_plane("cp", name="A-A", section_bbox_local=(0, 0, 10, 10))
        registered = register_view(session, ("dot", "crv"), 5)
        self.assertTrue(registered.ok, registered.message)
        self.assertTrue(_run(session, mode="skip")[0].ok)
        self.assertEqual(set(_extract_ids(session)), first)
        confirmations = []
        result, _ = _run(session, mode="replace",
                         confirm_replace=lambda _, info: confirmations.append(info) or True)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(confirmations[0]["count"], 3)
        self.assertEqual(len(_extract_ids(session)), 3)
        self.assertTrue(first.isdisjoint(_extract_ids(session)))
        for oid in _extract_ids(session):
            self.assertEqual(session.get_object_user_text(oid, VIEW_ID_KEY), registered.details["view_id"])

    def test_root_fallback_does_not_replace_another_view(self):
        session = _session()
        self.assertTrue(_run(session)[0].ok)
        original = set(_extract_ids(session))
        session.set_object_user_text("frame", VIEW_ID_KEY, SOURCE_B)
        self.assertTrue(_run(session, mode="replace")[0].ok)
        self.assertTrue(original.issubset(_extract_ids(session)))
        self.assertEqual(len(_extract_ids(session)), 6)

    def test_skip_keeps_previous(self):
        session = _session()
        first, _messages = _run(session)
        self.assertTrue(first.ok, first.message)
        before = set(_extract_ids(session))
        second, _messages = _run(session, mode=drawing_keys.MODE_SKIP)
        self.assertTrue(second.ok, second.message)
        self.assertEqual(set(_extract_ids(session)), before)
        self.assertEqual(second.details["counts"]["copied"], 0)

    def test_replace_deletes_previous_and_keeps_drawing_id(self):
        session = _session()
        first, _messages = _run(session)
        old_ids = set(_extract_ids(session))
        drawing_id = session.get_object_user_text(
            next(iter(old_ids)), drawing_keys.DRAWING_ID_KEY
        )
        second, _messages = _run(session, mode=drawing_keys.MODE_REPLACE)
        self.assertTrue(second.ok, second.message)
        new_ids = set(_extract_ids(session))
        self.assertEqual(len(new_ids), 3)
        self.assertTrue(old_ids.isdisjoint(new_ids))
        self.assertEqual(
            session.get_object_user_text(
                next(iter(new_ids)), drawing_keys.DRAWING_ID_KEY
            ),
            drawing_id,
        )

    def test_add_keeps_old_and_creates_new_drawing_id(self):
        session = _session()
        first, _messages = _run(session)
        old_ids = set(_extract_ids(session))
        old_drawing = session.get_object_user_text(
            next(iter(old_ids)), drawing_keys.DRAWING_ID_KEY
        )
        second, _messages = _run(session, mode=drawing_keys.MODE_ADD)
        self.assertTrue(second.ok, second.message)
        all_ids = set(_extract_ids(session))
        self.assertEqual(len(all_ids), 6)
        drawings = {
            session.get_object_user_text(object_id, drawing_keys.DRAWING_ID_KEY)
            for object_id in all_ids
        }
        self.assertEqual(len(drawings), 2)
        self.assertIn(old_drawing, drawings)

    def test_modified_replace_is_blocked(self):
        session = _session()
        first, _messages = _run(session)
        self.assertTrue(first.ok, first.message)
        for object_id in _extract_ids(session):
            session.set_object_user_text(
                object_id,
                drawing_keys.PROVENANCE_STATE_KEY,
                drawing_keys.STATE_MODIFIED,
            )
        before = _snapshot(session)
        second, _messages = _run(session, mode=drawing_keys.MODE_REPLACE)
        self.assertFalse(second.ok)
        self.assertEqual(second.status, "blocked")
        self.assertIn("modified_drawing", second.blocking)
        self.assertEqual(_snapshot(session)["ids"], before["ids"])

    def test_add_is_the_default_option(self):
        """fc-04：選單預設是「新增」。"""
        self.assertEqual(drawing_keys.mode_labels()[0][1], drawing_keys.MODE_ADD)

    def _two_drafts(self):
        session = _session()
        self.assertTrue(_run(session)[0].ok)
        first = set(_extract_ids(session))
        self.assertTrue(_run(session, mode=drawing_keys.MODE_ADD)[0].ok)
        groups = _drawings(session)
        self.assertEqual(len(groups), 2)
        first_id = next(key for key, ids in groups.items() if ids == first)
        second_id = next(key for key in groups if key != first_id)
        return session, first_id, second_id

    def test_replace_only_the_chosen_draft(self):
        """fc-04：兩份舊稿只取代指定的一份，沿用其圖面編號。"""
        session, first_id, second_id = self._two_drafts()
        untouched = set(_drawings(session)[second_id])
        offered = []

        def _pick(_current, info):
            offered.append(sorted(item["drawing_id"] for item in info["drawings"]))
            return first_id

        result, _messages = _run(session, mode=drawing_keys.MODE_REPLACE, pick_target=_pick)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(offered, [sorted([first_id, second_id])])
        groups = _drawings(session)
        self.assertEqual(len(_extract_ids(session)), 6)
        self.assertEqual(groups[second_id], untouched)
        self.assertEqual(len(groups[first_id]), 3)

    def test_replace_confirm_highlights_target_and_shows_count(self):
        session, first_id, second_id = self._two_drafts()
        target = set(_drawings(session)[first_id])
        seen = []

        def _confirm(current, info):
            selected = {
                object_id
                for object_id in current.iter_object_ids()
                if (current.get_view_state(object_id) or None) and current.get_view_state(object_id).selected
            }
            seen.append((info["count"], selected))
            return False

        before = _snapshot(session)["ids"]
        result, _messages = _run(
            session,
            mode=drawing_keys.MODE_REPLACE,
            pick_target=lambda _c, _i: first_id,
            confirm_replace=_confirm,
        )
        self.assertEqual(result.status, "cancelled")
        self.assertEqual(seen, [(3, target)])
        self.assertEqual(_snapshot(session)["ids"], before)

    def _assert_failed_replace_keeps_old(self, session, prepare):
        self.assertTrue(_run(session)[0].ok)
        old = set(_extract_ids(session))
        prepare(session)
        result, messages = _run(session, mode=drawing_keys.MODE_REPLACE)
        self.assertFalse(result.ok)
        self.assertEqual(messages, [])
        self.assertEqual(set(_extract_ids(session)), old)
        self.assertIn("舊稿", result.message)
        return result

    def test_empty_source_keeps_old_draft(self):
        def _empty(session):
            for object_id in ("vis", "hat", "crv"):
                session.delete_object(object_id)

        result = self._assert_failed_replace_keeps_old(_session(), _empty)
        self.assertIn("empty_source", result.blocking)

    def test_all_copies_failing_keeps_old_draft(self):
        def _broken(session):
            session.copy_object = lambda _object_id: None

        self._assert_failed_replace_keeps_old(_session(), _broken)

    def test_partial_copy_failure_removes_new_and_keeps_old(self):
        def _flaky(session):
            real = session.copy_object
            calls = []

            def _copy(object_id):
                calls.append(object_id)
                return None if len(calls) == 2 else real(object_id)

            session.copy_object = _copy

        self._assert_failed_replace_keeps_old(_session(), _flaky)

    def test_error_midway_removes_new_and_keeps_old(self):
        def _boom(session):
            real = session.copy_object
            calls = []

            def _copy(object_id):
                calls.append(object_id)
                if len(calls) == 2:
                    raise RuntimeError("simulated failure")
                return real(object_id)

            session.copy_object = _copy

        self._assert_failed_replace_keeps_old(_session(), _boom)

    def test_modified_draft_does_not_block_replacing_another(self):
        session, first_id, second_id = self._two_drafts()
        for object_id in _drawings(session)[first_id]:
            session.set_object_user_text(object_id, drawing_keys.PROVENANCE_STATE_KEY, drawing_keys.STATE_MODIFIED)
        frozen = set(_drawings(session)[first_id])
        offered = []

        def _pick(_current, info):
            offered.append([item["drawing_id"] for item in info["drawings"]])
            return second_id

        result, _messages = _run(session, mode=drawing_keys.MODE_REPLACE, pick_target=_pick)
        self.assertTrue(result.ok, result.message)
        groups = _drawings(session)
        self.assertEqual(groups[first_id], frozen)
        self.assertEqual(len(groups[second_id]), 3)

    def test_cancel_zero_write(self):
        session = _session()
        before = _snapshot(session)

        def _cancel(_current, _roots):
            return None

        result = run_extract_cp(session, pick_roots=_cancel)
        self.assertEqual(result.status, "cancelled")
        self.assertEqual(_snapshot(session), before)

    def test_missing_section_layers_blocks(self):
        session = MemorySession()
        session.set_layout_active(False)
        result = run_extract_cp(session, pick_roots=lambda _s, roots: roots)
        self.assertEqual(result.status, "blocked")
        self.assertIn("missing_section_layers", result.blocking)

    def test_layout_active_blocks(self):
        session = _session()
        session.set_layout_active(True)
        before = _snapshot(session)
        result, _messages = _run(session)
        self.assertEqual(result.status, "blocked")
        self.assertIn("layout_active", result.blocking)
        self.assertEqual(_snapshot(session)["ids"], before["ids"])

    def test_does_not_unlock_source_layer(self):
        session = _session()
        self.assertTrue(session.layer_locked("A-A::Visible"))
        result, _messages = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertTrue(session.layer_locked("A-A::Visible"))

    def test_ambiguous_view_skips_without_write(self):
        session = _session()
        session.add_object(
            "frame-2",
            name="A-A",
            layer="LoopFlow::Anchor_Frame",
            user_text={
                SCHEMA_ID_KEY: VIEW_SCHEMA_ID,
                SCHEMA_VERSION_KEY: VIEW_SCHEMA_VERSION,
                VIEW_ID_KEY: "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
            },
        )
        before = _snapshot(session)
        result, _messages = _run(session)
        self.assertEqual(result.status, "blocked")
        self.assertIn("ambiguous_view", result.blocking)
        self.assertEqual(_snapshot(session)["ids"], before["ids"])

    def test_longer_view_name_does_not_collide(self):
        views = (
            {"frame_id": "east", "view_id": "1", "name": "LF_立面"},
            {"frame_id": "west", "view_id": "2", "name": "LF_立面2"},
        )
        east = match_view_for_root("LF_立面", views)
        self.assertTrue(east.ok, east.message)
        self.assertEqual(east.details["view"]["frame_id"], "east")
        west = match_view_for_root("LF_立面2", views)
        self.assertTrue(west.ok, west.message)
        self.assertEqual(west.details["view"]["frame_id"], "west")

    def test_prefix_frame_does_not_block_extract(self):
        session = _session()
        session.add_object(
            "frame-2",
            name="A-A2",
            layer="LoopFlow::Anchor_Frame",
            user_text={
                SCHEMA_ID_KEY: VIEW_SCHEMA_ID,
                SCHEMA_VERSION_KEY: VIEW_SCHEMA_VERSION,
                VIEW_ID_KEY: "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
            },
        )
        result, _messages = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(len(_extract_ids(session)), 3)

    def test_copies_named_block_members_and_leaves_block(self):
        session = MemorySession()
        session.set_layout_active(False)
        for path, rgb in (
            ("A-A::Visible", drawing_keys.COLOR_VISIBLE),
            ("A-A::Hatch", drawing_keys.COLOR_HATCH),
            ("A-A::Curve_Red", (255, 0, 0)),
        ):
            session.ensure_layer(path)
            session.set_layer_appearance(path, rgb)
        session.add_object("section-block", layer="A-A::Visible")
        session.set_block("section-block", (0.0, 0.0, 0.0), name="A-A")
        session.set_block_members(
            "section-block",
            (
                {
                    "id": "m-vis",
                    "layer": "A-A::Visible",
                    "user_text": {
                        OBJECT_ID_KEY: SOURCE_A,
                        "_01_空間名稱": "廊道",
                    },
                },
                {"id": "m-hat", "layer": "A-A::Hatch"},
                {
                    "id": "m-crv",
                    "layer": "A-A::Curve_Red",
                    "color": (255, 0, 0),
                    "color_by_layer": False,
                },
                {"id": "m-text", "layer": "A-A::Visible", "kind": "text"},
                {"id": "m-other-parent", "layer": "B-B::Visible"},
            ),
        )
        session.add_object("other-block", name="Other", layer="A-A::Visible")
        session.set_block("other-block", (1.0, 0.0, 0.0), name="A-A")
        session.set_block_members(
            "other-block",
            ({"id": "m-decoy", "layer": "A-A::Visible"},),
        )
        session.add_object("prefix-block", layer="A-A::Visible")
        session.set_block("prefix-block", (2.0, 0.0, 0.0), name="A-A2")
        session.set_block_members(
            "prefix-block",
            ({"id": "m-prefix", "layer": "A-A2::Visible"},),
        )
        session.add_object(
            "frame",
            name="A-A",
            layer="LoopFlow::Anchor_Frame",
            user_text={
                SCHEMA_ID_KEY: VIEW_SCHEMA_ID,
                SCHEMA_VERSION_KEY: VIEW_SCHEMA_VERSION,
                VIEW_ID_KEY: VIEW_ID,
            },
        )

        result, _messages = _run(session)
        self.assertTrue(result.ok, result.message)
        ids = _extract_ids(session)
        self.assertEqual(len(ids), 3)
        self.assertTrue(
            all(not session.is_block_instance(object_id) for object_id in ids)
        )
        self.assertEqual(
            {session.object_layer(object_id) for object_id in ids},
            {
                drawing_keys.LAYER_VISIBLE,
                drawing_keys.LAYER_HATCH,
                "LoopFlow_Extract::Curve_#FF0000",
            },
        )
        for object_id in ("section-block", "other-block", "prefix-block"):
            self.assertIn(object_id, session.iter_object_ids())
            self.assertTrue(session.is_block_instance(object_id))
        vis = next(
            object_id
            for object_id in ids
            if session.object_layer(object_id) == drawing_keys.LAYER_VISIBLE
        )
        self.assertIsNone(session.get_object_user_text(vis, "_01_空間名稱"))
        self.assertIn(
            SOURCE_A,
            session.get_object_user_text(vis, drawing_keys.SOURCE_OBJECT_IDS_KEY),
        )
        self.assertEqual(
            session.get_object_user_text(vis, VIEW_ID_KEY),
            VIEW_ID,
        )

    def test_copies_block_text_dot_and_skips_text(self):
        session = MemorySession()
        session.set_layout_active(False)
        session.ensure_layer("A-A::Visible")
        session.add_object("section-block", layer="A-A::Visible")
        session.set_block("section-block", (0.0, 0.0, 0.0), name="A-A")
        session.set_block_members(
            "section-block",
            (
                {"id": "m-vis", "layer": "A-A::Visible"},
                {
                    "id": "m-dot",
                    "layer": "A-A",
                    "kind": "text_dot",
                    "text": "A-A",
                    "point": (12.0, 8.0, 0.0),
                },
                {"id": "m-text", "layer": "A-A::Visible", "kind": "text"},
                {"id": "m-note", "layer": "A-A::Notes", "kind": "annotation"},
            ),
        )
        result, _messages = _run(session)
        self.assertTrue(result.ok, result.message)
        dots = [
            object_id
            for object_id in _extract_ids(session)
            if session.is_text_dot(object_id)
        ]
        self.assertEqual(len(dots), 1)
        self.assertEqual(session.object_layer(dots[0]), drawing_keys.LAYER_TEXT)
        self.assertEqual(session.text_dot_text(dots[0]), "A-A")
        self.assertEqual(len(_extract_ids(session)), 2)

    def test_dot_keeps_matched_section_name_after_metadata_cleanup(self):
        from loopflow.features.view.register import resolve_section_hint

        for block in (False, True):
            with self.subTest(block=block):
                session = _session()
                session.add_clipping_plane("cp", name="A-A Section")
                data = {"A-A Section": "1", OBJECT_ID_KEY: SOURCE_A, "unrelated": "note"}
                if block:
                    session.add_object("section", layer="A-A::Visible")
                    session.set_block("section", (0, 0, 0), name="A-A")
                    session.set_block_members("section", [
                        dict(id="md", layer="A-A", kind="text_dot", text="NOTE", user_text=data)
                    ])
                else:
                    session.add_text_dot("dot", "NOTE")
                    session.set_object_layer("dot", "A-A")
                    for key, value in data.items():
                        session.set_object_user_text("dot", key, value)
                result, _ = _run(session)
                self.assertTrue(result.ok, result.message)
                dot, = [oid for oid in _extract_ids(session) if session.is_text_dot(oid)]
                self.assertEqual(session.text_dot_text(dot), "NOTE")
                self.assertEqual(resolve_section_hint(session, [dot], []), ("A-A Section", None))
                self.assertIsNone(session.get_object_user_text(dot, OBJECT_ID_KEY))
                self.assertIsNone(session.get_object_user_text(dot, "unrelated"))

    def test_copies_loose_text_dot_under_section_root(self):
        session = _session()
        session.ensure_layer("A-A")
        session.add_text_dot("dot", "A-A", (4.0, 5.0, 0.0))
        session.set_object_layer("dot", "A-A")
        session.add_text_dot("other", "B-B", (1.0, 1.0, 0.0))
        session.ensure_layer("B-B")
        session.set_object_layer("other", "B-B")
        result, _messages = _run(session)
        self.assertTrue(result.ok, result.message)
        dots = [
            object_id
            for object_id in _extract_ids(session)
            if session.is_text_dot(object_id)
        ]
        self.assertEqual(len(dots), 1)
        self.assertEqual(session.text_dot_text(dots[0]), "A-A")
        self.assertEqual(session.object_layer(dots[0]), drawing_keys.LAYER_TEXT)
        self.assertIn("other", session.iter_object_ids())

    def test_checklist_uses_eto_not_rhino_box(self):
        prompts = (WIP / "src" / "loopflow" / "platform" / "rhino" / "prompts.py").read_text(
            encoding="utf-8"
        )
        start = prompts.index("def ask_checklist")
        end = prompts.index("\ndef ask_popup_choice")
        body = prompts[start:end]
        self.assertNotIn("CheckListBox", body)
        self.assertNotIn("GridView", body)
        self.assertIn("forms.CheckBox", body)
        self.assertIn("forms.Scrollable", body)


if __name__ == "__main__":
    unittest.main()
