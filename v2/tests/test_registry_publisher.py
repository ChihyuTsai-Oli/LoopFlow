# -*- coding: utf-8 -*-
"""C03 Registry 安全發布：lock、pending、validate、atomic replace、last-good。"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
CONTRACT = WIP / "fixtures" / "contract" / "registry"
SCHEMA = WIP / "fixtures" / "schema" / "registry.json"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.features.registry import schema
from loopflow.features.registry.lock import acquire_lock, release_lock
from loopflow.features.registry import lock as lock_module
from loopflow.features.registry.publisher import publish_registry
from loopflow.features.registry.validate import validate_payload
from loopflow.features.infuser.reader import load_published_registry
from loopflow.foundation.atomic_io import read_json
from loopflow.foundation.paths import CONFIG_DIR_NAME, PRODUCT_DIR_NAME

PROJECT_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"


def _min_payload(**overrides):
    body = {
        "schema_id": "loopflow.registry",
        "schema_version": 1,
        "project_id": PROJECT_ID,
        "registry_revision": 1,
        "published_at": "2026-08-14T00:00:00Z",
        "model_unit": "Centimeters",
        "types": [],
        "spaces": [{"space_id": "EXT", "level_id": None, "space_display": "EXT"}],
        "objects": [],
        "extension": {},
    }
    body.update(overrides)
    return body


def _paths(root: Path):
    """Registry 落在 .3dm 同層的 `_LoopFlow_Config/loopflow/<專案名稱>/`。"""
    folder = root / CONFIG_DIR_NAME / PRODUCT_DIR_NAME / PROJECT_ID
    return {
        "root": root,
        "document_path": str(root / "model.3dm"),
        "folder": folder,
        "registry": folder / "Project_Registry.json",
        "lock": folder / "Project_Registry.lock",
        "pending": folder / "Project_Registry.pending.json",
        "last_good": folder / "Project_Registry.last-good.json",
    }


def _publish(info, payload=None, **kwargs):
    kwargs.setdefault("document_path", info["document_path"])
    return publish_registry(payload if payload is not None else _min_payload(), **kwargs)


class SchemaAndValidateTests(unittest.TestCase):
    def test_schema_matches_fixture(self):
        spec = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema.SCHEMA_ID, spec["schema_id"])
        self.assertEqual(schema.SCHEMA_VERSION, spec["schema_version"])
        self.assertEqual(list(schema.REQUIRED_ROOT), spec["required_root"])
        self.assertEqual(list(schema.TYPE_KEYS), spec["type_keys"])
        self.assertEqual(list(schema.SPACE_KEYS), spec["space_keys"])
        self.assertEqual(list(schema.OBJECT_KEYS), spec["object_keys"])
        self.assertEqual(schema.RESERVED_SPACE_ID, spec["reserved_space_id"])

    def test_contract_cases(self):
        cases = json.loads((CONTRACT / "cases.json").read_text(encoding="utf-8"))["cases"]
        for case in cases:
            result = validate_payload(case["payload"])
            if case["expect"] == "pass":
                self.assertTrue(result.ok, case["id"] + ": " + result.message)
            else:
                self.assertFalse(result.ok, case["id"])
                self.assertEqual(result.status, "blocked", case["id"])

    def test_forbidden_dimension_fields_block(self):
        payload = _min_payload()
        payload["types"] = [
            {
                "type_id": "EX-01",
                "type_category": "EX",
                "type_sequence": "01",
                "type_display_name": "樑",
                "layer_path": "00_STR_結構::Beam.樑",
                "estimation_unit": "樘",
                "measurement_rule": "COUNT",
                "elevation_basis": "BH",
                "construction_default": "Existing",
                "remarks_default": None,
            }
        ]
        payload["objects"] = [
            {
                "object_id": "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb",
                "type_id": "EX-01",
                "type_category": "EX",
                "type_sequence": "01",
                "type_display_name": "樑",
                "construction_status": "Existing",
                "space_id": "EXT",
                "space_display": "EXT",
                "elevation_basis": "BH",
                "elevation_value": 0,
                "elevation_display": "BH 0",
                "remarks": None,
                "data_revision": 1,
                "quantity": 1,
            }
        ]
        result = validate_payload(payload)
        self.assertFalse(result.ok)
        self.assertEqual(result.blocking, ("forbidden_object_field",))


SPACE_A = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
OBJECT_A = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"


def _type_row():
    return {
        "type_id": "WL-01",
        "type_category": "WL",
        "type_sequence": "01",
        "type_display_name": "輕隔間",
        "layer_path": "02_Wall_牆面::_Partition.輕隔間",
        "estimation_unit": "cm",
        "measurement_rule": "LEN_W",
        "elevation_basis": "BH",
        "construction_default": "New",
        "remarks_default": None,
    }


def _object_row(**overrides):
    row = {
        "object_id": OBJECT_A,
        "type_id": "WL-01",
        "type_category": "WL",
        "type_sequence": "01",
        "type_display_name": "輕隔間",
        "construction_status": "New",
        "space_id": "EXT",
        "space_display": "EXT",
        "elevation_basis": "BH",
        "elevation_value": 0,
        "elevation_display": "BH 0",
        "remarks": None,
        "data_revision": 1,
    }
    row.update(overrides)
    return row


class SharedValidationTests(unittest.TestCase):
    """fc-05：讀取、發布、備份共用同一套驗證。"""

    def _seed(self, info, official, last_good=None):
        info["folder"].mkdir(parents=True, exist_ok=True)
        info["registry"].write_text(json.dumps(official, ensure_ascii=False), encoding="utf-8")
        if last_good is not None:
            info["last_good"].write_text(json.dumps(last_good, ensure_ascii=False), encoding="utf-8")
        return info["registry"].read_bytes(), (info["last_good"].read_bytes() if last_good is not None else None)

    def _assert_publish_blocked(self, official, reason):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            before, good = self._seed(info, official, _min_payload(registry_revision=1))
            result = _publish(info)
            self.assertFalse(result.ok)
            self.assertEqual(result.stage, "validate_registry")
            self.assertIn(reason, result.blocking)
            self.assertEqual(result.message.count("請"), 1)
            self.assertTrue(result.details["diagnostic"])
            self.assertIn("last-good", result.message)
            self.assertEqual(info["registry"].read_bytes(), before)
            self.assertEqual(info["last_good"].read_bytes(), good)
            self.assertFalse(info["pending"].exists())
            self.assertFalse(info["lock"].exists())

    def test_unknown_format_official_is_not_overwritten_or_backed_up(self):
        self._assert_publish_blocked(_min_payload(schema_version=999, registry_revision=2), "unknown_schema_version")

    def test_duplicate_space_official_blocks_publish(self):
        spaces = [
            {"space_id": "EXT", "level_id": None, "space_display": "EXT"},
            {"space_id": SPACE_A, "level_id": None, "space_display": "客廳"},
            {"space_id": SPACE_A, "level_id": None, "space_display": "客廳"},
        ]
        self._assert_publish_blocked(_min_payload(spaces=spaces, registry_revision=2), "duplicate_space_id")

    def test_wrong_field_type_official_blocks_publish(self):
        payload = _min_payload(
            registry_revision=2,
            types=[_type_row()],
            objects=[_object_row(elevation_value="高")],
        )
        self._assert_publish_blocked(payload, "invalid_field_type")

    def test_validator_field_types(self):
        good = _min_payload(types=[_type_row()], objects=[_object_row()])
        self.assertTrue(validate_payload(good).ok, validate_payload(good).message)
        cases = (
            _min_payload(types=[_type_row()], objects=[_object_row(data_revision="1")]),
            _min_payload(types=[_type_row()], objects=[_object_row(remarks=5)]),
            _min_payload(types=[_type_row()], objects=[_object_row(elevation_value=True)]),
            _min_payload(types=[dict(_type_row(), type_display_name=["x"])]),
            _min_payload(spaces=[{"space_id": "EXT", "level_id": None, "space_display": "EXT"},
                                 {"space_id": SPACE_A, "level_id": 3, "space_display": "客廳"}]),
            _min_payload(model_unit=12),
            _min_payload(published_at=20261221),
        )
        for payload in cases:
            result = validate_payload(payload)
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("invalid_field_type",), result.message)

    def test_reader_blocks_other_project(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._seed(info, _min_payload(project_id="別的專案"))
            result = load_published_registry(PROJECT_ID, document_path=info["document_path"])
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("project_id_mismatch",))

    def test_reader_blocks_last_good_of_other_project(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            info["last_good"].write_text(json.dumps(_min_payload(project_id="別的專案")), encoding="utf-8")
            result = load_published_registry(PROJECT_ID, document_path=info["document_path"])
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("project_id_mismatch",))


def _uuids(count):
    import uuid

    return [str(uuid.uuid4()) for _ in range(count)]


def _payload_with(ids):
    return _min_payload(types=[_type_row()], objects=[_object_row(object_id=item) for item in ids])


class ObjectChangeTests(unittest.TestCase):
    """fc-02：清空停止、原有 UUID 消失 50% 以上要確認、其他顯示件數。"""

    def _rev_and_count(self, path):
        data = read_json(path).details["payload"]
        return data["registry_revision"], len(data["objects"])

    def test_zero_objects_after_objects_stops_and_keeps_files(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self.assertTrue(_publish(info, _payload_with(_uuids(3))).ok)
            official = info["registry"].read_bytes()
            good = info["last_good"].read_bytes()
            for _ in range(2):
                result = _publish(info, _payload_with([]))
                self.assertFalse(result.ok)
                self.assertEqual(result.blocking, ("objects_emptied",))
                self.assertIn("model.3dm", result.message)
            self.assertEqual(info["registry"].read_bytes(), official)
            self.assertEqual(info["last_good"].read_bytes(), good)
            self.assertEqual(self._rev_and_count(info["registry"]), (1, 3))
            self.assertFalse(info["lock"].exists())
            self.assertFalse(info["pending"].exists())

    def test_replacing_most_objects_needs_confirmation(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            old = _uuids(1000)
            self.assertTrue(_publish(info, _payload_with(old)).ok)
            new = old[:200] + _uuids(800)
            official = info["registry"].read_bytes()
            asked = []
            declined = _publish(info, _payload_with(new), confirm_changes=lambda summary: asked.append(summary) or False)
            self.assertFalse(declined.ok)
            self.assertEqual(declined.status, "cancelled")
            self.assertEqual(info["registry"].read_bytes(), official)
            self.assertEqual(len(asked), 1)
            self.assertEqual(
                (asked[0]["added"], asked[0]["kept"], asked[0]["removed"], asked[0]["previous"]),
                (800, 200, 800, 1000),
            )
            self.assertEqual(asked[0]["source"], "model.3dm")
            no_callback = _publish(info, _payload_with(new))
            self.assertFalse(no_callback.ok)
            self.assertEqual(no_callback.blocking, ("mass_removal_needs_confirmation",))
            self.assertEqual(info["registry"].read_bytes(), official)
            accepted = _publish(info, _payload_with(new), confirm_changes=lambda summary: True)
            self.assertTrue(accepted.ok, accepted.message)
            self.assertEqual(self._rev_and_count(info["registry"]), (2, 1000))
            self.assertEqual(self._rev_and_count(info["last_good"]), (1, 1000))

    def test_revision_change_during_confirmation_stops(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self.assertTrue(_publish(info, _payload_with(_uuids(4))).ok)

            def _someone_publishes(_summary):
                self.assertTrue(_publish(info, _payload_with(_uuids(4)), confirm_changes=lambda s: True).ok)
                return True

            result = _publish(info, _payload_with(_uuids(4)), confirm_changes=_someone_publishes)
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_changed_since_confirm",))
            self.assertEqual(self._rev_and_count(info["registry"])[0], 2)

    def test_small_change_reports_counts(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            old = _uuids(4)
            self.assertTrue(_publish(info, _payload_with(old)).ok)
            asked = []
            result = _publish(
                info,
                _payload_with(old[:3] + _uuids(2)),
                confirm_changes=lambda summary: asked.append(summary) or True,
            )
            self.assertTrue(result.ok, result.message)
            self.assertEqual(asked, [])
            changes = result.details["changes"]
            self.assertEqual((changes["added"], changes["kept"], changes["removed"]), (2, 3, 1))
            self.assertIn("model.3dm", result.message)

    def test_first_publish_has_no_removed_objects(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            result = _publish(info, _payload_with(_uuids(2)))
            self.assertTrue(result.ok, result.message)
            self.assertEqual(result.details["changes"]["added"], 2)


class PublishSourceTests(unittest.TestCase):
    """fc-03：發布來源記在 extension；來源改變且原有 UUID 消失 50% 以上就停止。"""

    @staticmethod
    def _source(path):
        return read_json(path).details["payload"]["extension"].get("publish_source_v1")

    def _doc(self, info, name):
        return str(info["root"] / name)

    def test_first_publish_records_source_filename(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self.assertTrue(_publish(info, _payload_with(_uuids(2))).ok)
            self.assertEqual(self._source(info["registry"]), {"filename": "model.3dm"})

    def test_other_3d_file_in_same_folder_cannot_silently_overwrite(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            ids_a = _uuids(5)
            self.assertTrue(_publish(info, _payload_with(ids_a), document_path=self._doc(info, "A.3dm")).ok)
            before = info["registry"].read_bytes()
            asked = []
            result = _publish(
                info,
                _payload_with(_uuids(5)),
                document_path=self._doc(info, "B.3dm"),
                confirm_changes=lambda summary: asked.append(summary) or True,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("publish_source_changed",))
            self.assertEqual(asked, [])
            self.assertIn("A.3dm", result.message)
            self.assertIn("B.3dm", result.message)
            self.assertIn(ids_a[0], result.message)
            self.assertEqual(sorted(result.details["changes"]["removed_ids"]), sorted(ids_a))
            self.assertEqual(info["registry"].read_bytes(), before)
            again = _publish(info, _payload_with(ids_a), document_path=self._doc(info, "A.3dm"))
            self.assertTrue(again.ok, again.message)

    def test_save_as_main_model_continues_after_confirmation(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            ids = _uuids(4)
            self.assertTrue(_publish(info, _payload_with(ids), document_path=self._doc(info, "A.3dm")).ok)
            before = info["registry"].read_bytes()
            new_doc = self._doc(info, "A_v2.3dm")
            no_callback = _publish(info, _payload_with(ids), document_path=new_doc)
            self.assertFalse(no_callback.ok)
            self.assertEqual(no_callback.blocking, ("publish_source_needs_confirmation",))
            declined = _publish(info, _payload_with(ids), document_path=new_doc, confirm_changes=lambda s: False)
            self.assertEqual(declined.status, "cancelled")
            self.assertEqual(info["registry"].read_bytes(), before)
            asked = []
            accepted = _publish(
                info,
                _payload_with(ids),
                document_path=new_doc,
                confirm_changes=lambda summary: asked.append(summary) or True,
            )
            self.assertTrue(accepted.ok, accepted.message)
            self.assertEqual(asked[0]["kind"], "source_renamed")
            self.assertEqual((asked[0]["previous_source"], asked[0]["source"]), ("A.3dm", "A_v2.3dm"))
            data = read_json(info["registry"]).details["payload"]
            self.assertEqual(data["registry_revision"], 2)
            self.assertEqual(data["extension"]["publish_source_v1"], {"filename": "A_v2.3dm"})
            follow = _publish(info, _payload_with(ids), document_path=new_doc)
            self.assertTrue(follow.ok, follow.message)

    def test_registry_without_source_record_uses_object_match(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            ids = _uuids(4)
            info["folder"].mkdir(parents=True)
            info["registry"].write_text(json.dumps(_payload_with(ids)), encoding="utf-8")
            same = _publish(info, _payload_with(ids), document_path=self._doc(info, "A.3dm"),
                            confirm_changes=lambda s: self.fail("物件相符不應詢問"))
            self.assertTrue(same.ok, same.message)
            self.assertEqual(self._source(info["registry"]), {"filename": "A.3dm"})

    def test_unrecorded_source_with_most_objects_missing_asks_and_can_continue(self):
        """2026-12-21 使用者決定：沒有來源紀錄且一半以上物件對不上時，列出後詢問，可選擇繼續。"""
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            ids = _uuids(4)
            info["folder"].mkdir(parents=True)
            info["registry"].write_text(json.dumps(_payload_with(ids)), encoding="utf-8")
            before = info["registry"].read_bytes()
            new_ids = _uuids(4)
            doc = self._doc(info, "B.3dm")
            no_callback = _publish(info, _payload_with(new_ids), document_path=doc)
            self.assertFalse(no_callback.ok)
            self.assertEqual(no_callback.blocking, ("publish_source_needs_confirmation",))
            self.assertIn(ids[0], no_callback.message)
            declined = _publish(info, _payload_with(new_ids), document_path=doc, confirm_changes=lambda s: False)
            self.assertEqual(declined.status, "cancelled")
            self.assertEqual(info["registry"].read_bytes(), before)
            asked = []
            accepted = _publish(info, _payload_with(new_ids), document_path=doc,
                                confirm_changes=lambda s: asked.append(s) or True)
            self.assertTrue(accepted.ok, accepted.message)
            self.assertEqual([item["kind"] for item in asked], ["source_unrecorded"])
            self.assertEqual(sorted(asked[0]["removed_ids"]), sorted(ids))
            self.assertEqual(self._source(info["registry"]), {"filename": "B.3dm"})
            self.assertEqual(read_json(info["registry"]).details["payload"]["registry_revision"], 2)

    def test_invalid_source_record_is_blocked(self):
        bad = _min_payload(extension={"publish_source_v1": {"filename": 5}})
        self.assertFalse(validate_payload(bad).ok)
        self.assertEqual(validate_payload(bad).blocking, ("invalid_publish_source",))


class NextStepMessageTests(unittest.TestCase):
    """流程停止時，訊息要說明下一步怎麼做（2026-12-21 使用者要求）。"""

    def test_lock_held_by_running_rhino_says_what_to_do(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            acquire_lock(info["lock"], pid=9999, host="test-host", pid_alive=lambda pid: True)
            result = _publish(info, pid=1000, host="test-host", pid_alive=lambda pid: True)
            self.assertEqual(result.blocking, ("registry_locked",))
            self.assertIn("等它發布完成", result.message)

    def test_missing_timestamp_reports_once(self):
        checked = validate_payload(_min_payload(published_at=""))
        self.assertIn("published_at", checked.message)
        self.assertEqual(checked.message.count("請回報"), 1)

    def test_invalid_new_data_says_run_nexus(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            result = _publish(info, _min_payload(spaces=[]))
            self.assertEqual(result.blocking, ("missing_ext_space",))
            self.assertIn("spaces[]", result.message)
            self.assertIn("選單 6 檢核", result.message)

    def test_project_mismatch_on_publish_says_how_to_restore(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            info["registry"].write_text(json.dumps(_min_payload(project_id="別的專案")), encoding="utf-8")
            result = _publish(info)
            self.assertEqual(result.blocking, ("project_id_mismatch",))
            self.assertIn("last-good", result.message)

    def test_other_replace_failure_says_retry(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self.assertTrue(_publish(info).ok)

            def _fail(_src, _dest):
                raise OSError("disk full")

            result = _publish(info, replace=_fail)
            self.assertIn("沒有變動", result.message)
            self.assertIn("再發布一次", result.message)

    def test_unreadable_official_says_how_to_restore(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            info["registry"].write_text("{not json", encoding="utf-8")
            result = _publish(info)
            self.assertEqual(result.stage, "read_registry")
            self.assertIn("last-good", result.message)

    def test_reader_invalid_registry_says_how_to_restore(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            info["registry"].write_text(json.dumps(_min_payload(schema_version=999)), encoding="utf-8")
            result = load_published_registry(PROJECT_ID, document_path=info["document_path"])
            self.assertFalse(result.ok)
            self.assertIn("last-good", result.message)

    def test_reader_unreadable_and_mismatch_say_what_to_do(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            info["registry"].write_text("{not json", encoding="utf-8")
            broken = load_published_registry(PROJECT_ID, document_path=info["document_path"])
            self.assertIn("last-good", broken.message)
            info["registry"].write_text(json.dumps(_min_payload(project_id="別的專案")), encoding="utf-8")
            other = load_published_registry(PROJECT_ID, document_path=info["document_path"])
            self.assertIn("last-good", other.message)

    def test_owner_change_says_wait(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            lock_path = Path(raw) / "Project_Registry.lock"
            acquire_lock(lock_path, pid=7, host="pc-a", pid_alive=lambda pid: True)
            result = acquire_lock(
                lock_path,
                pid=8,
                host="pc-b",
                pid_alive=lambda pid: True,
                release_owner={"pid": 1, "host": "pc-c"},
            )
            self.assertEqual(result.blocking, ("registry_lock_owner_changed",))
            self.assertIn("等它完成", result.message)


class PublishTests(unittest.TestCase):
    def test_missing_document_path_does_not_create_files(self):
        before = set(Path(tempfile.gettempdir()).iterdir())
        result = publish_registry(_min_payload())
        after = set(Path(tempfile.gettempdir()).iterdir())
        self.assertFalse(result.ok)
        self.assertEqual(result.blocking, ("unsaved_document",))
        self.assertEqual(before, after)

    def test_first_publish_writes_official_and_last_good(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            result = _publish(info)
            self.assertTrue(result.ok, result.message)
            self.assertEqual(result.details["registry_revision"], 1)
            self.assertTrue(info["registry"].exists())
            self.assertTrue(info["last_good"].exists())
            self.assertFalse(info["pending"].exists())
            self.assertFalse(info["lock"].exists())
            loaded = read_json(info["registry"])
            self.assertTrue(loaded.ok)
            self.assertEqual(loaded.details["payload"]["registry_revision"], 1)
            self.assertEqual(info["registry"].read_bytes(), info["last_good"].read_bytes())

    def test_second_publish_increments_and_keeps_previous_last_good(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            first = _publish(info)
            self.assertTrue(first.ok, first.message)
            previous = info["registry"].read_bytes()
            second = _publish(info)
            self.assertTrue(second.ok, second.message)
            self.assertEqual(second.details["registry_revision"], 2)
            self.assertEqual(read_json(info["registry"]).details["payload"]["registry_revision"], 2)
            self.assertEqual(info["last_good"].read_bytes(), previous)

    def test_invalid_payload_does_not_write_official(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            result = _publish(info, _min_payload(spaces=[]))
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("missing_ext_space",))
            self.assertFalse(info["registry"].exists())
            self.assertFalse(info["pending"].exists())
            self.assertFalse(info["lock"].exists())

    def test_bad_official_json_stops_without_overwrite(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            info["registry"].write_text("{not json", encoding="utf-8")
            before = info["registry"].read_bytes()
            result = _publish(info)
            self.assertFalse(result.ok)
            self.assertEqual(result.stage, "read_registry")
            self.assertEqual(info["registry"].read_bytes(), before)
            self.assertFalse(info["pending"].exists())
            self.assertFalse(info["lock"].exists())

    def test_live_lock_blocks_second_publisher(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            first = _publish(info)
            self.assertTrue(first.ok, first.message)
            before = info["registry"].read_bytes()
            info["folder"].mkdir(parents=True, exist_ok=True)
            held = acquire_lock(info["lock"], pid=4242, host="test-host", pid_alive=lambda pid: True)
            self.assertTrue(held.ok, held.message)
            try:
                result = _publish(
                    info,
                    pid=4343,
                    host="test-host",
                    pid_alive=lambda pid: True,
                )
                self.assertFalse(result.ok)
                self.assertEqual(result.blocking, ("registry_locked",))
                self.assertEqual(info["registry"].read_bytes(), before)
            finally:
                release_lock(info["lock"], pid=4242, host="test-host")

    def _hold(self, info, *, pid=9999, host="test-host", age=120):
        info["folder"].mkdir(parents=True, exist_ok=True)
        held = acquire_lock(
            info["lock"],
            pid=pid,
            host=host,
            now=datetime.now(timezone.utc) - timedelta(seconds=age),
            pid_alive=lambda _pid: True,
        )
        self.assertTrue(held.ok, held.message)
        return info["lock"].read_bytes()

    def test_old_lock_of_running_holder_on_same_host_is_kept(self):
        """fc-34：30 秒只觸發重新檢查；同機持有者仍在執行就不可解除。"""
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            before = self._hold(info)
            result = _publish(
                info,
                pid=1000,
                host="test-host",
                pid_alive=lambda pid: True,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_locked",))
            self.assertEqual(info["lock"].read_bytes(), before)
            self.assertFalse(info["registry"].exists())

    def test_lock_of_ended_holder_on_same_host_is_taken(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._hold(info, age=1)
            result = _publish(
                info,
                pid=1000,
                host="test-host",
                pid_alive=lambda pid: False if pid == 9999 else True,
            )
            self.assertTrue(result.ok, result.message)
            self.assertFalse(info["lock"].exists())

    def test_unverifiable_holder_on_same_host_keeps_lock(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            before = self._hold(info)
            result = _publish(
                info,
                pid=1000,
                host="test-host",
                pid_alive=lambda pid: None,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_locked",))
            self.assertIn("Project_Registry.lock", result.message)
            self.assertEqual(info["lock"].read_bytes(), before)

    def test_unreadable_lock_is_kept(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            info["folder"].mkdir(parents=True)
            info["lock"].write_text("{broken", encoding="utf-8")
            old = datetime.now(timezone.utc).timestamp() - 600
            os.utime(str(info["lock"]), (old, old))
            result = _publish(info, pid=1000, host="test-host", pid_alive=lambda pid: False)
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_locked",))
            self.assertEqual(info["lock"].read_text(encoding="utf-8"), "{broken")

    def test_old_lock_from_other_host_needs_confirmation(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            before = self._hold(info, host="other-pc")
            result = _publish(info, pid=1000, host="test-host", pid_alive=lambda pid: False)
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_locked_foreign",))
            self.assertEqual(result.details["owner"]["host"], "other-pc")
            self.assertEqual(info["lock"].read_bytes(), before)

    def test_recent_lock_from_other_host_is_kept_without_asking(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            before = self._hold(info, host="other-pc", age=1)
            asked = []
            result = _publish(
                info,
                pid=1000,
                host="test-host",
                pid_alive=lambda pid: False,
                confirm_foreign_lock=lambda owner: asked.append(owner) or True,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_locked",))
            self.assertEqual(asked, [])
            self.assertEqual(info["lock"].read_bytes(), before)

    def test_confirmed_lock_from_other_host_is_released(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._hold(info, host="other-pc")
            asked = []
            result = _publish(
                info,
                pid=1000,
                host="test-host",
                pid_alive=lambda pid: True,
                confirm_foreign_lock=lambda owner: asked.append(owner) or True,
            )
            self.assertTrue(result.ok, result.message)
            self.assertEqual([item["host"] for item in asked], ["other-pc"])
            self.assertFalse(info["lock"].exists())

    def test_declined_lock_from_other_host_is_kept(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            before = self._hold(info, host="other-pc")
            result = _publish(
                info,
                pid=1000,
                host="test-host",
                pid_alive=lambda pid: True,
                confirm_foreign_lock=lambda owner: False,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_locked_foreign",))
            self.assertEqual(info["lock"].read_bytes(), before)
            self.assertFalse(info["registry"].exists())

    def test_owner_change_during_confirmation_stops(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._hold(info, host="other-pc")

            def _someone_else_takes_over(_owner):
                info["lock"].unlink()
                self._hold(info, pid=7777, host="third-pc", age=0)
                return True

            result = _publish(
                info,
                pid=1000,
                host="test-host",
                pid_alive=lambda pid: True,
                confirm_foreign_lock=_someone_else_takes_over,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_lock_owner_changed",))
            owner = json.loads(info["lock"].read_text(encoding="utf-8"))
            self.assertEqual((owner["pid"], owner["host"]), (7777, "third-pc"))
            self.assertFalse(info["registry"].exists())

    def test_interrupt_after_pending_keeps_official(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            first = _publish(info)
            self.assertTrue(first.ok, first.message)
            before = info["registry"].read_bytes()
            last_good = info["last_good"].read_bytes()

            def _boom(_pending):
                raise RuntimeError("simulated interrupt")

            result = _publish(
                info,
                after_pending=_boom,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.stage, "publish_registry")
            self.assertEqual(info["registry"].read_bytes(), before)
            self.assertEqual(info["last_good"].read_bytes(), last_good)
            self.assertFalse(info["pending"].exists())
            self.assertFalse(info["lock"].exists())

    def test_replace_failure_keeps_official(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            first = _publish(info)
            self.assertTrue(first.ok, first.message)
            before = info["registry"].read_bytes()
            last_good = info["last_good"].read_bytes()

            def _fail(_src, _dest):
                raise OSError("disk full")

            result = _publish(
                info,
                replace=_fail,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.stage, "replace_registry")
            self.assertEqual(info["registry"].read_bytes(), before)
            self.assertEqual(info["last_good"].read_bytes(), last_good)
            self.assertFalse(info["pending"].exists())
            self.assertFalse(info["lock"].exists())

    def test_sharing_violation_retries_then_succeeds(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            first = _publish(info)
            self.assertTrue(first.ok, first.message)
            calls = []

            def _flaky(src, dest):
                calls.append(1)
                if len(calls) < 3:
                    err = OSError(32, "file in use")
                    err.winerror = 32
                    raise err
                os.replace(str(src), str(dest))

            result = _publish(
                info,
                replace=_flaky,
                sleep=lambda _wait: None,
            )
            self.assertTrue(result.ok, result.message)
            self.assertEqual(len(calls), 3)
            self.assertEqual(
                read_json(info["registry"]).details["payload"]["registry_revision"],
                2,
            )

    def _two_revisions(self, info):
        """正式檔版次 2、備份版次 1。"""
        self.assertTrue(_publish(info).ok)
        self.assertTrue(_publish(info).ok)
        self.assertEqual(self._rev(info["registry"]), 2)
        self.assertEqual(self._rev(info["last_good"]), 1)

    @staticmethod
    def _rev(path):
        return read_json(path).details["payload"]["registry_revision"]

    def test_sharing_violation_keeps_official_and_last_good(self):
        """fc-06：佔用失敗時正式檔與備份都不動，新內容留在 pending。"""
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._two_revisions(info)

            def _fail(_src, _dest):
                err = OSError(32, "file in use")
                err.winerror = 32
                raise err

            result = _publish(
                info,
                replace=_fail,
                sleep=lambda _wait: None,
            )
            self.assertFalse(result.ok)
            self.assertEqual(result.stage, "replace_registry")
            self.assertIn("雲端同步", result.message)
            self.assertIn("不要刪", result.message)
            self.assertNotIn("已寫入 last-good", result.message)
            self.assertEqual(self._rev(info["registry"]), 2)
            self.assertEqual(self._rev(info["last_good"]), 1)
            self.assertEqual(self._rev(info["pending"]), 3)
            self.assertFalse(info["lock"].exists())

    def test_other_replace_failure_keeps_official_and_last_good(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._two_revisions(info)

            def _fail(_src, _dest):
                raise OSError("disk full")

            result = _publish(info, replace=_fail)
            self.assertFalse(result.ok)
            self.assertEqual(result.stage, "replace_registry")
            self.assertEqual(self._rev(info["registry"]), 2)
            self.assertEqual(self._rev(info["last_good"]), 1)
            self.assertFalse(info["lock"].exists())

    def test_third_publish_moves_backup_to_previous_revision(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._two_revisions(info)
            result = _publish(info)
            self.assertTrue(result.ok, result.message)
            self.assertEqual(self._rev(info["registry"]), 3)
            self.assertEqual(self._rev(info["last_good"]), 2)

    def test_backup_write_failure_warns_after_publish(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            info = _paths(Path(raw))
            self._two_revisions(info)
            info["last_good"].unlink()
            info["last_good"].mkdir()
            result = _publish(info)
            self.assertTrue(result.ok, result.message)
            self.assertIn("last_good_copy_failed", result.warnings)
            self.assertIn("3", result.message)
            self.assertEqual(self._rev(info["registry"]), 3)

    def test_lock_contains_pid_host_and_time(self):
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            lock_path = Path(raw) / "Project_Registry.lock"
            stamp = datetime(2026, 8, 15, 10, 0, tzinfo=timezone.utc)
            result = acquire_lock(
                lock_path,
                pid=321,
                host="studio-pc",
                now=stamp,
                pid_alive=lambda pid: True,
            )
            self.assertTrue(result.ok, result.message)
            data = json.loads(lock_path.read_text(encoding="utf-8"))
            self.assertEqual(data["pid"], 321)
            self.assertEqual(data["host"], "studio-pc")
            self.assertEqual(data["acquired_at"], "2026-08-15T10:00:00Z")
            release_lock(lock_path, pid=321, host="studio-pc")
            self.assertFalse(lock_path.exists())


@unittest.skipUnless(os.name == "nt", "Windows 唯讀程序查詢")
class ProcessProbeTests(unittest.TestCase):
    """fc-01：查詢持有者不可終止對方。只用測試自己開的程序。"""

    def _spawn(self):
        proc = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(self._stop, proc)
        return proc

    @staticmethod
    def _stop(proc):
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=10)

    def test_query_does_not_terminate_running_process(self):
        proc = self._spawn()
        self.assertIs(lock_module.default_pid_alive(proc.pid), True)
        time.sleep(0.2)
        self.assertIsNone(proc.poll(), "查詢後測試程序必須仍在執行")

    def test_ended_process_reports_false(self):
        proc = self._spawn()
        proc.terminate()
        proc.wait(timeout=10)
        self.assertIs(lock_module.default_pid_alive(proc.pid), False)

    def test_start_time_is_readable_and_stable(self):
        proc = self._spawn()
        first = lock_module.default_pid_started(proc.pid)
        self.assertIsNotNone(first)
        self.assertEqual(lock_module.default_pid_started(proc.pid), first)
        self.assertIsNotNone(lock_module.default_pid_started(os.getpid()))

    def test_running_holder_keeps_lock_and_survives(self):
        proc = self._spawn()
        host = socket.gethostname()
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            lock_path = Path(raw) / "Project_Registry.lock"
            held = acquire_lock(lock_path, pid=proc.pid, host=host)
            self.assertTrue(held.ok, held.message)
            before = lock_path.read_bytes()
            self.assertIn("process_started", json.loads(before.decode("utf-8")))
            result = acquire_lock(lock_path, host=host)
            self.assertFalse(result.ok)
            self.assertEqual(result.blocking, ("registry_locked",))
            time.sleep(0.2)
            self.assertIsNone(proc.poll(), "查詢後持有者必須仍在執行")
            self.assertEqual(lock_path.read_bytes(), before)

    def test_ended_holder_lock_is_taken(self):
        proc = self._spawn()
        host = socket.gethostname()
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            lock_path = Path(raw) / "Project_Registry.lock"
            self.assertTrue(acquire_lock(lock_path, pid=proc.pid, host=host).ok)
            proc.terminate()
            proc.wait(timeout=10)
            result = acquire_lock(lock_path, host=host)
            self.assertTrue(result.ok, result.message)
            self.assertEqual(json.loads(lock_path.read_text(encoding="utf-8"))["pid"], os.getpid())
            release_lock(lock_path, host=host)

    def test_reused_pid_with_other_start_time_counts_as_ended(self):
        proc = self._spawn()
        host = socket.gethostname()
        with tempfile.TemporaryDirectory(prefix="loopflow-reg-") as raw:
            lock_path = Path(raw) / "Project_Registry.lock"
            self.assertTrue(acquire_lock(lock_path, pid=proc.pid, host=host).ok)
            data = json.loads(lock_path.read_text(encoding="utf-8"))
            data["process_started"] = int(data["process_started"]) - 10_000_000
            lock_path.write_text(json.dumps(data), encoding="utf-8")
            result = acquire_lock(lock_path, host=host)
            self.assertTrue(result.ok, result.message)
            self.assertIsNone(proc.poll())
            release_lock(lock_path, host=host)


if __name__ == "__main__":
    unittest.main()
