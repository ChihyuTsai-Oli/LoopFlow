# -*- coding: utf-8 -*-
"""物件 ID 與 Type 資料化。Scan 不寫入；Apply 不寫 Space／高程。"""
from __future__ import annotations

import re
import uuid
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

from loopflow.features.dictionary.layer_paths import (
    DNA_REF_PREFIX,
    LAYER_TYPE_ID_KEY,
    data_layer,
    is_in_project,
    is_structure_layer,
    is_system_layer,
    project_id_from_session,
    read_layer_prefix,
    to_relative_path,
)
from loopflow.features.dictionary.loader import TypeCatalog, load_dictionary
from loopflow.foundation import results
from loopflow.foundation.atomic_io import read_json
from loopflow.foundation.paths import resolve_registry_for_document
from loopflow.foundation.usertext import (
    CONSTRUCTION_KEY,
    DATA_REVISION_KEY,
    OBJECT_ID_KEY,
    REMARKS_KEY,
    TYPE_CATEGORY_KEY,
    TYPE_ID_KEY,
    TYPE_SEQUENCE_KEY,
    clear_object_metadata,
    clear_stale_object_text,
    read_text,
    write_text,
)
from loopflow.platform.rhino.session import RhinoSession, run_guarded
from loopflow.foundation.i18n import t
from loopflow.features.model_data.identity_map import IdentityMapError, load_identity_map

COMMAND_ID = "LF_Nexus"
UUID_V4_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)


def _new_id() -> str:
    return str(uuid.uuid4())


def expected_data_revision(
    session: RhinoSession,
) -> str:
    """尚未發布為 0；已有正式 Registry 則用該檔的 registry_revision。"""
    project_id = project_id_from_session(session)
    if not project_id:
        return "0"
    getter = getattr(session, "document_path", None)
    document_path = getter() if callable(getter) else None
    resolved = resolve_registry_for_document(document_path, project_id)
    if not resolved.ok:
        return "0"
    official = Path(resolved.details["registry"])
    if not official.is_file():
        return "0"
    loaded = read_json(official)
    if not loaded.ok:
        return "0"
    payload = loaded.details.get("payload") or {}
    try:
        return str(int(payload.get("registry_revision") or 0))
    except (TypeError, ValueError):
        return "0"


def _in_project(layer: str, prefix: str) -> bool:
    return is_in_project(layer, prefix)


def _is_data_layer(layer: str, prefix: str) -> bool:
    root = data_layer(prefix)
    return is_system_layer(layer, prefix) or layer == root or layer.startswith(root + "::")


def iter_scan_targets(
    session: RhinoSession,
    *,
    selected_only: bool = False,
) -> Tuple[str, ...]:
    prefix = read_layer_prefix(session)
    targets = []
    for object_id in session.iter_object_ids(include_hidden=True, include_locked=True):
        state = session.get_view_state(object_id)
        if selected_only and (state is None or not state.selected):
            continue
        if not session.is_model_object(object_id):
            continue
        name = session.object_name(object_id) or ""
        if name.startswith(DNA_REF_PREFIX):
            continue
        layer = session.object_layer(object_id) or ""
        if not _in_project(layer, prefix) or _is_data_layer(layer, prefix):
            continue
        if is_structure_layer(layer, prefix):
            continue
        targets.append(object_id)
    return tuple(targets)


def iter_structure_targets(
    session: RhinoSession,
    *,
    selected_only: bool = False,
) -> Tuple[str, ...]:
    """結構層與子層上的模型物件（不含 DNA_REF_）。供 Apply 清掉舊 UserText。"""
    prefix = read_layer_prefix(session)
    targets = []
    for object_id in session.iter_object_ids(include_hidden=True, include_locked=True):
        state = session.get_view_state(object_id)
        if selected_only and (state is None or not state.selected):
            continue
        if not session.is_model_object(object_id):
            continue
        name = session.object_name(object_id) or ""
        if name.startswith(DNA_REF_PREFIX):
            continue
        layer = session.object_layer(object_id) or ""
        if not _in_project(layer, prefix) or _is_data_layer(layer, prefix):
            continue
        if not is_structure_layer(layer, prefix):
            continue
        targets.append(object_id)
    return tuple(targets)


