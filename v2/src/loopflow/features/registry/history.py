# -*- coding: utf-8 -*-
"""物件已有發布版次、卻找不到這個專案的正式 Registry 時，分辨首次發布、專案更名與遺失（fc-16）。"""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Optional

from loopflow.features.registry.changes import MASS_REMOVAL_RATIO
from loopflow.foundation import atomic_io, results
from loopflow.foundation.i18n import t
from loopflow.foundation.paths import (
    REGISTRY_FILENAME,
    REGISTRY_LAST_GOOD_FILENAME,
    resolve_registry_for_document,
)

GAP_RENAMED = "renamed"
GAP_LOST = "lost"


def _published_objects(session):
    """正式範圍內已有發布版次（>0）的物件 UUID 與最高版次。"""
    from loopflow.features.model_data.identity import iter_scan_targets
    from loopflow.foundation.usertext import DATA_REVISION_KEY, OBJECT_ID_KEY, read_text

    found = set()
    highest = 0
    for rhino_id in iter_scan_targets(session, selected_only=False):
        try:
            revision = int(str(read_text(session, rhino_id, DATA_REVISION_KEY) or "0").strip())
        except ValueError:
            continue
        if revision <= 0:
            continue
        object_id = read_text(session, rhino_id, OBJECT_ID_KEY)
        if object_id:
            found.add(str(object_id))
            highest = max(highest, revision)
    return found, highest


def _registry_object_ids(path: Path):
    from loopflow.features.registry.validate import validate_payload

    loaded = atomic_io.read_json(path)
    if not loaded.ok:
        return None, None
    payload = loaded.details["payload"]
    if not validate_payload(payload).ok:
        return None, None
    ids = {str(item.get("object_id")) for item in payload.get("objects") or () if isinstance(item, dict)}
    return payload, ids


def diagnose_registry_gap(session) -> Optional[dict]:
    """回 None 表示正常（有正式檔，或尚未發布過）。否則回 renamed／lost 與說明資料。"""
    from loopflow.features.dictionary.layer_paths import project_id_from_session

    project_id = project_id_from_session(session)
    getter = getattr(session, "document_path", None)
    document_path = getter() if callable(getter) else None
    if not project_id or not document_path:
        return None
    resolved = resolve_registry_for_document(document_path, project_id)
    if not resolved.ok:
        return None
    folder = Path(resolved.details["folder"])
    if Path(resolved.details["registry"]).is_file():
        return None
    published, highest = _published_objects(session)
    if not published:
        return None
    best = None
    product_dir = folder.parent
    if product_dir.is_dir():
        for child in sorted(product_dir.iterdir()):
            if not child.is_dir() or child.resolve() == folder.resolve():
                continue
            for name in (REGISTRY_FILENAME, REGISTRY_LAST_GOOD_FILENAME):
                path = child / name
                if not path.is_file():
                    continue
                payload, ids = _registry_object_ids(path)
                if payload is None:
                    continue
                ratio = len(published & ids) / float(len(published))
                if ratio >= MASS_REMOVAL_RATIO and (best is None or ratio > best["ratio"]):
                    best = {
                        "ratio": ratio,
                        "old_project_id": str(payload.get("project_id") or child.name),
                        "old_folder": str(child),
                        "revision": payload.get("registry_revision"),
                    }
                break
    if best is not None:
        best.update({"kind": GAP_RENAMED, "project_id": project_id, "folder": str(folder), "highest": highest})
        return best
    return {"kind": GAP_LOST, "project_id": project_id, "folder": str(folder), "highest": highest}


def gap_stop(gap: dict, stage: str, command_id: str) -> results.Result:
    """發布或寫入前遇到缺口時的停止結果（附下一步）。"""
    if gap["kind"] == GAP_RENAMED:
        return results.blocked(
            stage,
            t("registry.075") % gap["old_project_id"],
            ("registry_renamed",),
            command_id=command_id,
            details={"gap": dict(gap)},
        )
    return results.blocked(
        stage,
        t("registry.074") % gap["highest"],
        ("registry_missing",),
        command_id=command_id,
        details={"gap": dict(gap)},
    )


def reuse_old_registry(gap: dict, command_id: str) -> results.Result:
    """沿用原紀錄：把舊專案的正式檔與備份複製到新專案資料夾，只改 project_id，版次與身分對照延續。"""
    from loopflow.features.registry.validate import validate_payload

    source_folder = Path(gap["old_folder"])
    target_folder = Path(gap["folder"])
    try:
        target_folder.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return results.failed("reuse_registry", t("registry.080") % exc, command_id=command_id)
    copied = 0
    for name in (REGISTRY_FILENAME, REGISTRY_LAST_GOOD_FILENAME):
        source = source_folder / name
        if not source.is_file():
            continue
        loaded = atomic_io.read_json(source)
        if not loaded.ok:
            continue
        payload = copy.deepcopy(loaded.details["payload"])
        payload["project_id"] = gap["project_id"]
        if not validate_payload(payload).ok:
            continue
        raw = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        written = atomic_io.write_bytes_atomic(target_folder / name, raw)
        if not written.ok:
            return results.failed("reuse_registry", t("registry.080") % written.message, command_id=command_id)
        copied += 1
    if not (target_folder / REGISTRY_FILENAME).is_file() and (target_folder / REGISTRY_LAST_GOOD_FILENAME).is_file():
        written = atomic_io.copy_file(target_folder / REGISTRY_LAST_GOOD_FILENAME, target_folder / REGISTRY_FILENAME)
        if not written.ok:
            return results.failed("reuse_registry", t("registry.080") % written.message, command_id=command_id)
    if not copied:
        return results.failed("reuse_registry", t("registry.080") % gap["old_folder"], command_id=command_id)
    return results.ok("reuse_registry", t("registry.081") % gap["old_project_id"], command_id=command_id)


def live_choose_registry_action(info: dict) -> Optional[str]:
    from loopflow.platform.rhino.prompts import ask_popup_choice

    options = ((t("registry.077"), "reuse"), (t("registry.078"), "new"))
    chosen = ask_popup_choice(
        t("registry.076") % (info.get("old_project_id"), info.get("revision")),
        [label for label, _value in options],
        "LoopFlow",
        default=options[0][0],
    )
    for label, value in options:
        if chosen == label:
            return value
    return None
