# -*- coding: utf-8 -*-
"""已發布的 Rhino 物件 GUID 與 LoopFlow UUID 對照。"""
from __future__ import annotations

from loopflow.foundation.i18n import t

from pathlib import Path
from typing import Dict, Optional

from loopflow.features.dictionary.layer_paths import project_id_from_session
from loopflow.foundation.atomic_io import read_json
from loopflow.foundation.paths import resolve_registry_for_document

KEY = "identity_map_v1"


class IdentityMapError(ValueError):
    pass


def validate_map(value) -> dict:
    from loopflow.features.model_data.identity import UUID_V4_RE

    if not isinstance(value, dict) or value.get("version") != 1:
        raise IdentityMapError(t("identity_map.001"))
    pairs = value.get("pairs")
    used = value.get("used_uuids")
    if not isinstance(pairs, dict) or not isinstance(used, list):
        raise IdentityMapError(t("identity_map.002"))
    if any(not isinstance(a, str) or not a.strip() or not isinstance(b, str) or not UUID_V4_RE.fullmatch(b)
           for a, b in pairs.items()):
        raise IdentityMapError(t("identity_map.003"))
    if len(set(pairs.values())) != len(pairs):
        raise IdentityMapError(t("identity_map.004"))
    if any(not isinstance(b, str) or not UUID_V4_RE.fullmatch(b) for b in used) or len(set(used)) != len(used):
        raise IdentityMapError(t("identity_map.005"))
    if not set(pairs.values()).issubset(set(used)):
        raise IdentityMapError(t("identity_map.006"))
    return {"version": 1, "pairs": dict(pairs), "used_uuids": list(used)}


def load_identity_map(session) -> Optional[dict]:
    """沒有正式 Registry 時回傳 None；正式檔損壞或缺對照時停止。"""
    project_id = project_id_from_session(session)
    document_path = session.document_path() if hasattr(session, "document_path") else None
    if not document_path or not project_id:
        return None
    resolved = resolve_registry_for_document(document_path, project_id)
    if not resolved.ok:
        raise IdentityMapError(resolved.message)
    official = Path(resolved.details["registry"])
    if not official.is_file():
        return None
    loaded = read_json(official)
    if not loaded.ok:
        raise IdentityMapError(t("identity_map.012") % loaded.message)
    return identity_map_from_payload(loaded.details.get("payload"), project_id)


def identity_map_from_payload(payload, project_id: str) -> Optional[dict]:
    """從已讀入的 Registry 取身分對照。沒有 Registry（None）回 None；損壞時停止。"""
    if payload is None:
        return None
    if not isinstance(payload, dict) or payload.get("project_id") != project_id:
        raise IdentityMapError(t("identity_map.007"))
    extension = payload.get("extension")
    if extension is None:
        return None
    if not isinstance(extension, dict):
        raise IdentityMapError(t("identity_map.008"))
    if KEY not in extension:
        return None
    mapping = validate_map(extension[KEY])
    objects = payload.get("objects")
    if not isinstance(objects, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("object_id"), str) for item in objects
    ):
        raise IdentityMapError(t("identity_map.009"))
    object_ids = {item["object_id"] for item in objects}
    if set(mapping["pairs"].values()) != object_ids:
        raise IdentityMapError(t("identity_map.010"))
    return mapping


def snapshot_identity_map(session, previous: Optional[dict], targets) -> dict:
    from loopflow.features.model_data.identity import UUID_V4_RE
    from loopflow.foundation.usertext import OBJECT_ID_KEY, read_text

    pairs: Dict[str, str] = {}
    for rhino_id in targets:
        b = read_text(session, rhino_id, OBJECT_ID_KEY)
        if not b or not UUID_V4_RE.fullmatch(b):
            raise IdentityMapError(t("identity_map.013"))
        pairs[str(rhino_id)] = b
    if len(set(pairs.values())) != len(pairs):
        raise IdentityMapError(t("identity_map.011"))
    prior = previous["pairs"] if previous else {}
    for a, b in prior.items():
        if a in pairs and pairs[a] != b:
            raise IdentityMapError(t("identity_map.015") % a)
    used = set(previous["used_uuids"] if previous else ())
    for a, b in pairs.items():
        if a not in prior and b in used:
            raise IdentityMapError(t("identity_map.014"))
    return validate_map({"version": 1, "pairs": pairs, "used_uuids": sorted(used | set(pairs.values()))})