def strip_structure_metadata(
    session: RhinoSession,
    *,
    selected_only: bool = False,
) -> Tuple[str, ...]:
    stripped = []
    for object_id in iter_structure_targets(session, selected_only=selected_only):
        clear_object_metadata(session, object_id)
        stripped.append(object_id)
    return tuple(stripped)


def _resolve_type(session: RhinoSession, object_id: str, catalog: TypeCatalog):
    prefix = read_layer_prefix(session)
    layer = session.object_layer(object_id) or ""
    type_id = session.get_layer_user_text(layer, LAYER_TYPE_ID_KEY)
    record = catalog.by_type_id(type_id) if type_id else None
    if record is None:
        record = catalog.by_layer_path(to_relative_path(layer, prefix))
    if record is None:
        return None, "unknown_type" if type_id else "unmapped_layer"
    return record, None


def _classify_ids(session: RhinoSession, targets: Sequence[str]) -> Dict[str, List[str]]:
    grouped: Dict[str, List[str]] = {}
    for object_id in targets:
        current = read_text(session, object_id, OBJECT_ID_KEY)
        if not current:
            continue
        grouped.setdefault(current, []).append(object_id)
    return grouped


def _item_issues(current: Optional[str], grouped: Mapping[str, Sequence[str]], type_issue: Optional[str]):
    issues = []
    if type_issue:
        issues.append(type_issue)
    if not current:
        issues.append("missing_object_id")
    else:
        if not UUID_V4_RE.match(current):
            issues.append("invalid_object_id")
        if len(grouped.get(current, ())) > 1:
            issues.append("duplicate_object_id")
    return tuple(issues)


def _build_items(session: RhinoSession, catalog: TypeCatalog, targets: Sequence[str]) -> Tuple[dict, ...]:
    grouped = _classify_ids(session, targets)
    items = []
    for object_id in targets:
        state = session.get_view_state(object_id)
        record, type_issue = _resolve_type(session, object_id, catalog)
        current = read_text(session, object_id, OBJECT_ID_KEY)
        issues = _item_issues(current, grouped, type_issue)
        keeper = bool(
            current
            and UUID_V4_RE.match(current)
            and grouped.get(current, [object_id])[0] == object_id
        )
        items.append(
            {
                "rhino_id": object_id,
                "layer": session.object_layer(object_id),
                "hidden": bool(state and state.hidden),
                "locked": bool(state and state.locked),
                "object_id": current,
                "type_id": None if record is None else record.type_id,
                "type_category": None if record is None else record.type_category,
                "type_sequence": None if record is None else record.type_sequence,
                "issues": issues,
                "keeper": keeper,
            }
        )
    return tuple(items)


def _blocking_codes(items: Sequence[dict]) -> Tuple[str, ...]:
    codes = []
    for item in items:
        for issue in item["issues"]:
            if issue not in codes:
                codes.append(issue)
    return tuple(codes)


def _load_catalog(catalog: Optional[TypeCatalog], session=None) -> results.Result:
    if catalog is not None:
        return results.ok("load_dictionary", t("nexus_metadata.002"), details={"catalog": catalog})
    return load_dictionary(session)


