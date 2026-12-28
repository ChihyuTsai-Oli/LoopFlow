# -*- coding: utf-8 -*-
"""NX-07：Verify 通過才發布；payload 不含 Tag／尺寸；C03 失敗保留 last-good。"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.features.dictionary import schema
from loopflow.features.dictionary.layer_paths import to_full_path
from loopflow.features.dictionary.loader import load_from_table
from loopflow.features.model_data.identity import apply_identity
from loopflow.features.model_data.identity import UUID_V4_RE
from loopflow.features.model_data.verify import compare_apply_usertext
from loopflow.features.model_data.placement import apply_placement
from loopflow.features.model_data.space import (
    SPACE_BOUNDARY_LAYER,
    SPACE_FRAME_DISPLAY_KEY,
    SPACE_ID_KEY,
)
from loopflow.features.registry.handoff import publish_from_session, run_publish_exchange
from loopflow.features.registry.lock import acquire_lock, release_lock
from loopflow.features.registry.validate import validate_payload
from loopflow.foundation import locale as locale_store
from loopflow.foundation.atomic_io import read_json
from loopflow.foundation.paths import CONFIG_DIR_NAME, PRODUCT_DIR_NAME
from loopflow.foundation.usertext import (
    DATA_REVISION_KEY,
    ENGLISH_KEYS,
    LEVEL_ID_KEY,
    OBJECT_ID_KEY,
    REMARKS_KEY,
)
from loopflow.platform.excel import write_table
from loopflow.platform.rhino.memory import MemorySession

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_fixture import bind_project  # noqa: E402

LAYER = "02_Wall_牆面::_Partition_Lightweight.輕隔間"
FULL = to_full_path(LAYER)
SPACE_A = "aaaaaaaa-aaaa-4bbb-8bbb-bbbbbbbbbbbb"
LEVEL_A = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
PROJECT_ID = "大安邸"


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


def _write_dictionary(root: Path) -> None:
    path = root / "LoopFlow_Dictionary.xlsx"
    written = write_table(path, schema.TITLE_ROW, schema.DISPLAY_COLUMNS, [_row()])
    if not written.ok:
        raise AssertionError(written.message)


def _catalog(*rows):
    result = load_from_table(title=schema.TITLE_ROW, headers=list(schema.DISPLAY_COLUMNS), rows=list(rows))
    if not result.ok:
        raise AssertionError(result.message)
    return result.details["catalog"]


def _session(root) -> MemorySession:
    session = MemorySession()
    bind_project(session, root, project_id=PROJECT_ID)
    session.ensure_layer(FULL)
    session.set_layer_user_text(FULL, "lf_type_id", "WL-01")
    return session


def _registry_folder(root) -> Path:
    return Path(root) / CONFIG_DIR_NAME / PRODUCT_DIR_NAME / PROJECT_ID


def _add_space(session):
    session.ensure_layer(SPACE_BOUNDARY_LAYER)
    session.add_object("s1", layer=SPACE_BOUNDARY_LAYER)
    session.set_curve("s1", [[0, 0], [10, 0], [10, 8], [0, 8]], closed=True)
    session.set_object_user_text("s1", SPACE_ID_KEY, SPACE_A)
    session.set_object_user_text("s1", SPACE_FRAME_DISPLAY_KEY, "客廳")
    session.set_object_user_text("s1", LEVEL_ID_KEY, LEVEL_A)


def _add_wall(session):
    session.add_object("wall", layer=FULL)
    session.set_bbox("wall", (2, 2, 0), (3, 3, 270))


def _apply(session, catalog):
    ident = apply_identity(session, catalog=catalog, guarded=False)
    if not ident.ok:
        raise AssertionError(ident.message)
    placed = apply_placement(session, catalog=catalog, guarded=False)
    if not placed.ok:
        raise AssertionError(placed.message)


class SwitchLanguageTests(unittest.TestCase):
    """中文欄名的檔案在英文介面照常檢核、寫入、發布，且欄名統一成英文。"""

    def setUp(self):
        self._prefs = tempfile.TemporaryDirectory()
        self._old = os.environ.get(locale_store.PREFS_ENV)
        os.environ[locale_store.PREFS_ENV] = str(Path(self._prefs.name) / "preferences.json")
        locale_store.write_locale(locale_store.LOCALE_ZH_TW)

    def tearDown(self):
        if self._old is None:
            os.environ.pop(locale_store.PREFS_ENV, None)
        else:
            os.environ[locale_store.PREFS_ENV] = self._old
        self._prefs.cleanup()

    def _model(self, raw, catalog):
        session = _session(raw)
        _add_space(session)
        _add_wall(session)
        _apply(session, catalog)
        session.set_object_user_text("wall", REMARKS_KEY, "人工備註")
        return session

    def _assert_english(self, session, *object_ids):
        for object_id in object_ids:
            leftover = [
                key
                for key in session.object_user_text_keys(object_id)
                if key in ENGLISH_KEYS and ENGLISH_KEYS[key] != key
            ]
            self.assertEqual(leftover, [], object_id)

    def test_verify_and_apply_after_switch(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-locale-") as raw:
            session = self._model(raw, catalog)
            object_id = session.get_object_user_text("wall", OBJECT_ID_KEY)
            locale_store.write_locale(locale_store.LOCALE_EN)
            checked = compare_apply_usertext(session, catalog=catalog)
            self.assertEqual(checked.details["mismatch_object_ids"], ())
            _apply(session, catalog)
            self._assert_english(session, "wall", "s1")
            self.assertEqual(session.get_object_user_text("wall", "_08_Remarks*"), "人工備註")
            self.assertEqual(session.get_object_user_text("s1", "_01_Space Name*"), "客廳")
            self.assertEqual(session.get_object_user_text("wall", "_01_Space Name"), "客廳")
            self.assertEqual(session.get_object_user_text("wall", OBJECT_ID_KEY), object_id)

    def test_publish_after_switch_has_same_registry_content(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-locale-") as raw:
            session = self._model(raw, catalog)
            official = _registry_folder(raw) / "Project_Registry.json"
            first = publish_from_session(session, catalog=catalog, show_message=lambda _m: None)
            self.assertTrue(first.ok, first.message)
            chinese = read_json(official).details["payload"]
            locale_store.write_locale(locale_store.LOCALE_EN)
            second = publish_from_session(session, catalog=catalog, show_message=lambda _m: None)
            self.assertTrue(second.ok, second.message)
            english = read_json(official).details["payload"]
            strip = lambda rows: [
                {k: v for k, v in row.items() if k != "data_revision"} for row in rows
            ]
            self.assertEqual(strip(english["objects"]), strip(chinese["objects"]))
            self.assertEqual(english["spaces"], chinese["spaces"])
            self._assert_english(session, "wall")


class PublishHandoffTests(unittest.TestCase):
    def test_published_identity_map_restores_copied_uuid_and_preserves_tag_source(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-identity-map-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            session.add_object("other", layer=FULL)
            session.set_bbox("other", (4, 2, 0), (5, 3, 270))
            _apply(session, catalog)
            wall_b = session.get_object_user_text("wall", OBJECT_ID_KEY)
            other_b = session.get_object_user_text("other", OBJECT_ID_KEY)
            published = publish_from_session(session, catalog=catalog, show_message=lambda _msg: None)
            self.assertTrue(published.ok, published.message)
            official = _registry_folder(raw) / "Project_Registry.json"
            payload = read_json(official).details["payload"]
            self.assertEqual(payload["extension"]["identity_map_v1"]["pairs"], {"wall": wall_b, "other": other_b})

            session.set_object_user_text("wall", OBJECT_ID_KEY, other_b)
            checked = compare_apply_usertext(session, catalog=catalog)
            self.assertIn("wall", checked.details["mismatch_object_ids"])
            refused = publish_from_session(session, catalog=catalog, show_message=lambda _msg: None)
            self.assertEqual(refused.blocking, ("verify_not_passed",))
            self.assertEqual(read_json(official).details["payload"]["registry_revision"], 1)
            repaired = apply_identity(session, catalog=catalog, guarded=False)
            self.assertTrue(repaired.ok, repaired.message)
            self.assertEqual(session.get_object_user_text("wall", OBJECT_ID_KEY), wall_b)
            self.assertEqual(session.get_object_user_text("other", OBJECT_ID_KEY), other_b)
            self.assertEqual(repaired.details["id_mappings"][0]["new_id"], wall_b)
            self.assertTrue(publish_from_session(session, catalog=catalog, show_message=lambda _msg: None).ok)
            revised = read_json(official).details["payload"]
            self.assertEqual(revised["registry_revision"], 2)
            self.assertEqual(revised["extension"]["identity_map_v1"]["pairs"]["wall"], wall_b)

    def test_new_copy_gets_new_uuid_but_retired_source_blocks(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-identity-map-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _apply(session, catalog)
            old_b = session.get_object_user_text("wall", OBJECT_ID_KEY)
            self.assertTrue(publish_from_session(session, catalog=catalog, show_message=lambda _msg: None).ok)
            session.add_object("copy", layer=FULL)
            session.set_object_user_text("copy", OBJECT_ID_KEY, old_b)
            fixed = apply_identity(session, catalog=catalog, guarded=False)
            self.assertTrue(fixed.ok, fixed.message)
            copy_b = session.get_object_user_text("copy", OBJECT_ID_KEY)
            self.assertTrue(UUID_V4_RE.fullmatch(copy_b))
            self.assertNotEqual(copy_b, old_b)
            session.delete_object("wall")
            session.add_object("replacement", layer=FULL)
            session.set_object_user_text("replacement", OBJECT_ID_KEY, old_b)
            session.set_bbox("replacement", (2, 2, 0), (3, 3, 270))
            session.set_bbox("copy", (4, 2, 0), (5, 3, 270))
            session.add_object("new", layer=FULL)
            session.set_bbox("new", (5, 2, 0), (6, 3, 270))
            blocked = apply_identity(session, catalog=catalog, guarded=False)
            self.assertEqual(blocked.details["conflict_ids"], ("replacement",))
            self.assertIn("new", blocked.details["applied"])
            self.assertTrue(session.get_object_user_text("new", OBJECT_ID_KEY))
            self.assertEqual(session.get_object_user_text("replacement", OBJECT_ID_KEY), old_b)

            checked = compare_apply_usertext(session, catalog=catalog)
            self.assertIn("replacement", checked.details["conflict_ids"])
            self.assertFalse(publish_from_session(session, catalog=catalog, show_message=lambda _: None).ok)
            repaired = apply_identity(session, catalog=catalog, confirm_conflicts=lambda rows: True)
            self.assertFalse(repaired.details["conflict_ids"])
            self.assertNotEqual(session.get_object_user_text("replacement", OBJECT_ID_KEY), old_b)
            self.assertTrue(apply_placement(session, catalog=catalog).ok)
            published = publish_from_session(session, catalog=catalog, show_message=lambda _: None,
                                             confirm_changes=lambda _: True)
            self.assertTrue(published.ok, published.message)

    def test_invalid_published_map_blocks_repair_and_registry_validation(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-identity-map-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _apply(session, catalog)
            self.assertTrue(publish_from_session(session, catalog=catalog, show_message=lambda _msg: None).ok)
            official = _registry_folder(raw) / "Project_Registry.json"
            payload = read_json(official).details["payload"]
            payload["extension"]["identity_map_v1"]["pairs"]["wall"] = "not-a-uuid"
            self.assertEqual(validate_payload(payload).blocking, ("invalid_identity_map",))
            official.write_text(json.dumps(payload), encoding="utf-8")
            before = session.get_object_user_text("wall", OBJECT_ID_KEY)
            refused = apply_identity(session, catalog=catalog, guarded=False)
            self.assertEqual(refused.blocking, ("invalid_identity_map",))
            self.assertEqual(session.get_object_user_text("wall", OBJECT_ID_KEY), before)

    def test_moved_space_overlap_stops_verify_and_publish(self):
        from loopflow.features.model_data.verify import verify_model_data

        with tempfile.TemporaryDirectory() as raw:
            session = _session(raw)
            catalog = _catalog(_row())
            _add_space(session)
            _add_wall(session)
            _apply(session, catalog)
            session.add_object("s2", layer=SPACE_BOUNDARY_LAYER)
            session.set_object_user_text("s2", SPACE_ID_KEY, "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")
            session.set_object_user_text("s2", LEVEL_ID_KEY, LEVEL_A)
            session.set_object_user_text("s2", SPACE_FRAME_DISPLAY_KEY, "餐廳")
            session.set_curve("s2", [(10, 0), (12, 0), (12, 8), (10, 8)], closed=True)
            self.assertTrue(compare_apply_usertext(session, catalog=catalog).ok)
            session.set_curve("s2", [(9, 0), (12, 0), (12, 8), (9, 8)], closed=True)
            for check in (verify_model_data, publish_from_session):
                result = check(session, catalog=catalog, show_message=lambda _: None)
                self.assertEqual(result.blocking, ("space_overlap",))
                self.assertIn("客廳", result.message)
                self.assertIn("餐廳", result.message)
            self.assertFalse((_registry_folder(raw) / "Project_Registry.json").exists())

    def test_before_verify_cannot_publish(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx07-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            result = publish_from_session(
                session,
                catalog=_catalog(_row()),
                show_message=lambda _msg: None,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("verify_not_passed",))
            self.assertIn("尚未通過檢核，不能發布。", result.message)
            self.assertIn("檢核發現", result.message)
            self.assertIn("UUID", result.message)
            self.assertIn("Nexus 5 寫入模型 Metadata", result.message)
            self.assertTrue(session.get_view_state("wall").selected)
            self.assertEqual(list(_registry_folder(raw).glob("Project_Registry.json")), [])

    def test_partial_selection_cannot_publish(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx07-") as raw:
            session = _session(raw)
            _add_wall(session)
            result = publish_from_session(
                session,
                catalog=_catalog(_row()),
                selected_only=True,
                show_message=lambda _msg: None,
            )
            self.assertEqual(result.blocking, ("partial_scan_cannot_publish",))

    def test_after_verify_writes_registry_without_tag_or_quantity(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx07-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _write_dictionary(Path(raw))
            _apply(session, catalog)
            popups = []
            result = run_publish_exchange(session, show_message=popups.append)
            self.assertTrue(result.ok, result.message)
            self.assertEqual(result.command_id, "LF_Publish_Exchange")
            self.assertTrue(result.details["publish_ready"])
            self.assertTrue(popups)
            official = _registry_folder(raw) / "Project_Registry.json"
            last_good = _registry_folder(raw) / "Project_Registry.last-good.json"
            self.assertTrue(official.exists())
            self.assertTrue(last_good.exists())
            payload = read_json(official).details["payload"]
            self.assertEqual(payload["schema_id"], "loopflow.registry")
            self.assertEqual(payload["registry_revision"], 1)
            self.assertNotIn("Tag_Links", payload)
            self.assertEqual(len(payload["objects"]), 1)
            obj = payload["objects"][0]
            self.assertEqual(obj["object_id"], session.get_object_user_text("wall", OBJECT_ID_KEY))
            self.assertEqual(obj["type_id"], "WL-01")
            self.assertEqual(obj["type_display_name"], "輕隔間牆")
            self.assertEqual(obj["space_display"], "客廳")
            self.assertNotIn("quantity", obj)
            self.assertNotIn("dimension_w", obj)
            self.assertNotIn("local_frame", obj)
            space_ids = [item["space_id"] for item in payload["spaces"]]
            self.assertIn("EXT", space_ids)
            self.assertIn(SPACE_A, space_ids)
            self.assertEqual(session.get_object_user_text("wall", DATA_REVISION_KEY), "1")

    def test_c03_lock_failure_keeps_last_good(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx07-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _apply(session, catalog)
            first = publish_from_session(
                session,
                catalog=catalog,
                show_message=lambda _msg: None,
            )
            self.assertTrue(first.ok, first.message)
            folder = _registry_folder(raw)
            official = folder / "Project_Registry.json"
            last_good = folder / "Project_Registry.last-good.json"
            before = official.read_bytes()
            good = last_good.read_bytes()
            held = acquire_lock(folder / "Project_Registry.lock", pid=4242, host="test-host", pid_alive=lambda pid: True)
            self.assertTrue(held.ok, held.message)
            try:
                second = publish_from_session(
                    session,
                    catalog=catalog,
                    show_message=lambda _msg: None,
                )
                self.assertFalse(second.ok)
                self.assertEqual(second.blocking, ("registry_locked",))
                self.assertEqual(second.stage, "acquire_registry_lock")
                self.assertEqual(official.read_bytes(), before)
                self.assertEqual(last_good.read_bytes(), good)
            finally:
                release_lock(folder / "Project_Registry.lock", pid=4242, host="test-host")

    def test_publish_after_another_publish_since_verify_keeps_first_identity(self):
        """fc-22：B 檢核後、取得鎖前 A 先發布；B 必須停止，A 的身分紀錄不可消失。"""
        from unittest import mock

        from loopflow.features.registry import handoff as handoff_module

        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx22-") as raw:
            session_a = _session(raw)
            _add_space(session_a)
            _add_wall(session_a)
            _apply(session_a, catalog)
            uuid_a = session_a.get_object_user_text("wall", OBJECT_ID_KEY)

            session_b = _session(raw)
            _add_space(session_b)
            session_b.add_object("wall_b", layer=FULL)
            session_b.set_bbox("wall_b", (6, 2, 0), (7, 3, 270))
            _apply(session_b, catalog)

            real_publish = handoff_module.publish_registry
            fired = []

            def _a_publishes_first(*args, **kwargs):
                if not fired:
                    fired.append(1)
                    first = publish_from_session(session_a, catalog=catalog, show_message=lambda _msg: None)
                    self.assertTrue(first.ok, first.message)
                return real_publish(*args, **kwargs)

            with mock.patch.object(handoff_module, "publish_registry", side_effect=_a_publishes_first):
                result = publish_from_session(session_b, catalog=catalog, show_message=lambda _msg: None)
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_changed_since_verify",))
            self.assertIn("Nexus", result.message)
            payload = read_json(_registry_folder(raw) / "Project_Registry.json").details["payload"]
            self.assertEqual(payload["registry_revision"], 1)
            self.assertIn(uuid_a, payload["extension"]["identity_map_v1"]["used_uuids"])
            self.assertIn(uuid_a, payload["extension"]["identity_map_v1"]["pairs"].values())

    def _published_then(self, raw, *, rename=None, lose=False):
        """先以原專案名稱發布一次，再模擬更名或遺失。"""
        catalog = _catalog(_row())
        session = _session(raw)
        _add_space(session)
        _add_wall(session)
        _apply(session, catalog)
        self.assertTrue(publish_from_session(session, catalog=catalog, show_message=lambda _msg: None).ok)
        if lose:
            import shutil

            shutil.rmtree(str(_registry_folder(raw)))
        if rename:
            from project_fixture import write_project_config

            write_project_config(Path(raw), project_id=rename)
        return session, catalog

    def test_lost_registry_stops_nexus5_and_publish_with_restore_hint(self):
        """fc-16：物件已有發布版次、找不到正式檔且沒有對得上的紀錄 → 提示復原，不從版次 1 重來。"""
        with tempfile.TemporaryDirectory(prefix="loopflow-nx16-") as raw:
            session, catalog = self._published_then(raw, lose=True)
            before = session.get_object_user_text("wall", DATA_REVISION_KEY)
            applied = apply_identity(session, catalog=catalog, guarded=False, choose_registry_action=lambda info: "new")
            self.assertFalse(applied.ok)
            self.assertEqual(applied.blocking, ("registry_missing",))
            self.assertIn("last-good", applied.message)
            self.assertEqual(session.get_object_user_text("wall", DATA_REVISION_KEY), before)
            published = publish_from_session(session, catalog=catalog, show_message=lambda _msg: None)
            self.assertFalse(published.ok)
            self.assertEqual(published.blocking, ("registry_missing",))

    def test_renamed_project_offers_reuse_or_new(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx16-") as raw:
            session, catalog = self._published_then(raw, rename="新名")
            published = publish_from_session(session, catalog=catalog, show_message=lambda _msg: None)
            self.assertFalse(published.ok)
            self.assertEqual(published.blocking, ("registry_renamed",))
            self.assertIn("Nexus 選單 5", published.message)
            self.assertIn(PROJECT_ID, published.message)
            cancelled = apply_identity(session, catalog=catalog, guarded=False, choose_registry_action=lambda info: None)
            self.assertEqual(cancelled.status, "cancelled")
            seen = []
            reused = apply_identity(
                session,
                catalog=catalog,
                guarded=False,
                choose_registry_action=lambda info: seen.append(info) or "reuse",
            )
            self.assertTrue(reused.ok, reused.message)
            self.assertEqual(seen[0]["old_project_id"], PROJECT_ID)
            new_official = Path(raw) / CONFIG_DIR_NAME / PRODUCT_DIR_NAME / "新名" / "Project_Registry.json"
            payload = read_json(new_official).details["payload"]
            self.assertEqual((payload["project_id"], payload["registry_revision"]), ("新名", 1))
            self.assertTrue((_registry_folder(raw) / "Project_Registry.json").exists())
            self.assertEqual(session.get_object_user_text("wall", DATA_REVISION_KEY), "1")
            again = publish_from_session(session, catalog=catalog, show_message=lambda _msg: None)
            self.assertTrue(again.ok, again.message)
            self.assertEqual(read_json(new_official).details["payload"]["registry_revision"], 2)

    def test_renamed_project_can_start_as_new(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-nx16-") as raw:
            session, catalog = self._published_then(raw, rename="新名")
            fresh = apply_identity(session, catalog=catalog, guarded=False, choose_registry_action=lambda info: "new")
            self.assertTrue(fresh.ok, fresh.message)
            self.assertEqual(session.get_object_user_text("wall", DATA_REVISION_KEY), "0")
            result = publish_from_session(session, catalog=catalog, show_message=lambda _msg: None)
            self.assertTrue(result.ok, result.message)
            new_official = Path(raw) / CONFIG_DIR_NAME / PRODUCT_DIR_NAME / "新名" / "Project_Registry.json"
            self.assertEqual(read_json(new_official).details["payload"]["registry_revision"], 1)

    def test_drawing_only_file_publishing_twice_keeps_registry_counts(self):
        """fc-02：純出圖檔連續發布兩次，正式檔與備份的件數都不變。"""
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx02-") as raw:
            model = _session(raw)
            _add_space(model)
            _add_wall(model)
            _apply(model, catalog)
            self.assertTrue(publish_from_session(model, catalog=catalog, show_message=lambda _msg: None).ok)
            folder = _registry_folder(raw)
            official = (folder / "Project_Registry.json").read_bytes()
            good = (folder / "Project_Registry.last-good.json").read_bytes()
            drawing = _session(raw)
            for _ in range(2):
                result = publish_from_session(drawing, catalog=catalog, show_message=lambda _msg: None)
                self.assertFalse(result.ok)
                self.assertEqual(result.blocking, ("objects_emptied",))
            self.assertEqual((folder / "Project_Registry.json").read_bytes(), official)
            self.assertEqual((folder / "Project_Registry.last-good.json").read_bytes(), good)

    def test_main_model_save_as_continues_publishing(self):
        """fc-03：主模型另存新檔後，確認即可接續發布；版次與身分對照延續。"""
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx03-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _apply(session, catalog)
            self.assertTrue(publish_from_session(session, catalog=catalog, show_message=lambda _msg: None).ok)
            wall_uuid = session.get_object_user_text("wall", OBJECT_ID_KEY)
            session.set_document_path(str(Path(raw) / "project_v2.3dm"))
            asked = []
            result = publish_from_session(
                session,
                catalog=catalog,
                show_message=lambda _msg: None,
                confirm_changes=lambda summary: asked.append(summary["kind"]) or True,
            )
            self.assertTrue(result.ok, result.message)
            self.assertEqual(asked, ["source_renamed"])
            payload = read_json(_registry_folder(raw) / "Project_Registry.json").details["payload"]
            self.assertEqual(payload["registry_revision"], 2)
            self.assertEqual(payload["extension"]["publish_source_v1"], {"filename": "project_v2.3dm"})
            self.assertEqual(payload["extension"]["identity_map_v1"]["pairs"], {"wall": wall_uuid})

    def test_identity_map_is_rebuilt_from_registry_read_under_lock(self):
        """取得鎖後才讀身分對照：pending 內容沿用鎖內讀到的歷史 UUID。"""
        from unittest import mock

        from loopflow.features.registry import handoff as handoff_module

        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx22-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _apply(session, catalog)
            self.assertTrue(publish_from_session(session, catalog=catalog, show_message=lambda _msg: None).ok)
            official = _registry_folder(raw) / "Project_Registry.json"
            retired = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"
            real_publish = handoff_module.publish_registry

            def _history_changes_before_lock(*args, **kwargs):
                data = read_json(official).details["payload"]
                data["extension"]["identity_map_v1"]["used_uuids"].append(retired)
                official.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                return real_publish(*args, **kwargs)

            with mock.patch.object(handoff_module, "publish_registry", side_effect=_history_changes_before_lock):
                second = publish_from_session(session, catalog=catalog, show_message=lambda _msg: None)
            self.assertTrue(second.ok, second.message)
            payload = read_json(official).details["payload"]
            self.assertEqual(payload["registry_revision"], 2)
            self.assertIn(retired, payload["extension"]["identity_map_v1"]["used_uuids"])
            self.assertEqual(
                payload["extension"]["identity_map_v1"]["pairs"],
                {"wall": session.get_object_user_text("wall", OBJECT_ID_KEY)},
            )

    def test_old_lock_from_other_computer_is_released_only_after_confirmation(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx07-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _apply(session, catalog)
            folder = _registry_folder(raw)
            folder.mkdir(parents=True)
            lock = folder / "Project_Registry.lock"
            old = datetime.now(timezone.utc) - timedelta(seconds=300)
            held = acquire_lock(lock, pid=4242, host="other-pc-for-test", now=old, pid_alive=lambda pid: True)
            self.assertTrue(held.ok, held.message)
            declined = publish_from_session(
                session,
                catalog=catalog,
                show_message=lambda _msg: None,
                confirm_foreign_lock=lambda owner: False,
            )
            self.assertFalse(declined.ok)
            self.assertEqual(declined.blocking, ("registry_locked_foreign",))
            self.assertTrue(lock.exists())
            asked = []
            accepted = publish_from_session(
                session,
                catalog=catalog,
                show_message=lambda _msg: None,
                confirm_foreign_lock=lambda owner: asked.append(owner["host"]) or True,
            )
            self.assertTrue(accepted.ok, accepted.message)
            self.assertEqual(asked, ["other-pc-for-test"])
            self.assertFalse(lock.exists())

    def test_structure_object_is_not_in_registry_objects(self):
        catalog = _catalog(_row())
        with tempfile.TemporaryDirectory(prefix="loopflow-nx07-") as raw:
            session = _session(raw)
            _add_space(session)
            _add_wall(session)
            _write_dictionary(Path(raw))
            _apply(session, catalog)
            structure = to_full_path("00_STR_結構::Beam.樑")
            session.ensure_layer(structure)
            session.add_object("beam", layer=structure)
            session.set_bbox("beam", (4, 4, 0), (5, 5, 10))
            session.set_object_user_text(
                "beam",
                OBJECT_ID_KEY,
                "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            )
            result = run_publish_exchange(session, show_message=lambda _msg: None)
            self.assertTrue(result.ok, result.message)
            payload = read_json(_registry_folder(raw) / "Project_Registry.json").details["payload"]
            self.assertEqual(len(payload["objects"]), 1)
            self.assertEqual(
                payload["objects"][0]["object_id"],
                session.get_object_user_text("wall", OBJECT_ID_KEY),
            )


if __name__ == "__main__":
    unittest.main()