def scan_identity(
    session: RhinoSession,
    *,
    catalog: Optional[TypeCatalog] = None,
    selected_only: bool = False,
    cancel: bool = False,
    guarded: bool = True,
    command_id: str = COMMAND_ID,
) -> results.Result:
    """全案或局部掃描物件 ID／Type。不寫入。局部不得標可發布。"""

    def action(current: RhinoSession) -> results.Result:
        if cancel:
            return results.cancelled(
                "scan_identity",
                t("nexus_metadata.004"),
                command_id=command_id,
            )
        loaded = _load_catalog(catalog, current)
        if not loaded.ok:
            return loaded
        type_catalog = loaded.details["catalog"]
        targets = iter_scan_targets(current, selected_only=selected_only)
        items = _build_items(current, type_catalog, targets)
        blocking = _blocking_codes(items)
        payload = {
            "scope": "partial" if selected_only else "full",
            "publish_ready": False,
            "count": len(items),
            "items": items,
            "blocking": blocking,
            "remaining": tuple(item["rhino_id"] for item in items if item["issues"]),
        }
        if selected_only:
            message = t("nexus_metadata.005") % len(items)
        else:
            message = t("nexus_metadata.006") % len(items)
        if blocking:
            return results.ok_with_warnings(
                "scan_identity",
                message,
                blocking,
                command_id=command_id,
                details=payload,
            )
        return results.ok("scan_identity", message, command_id=command_id, details=payload)

    if not guarded:
        return action(session)
    return run_guarded(session, action, command_id=command_id)


def _planned_id(
    item: dict,
    mappings: Mapping[str, str],
    assigned: Dict[str, str],
) -> Optional[str]:
    rhino_id = item["rhino_id"]
    if rhino_id in mappings:
        return mappings[rhino_id]
    issues = item["issues"]
    current = item["object_id"]
    if "unknown_type" in issues or "unmapped_layer" in issues:
        return None
    if "duplicate_object_id" in issues and not item["keeper"]:
        return None
    if "invalid_object_id" in issues:
        return None
    if "missing_object_id" in issues:
        new_id = _new_id()
        assigned[rhino_id] = new_id
        return new_id
    return current


def apply_identity(
    session: RhinoSession,
    *,
    catalog: Optional[TypeCatalog] = None,
    mappings: Optional[Mapping[str, str]] = None,
    selected_only: bool = False,
    cancel: bool = False,
    guarded: bool = True,
    command_id: str = COMMAND_ID,
    choose_registry_action=None,
) -> results.Result:
    """確認後寫入 object_id／Type／construction／remarks／revision。不靜默換號。

    物件已有發布版次但找不到正式 Registry 時不從版次 1 重來（fc-16）：遺失 → 停止並提示復原；
    專案更名 → 由 choose_registry_action(info) 選 "reuse"（沿用原紀錄）或 "new"（當成新案）。
    """

    def action(current: RhinoSession) -> results.Result:
        if cancel:
            return results.cancelled(
                "apply_identity",
                t("nexus_metadata.007"),
                command_id=command_id,
            )
        loaded = _load_catalog(catalog, current)
        if not loaded.ok:
            return loaded
        type_catalog = loaded.details["catalog"]
        from loopflow.features.registry.history import (
            GAP_LOST,
            diagnose_registry_gap,
            gap_stop,
            live_choose_registry_action,
            reuse_old_registry,
        )

        gap = diagnose_registry_gap(current)
        if gap is not None:
            if gap["kind"] == GAP_LOST:
                return gap_stop(gap, "apply_identity", command_id)
            chooser = choose_registry_action or live_choose_registry_action
            picked = chooser(dict(gap))
            if picked not in ("reuse", "new"):
                return results.cancelled("apply_identity", t("registry.079"), command_id=command_id)
            if picked == "reuse":
                reused = reuse_old_registry(gap, command_id)
                if not reused.ok:
                    return reused
        revision = expected_data_revision(current)
        mapping_table = dict(mappings or {})
        for new_id in mapping_table.values():
            if not UUID_V4_RE.match(new_id):
                return results.blocked(
                    "apply_identity",
                    t("nexus_metadata.012"),
                    blocking=("invalid_mapping",),
                    command_id=command_id,
                )
        try:
            baseline = load_identity_map(current)
        except IdentityMapError as exc:
            return results.blocked("apply_identity", str(exc), blocking=("invalid_identity_map",), command_id=command_id)
        targets = iter_scan_targets(current, selected_only=selected_only)
        if baseline is not None:
            pairs = baseline["pairs"]
            owners = {b: a for a, b in pairs.items()}
            all_targets = set(iter_scan_targets(current, selected_only=False))
            used = set(baseline["used_uuids"])
            for rhino_id in targets:
                a = str(rhino_id)
                old = read_text(current, rhino_id, OBJECT_ID_KEY)
                expected = pairs.get(a)
                explicit = mapping_table.get(rhino_id)
                if expected:
                    if explicit is not None and explicit != expected:
                        return results.blocked("apply_identity", "已發布物件不得改換 UUID。", blocking=("identity_map_conflict",), command_id=command_id)
                    if old != expected:
                        mapping_table[rhino_id] = expected
                elif old and old in used:
                    owner = owners.get(old)
                    if owner not in all_targets and explicit is None:
                        return results.blocked("apply_identity", "新物件沿用已退役物件的 UUID；請確認原身分。", blocking=("identity_map_conflict",), command_id=command_id)
                    if explicit is None:
                        fresh = _new_id()
                        while fresh in used:
                            fresh = _new_id()
                        mapping_table[rhino_id] = fresh
                        used.add(fresh)
                if explicit is not None and a not in pairs and explicit in used:
                    return results.blocked("apply_identity", "新物件不得沿用已發布 UUID。", blocking=("identity_map_conflict",), command_id=command_id)
        items = _build_items(current, type_catalog, targets)
        assigned: Dict[str, str] = {}
        planned = []
        remaining = []
        metadata_only = []
        for item in items:
            object_id = _planned_id(item, mapping_table, assigned)
            if object_id is None:
                remaining.append(item)
                if "duplicate_object_id" in item["issues"] and item["type_id"] is not None:
                    metadata_only.append(item)
                continue
            planned.append((item, object_id))
        seen = {}
        for item, object_id in planned:
            if object_id in seen:
                return results.blocked(
                    "apply_identity",
                    t("nexus_metadata.013"),
                    blocking=("duplicate_object_id",),
                    command_id=command_id,
                )
            seen[object_id] = item["rhino_id"]
        if baseline is not None:
            used = set(baseline["used_uuids"])
            for item, object_id in planned:
                if str(item["rhino_id"]) not in baseline["pairs"] and object_id in used:
                    return results.blocked("apply_identity", "新物件不得沿用已發布 UUID。", blocking=("identity_map_conflict",), command_id=command_id)
        strip_structure_metadata(current, selected_only=selected_only)
        id_mappings = []
        applied = []
        for item in metadata_only:
            rhino_id = item["rhino_id"]
            record, _issue = _resolve_type(current, rhino_id, type_catalog)
            if record is None:
                continue
            write_text(current, rhino_id, TYPE_ID_KEY, record.type_id)
            write_text(current, rhino_id, TYPE_CATEGORY_KEY, record.type_category)
            write_text(current, rhino_id, TYPE_SEQUENCE_KEY, record.type_sequence)
        for item, object_id in planned:
            rhino_id = item["rhino_id"]
            record, _issue = _resolve_type(current, rhino_id, type_catalog)
            if record is None:
                remaining.append(item)
                continue
            old_id = item["object_id"]
            write_text(current, rhino_id, OBJECT_ID_KEY, object_id)
            write_text(current, rhino_id, TYPE_ID_KEY, record.type_id)
            write_text(current, rhino_id, TYPE_CATEGORY_KEY, record.type_category)
            write_text(current, rhino_id, TYPE_SEQUENCE_KEY, record.type_sequence)
            clear_stale_object_text(current, rhino_id)
            if not read_text(current, rhino_id, CONSTRUCTION_KEY) and record.construction_default:
                write_text(current, rhino_id, CONSTRUCTION_KEY, record.construction_default)
            if not read_text(current, rhino_id, REMARKS_KEY) and record.remarks_default:
                write_text(current, rhino_id, REMARKS_KEY, record.remarks_default)
            write_text(current, rhino_id, DATA_REVISION_KEY, revision)
            applied.append(rhino_id)
            if old_id and old_id != object_id:
                id_mappings.append({"object_id": rhino_id, "old_id": old_id, "new_id": object_id})
        payload = {
            "publish_ready": False,
            "applied": tuple(applied),
            "metadata_updated": tuple(item["rhino_id"] for item in metadata_only),
            "remaining": tuple(item["rhino_id"] for item in remaining),
            "id_mappings": tuple(id_mappings),
            "scope": "partial" if selected_only else "full",
        }
        if not applied and not metadata_only and remaining:
            return results.blocked(
                "apply_identity",
                t("nexus_metadata.014") % len(remaining),
                blocking=_blocking_codes(remaining) or ("nothing_to_apply",),
                command_id=command_id,
                details=payload,
            )
        message = t("nexus_metadata.003") % len(applied)
        if remaining:
            return results.ok_with_warnings(
                "apply_identity",
                message + " 剩餘 %s 項。" % len(remaining),
                ("remaining_identity_work",),
                command_id=command_id,
                details=payload,
            )
        return results.ok("apply_identity", message, command_id=command_id, details=payload)

    if not guarded:
        return action(session)
    return run_guarded(session, action, command_id=command_id)


def verify_identity(
    session: RhinoSession,
    *,
    catalog: Optional[TypeCatalog] = None,
    selected_only: bool = False,
    cancel: bool = False,
    guarded: bool = True,
    command_id: str = COMMAND_ID,
) -> results.Result:
    """Apply 後再 Scan。NX-04 仍不得宣告可發布。"""
    scanned = scan_identity(
        session,
        catalog=catalog,
        selected_only=selected_only,
        cancel=cancel,
        guarded=guarded,
        command_id=command_id,
    )
    if not scanned.ok or scanned.status == "cancelled":
        return scanned
    details = dict(scanned.details)
    details["publish_ready"] = False
    remaining = details.get("remaining") or ()
    if remaining:
        return results.ok_with_warnings(
            "verify_identity",
            t("nexus_metadata.008") % len(remaining),
            scanned.warnings or ("remaining_identity_work",),
            command_id=command_id,
            details=details,
        )
    return results.ok(
        "verify_identity",
        t("nexus_metadata.001"),
        command_id=command_id,
        details=details,
    )


def rollback_identity(
    session: RhinoSession,
    mappings: Sequence[Mapping[str, str]],
    *,
    cancel: bool = False,
    guarded: bool = True,
    command_id: str = COMMAND_ID,
) -> results.Result:
    """依 mapping 把 object_id 還原成 old_id。不猜其他欄位。"""

    def action(current: RhinoSession) -> results.Result:
        if cancel:
            return results.cancelled(
                "rollback_identity",
                t("nexus_metadata.009"),
                command_id=command_id,
            )
        if not mappings:
            return results.blocked(
                "rollback_identity",
                t("nexus_metadata.010"),
                blocking=("missing_mapping",),
                command_id=command_id,
            )
        restored = []
        for item in mappings:
            rhino_id = item["object_id"]
            old_id = item["old_id"]
            new_id = item["new_id"]
            current_id = read_text(current, rhino_id, OBJECT_ID_KEY)
            if current_id != new_id:
                continue
            write_text(current, rhino_id, OBJECT_ID_KEY, old_id)
            restored.append(rhino_id)
        return results.ok(
            "rollback_identity",
            t("nexus_metadata.011") % len(restored),
            command_id=command_id,
            details={"restored": tuple(restored), "publish_ready": False},
        )

    if not guarded:
        return action(session)
    return run_guarded(session, action, command_id=command_id)
