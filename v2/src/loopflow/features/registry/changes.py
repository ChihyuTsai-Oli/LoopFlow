# -*- coding: utf-8 -*-
"""發布前比對原有與這次的物件 UUID（決定 B）。只計算，不寫檔、不彈窗。"""
from __future__ import annotations

from typing import Mapping, Optional

# 原有 UUID 消失達這個比例就要另外確認。初始門檻，日後可調整。
MASS_REMOVAL_RATIO = 0.5

KIND_NORMAL = "normal"
KIND_EMPTIED = "emptied"
KIND_MASS_REMOVAL = "mass_removal"
KIND_SOURCE_CHANGED = "source_changed"
KIND_SOURCE_RENAMED = "source_renamed"
KIND_SOURCE_UNRECORDED = "source_unrecorded"

# 需要使用者確認的情況；其餘非 normal 的情況一律停止。
CONFIRM_KINDS = (KIND_MASS_REMOVAL, KIND_SOURCE_RENAMED, KIND_SOURCE_UNRECORDED)
STOP_KINDS = (KIND_EMPTIED, KIND_SOURCE_CHANGED)

# 決定 C：發布來源檔名記在 Registry extension。
SOURCE_KEY = "publish_source_v1"


def recorded_source(payload: Optional[Mapping]) -> Optional[str]:
    if not isinstance(payload, Mapping):
        return None
    extension = payload.get("extension")
    if not isinstance(extension, Mapping):
        return None
    record = extension.get(SOURCE_KEY)
    if not isinstance(record, Mapping):
        return None
    name = record.get("filename")
    return name if isinstance(name, str) and name.strip() else None


def object_ids(payload: Optional[Mapping]) -> set:
    if not isinstance(payload, Mapping):
        return set()
    found = set()
    for item in payload.get("objects") or ():
        if isinstance(item, Mapping) and item.get("object_id"):
            found.add(str(item.get("object_id")))
    return found


def summarize_changes(previous: Optional[Mapping], new: Mapping, *, source: str = "") -> dict:
    """回傳新增、保留、移除件數與判斷結果。

    原本有物件、這次 0 件 → emptied（停止）；
    來源與紀錄不同，且原有 UUID 消失 MASS_REMOVAL_RATIO 以上 → source_changed（停止）；
    舊 Registry 沒有來源紀錄，且原有 UUID 消失 MASS_REMOVAL_RATIO 以上
    → source_unrecorded（列出後詢問，可選擇繼續；2026-12-21 使用者決定）；
    同一來源、原有 UUID 消失 MASS_REMOVAL_RATIO 以上 → mass_removal（另外確認）；
    來源檔名改了但物件仍相符 → source_renamed（確認後更新來源紀錄）；
    其他 → normal（只顯示件數）。
    """
    before = object_ids(previous)
    after = object_ids(new)
    kept = before & after
    removed = before - after
    added = after - before
    ratio = (len(removed) / float(len(before))) if before else 0.0
    mass = bool(before) and ratio >= MASS_REMOVAL_RATIO
    previous_source = recorded_source(previous)
    source_differs = (
        previous is not None
        and bool(source)
        and (previous_source is None or previous_source.lower() != source.lower())
    )
    if before and not after:
        kind = KIND_EMPTIED
    elif source_differs and mass and previous_source is None:
        kind = KIND_SOURCE_UNRECORDED
    elif source_differs and mass:
        kind = KIND_SOURCE_CHANGED
    elif mass:
        kind = KIND_MASS_REMOVAL
    elif source_differs and previous_source is not None:
        kind = KIND_SOURCE_RENAMED
    else:
        kind = KIND_NORMAL
    return {
        "previous_source": previous_source,
        "removed_ids": sorted(removed),
        "kind": kind,
        "previous": len(before),
        "current": len(after),
        "added": len(added),
        "kept": len(kept),
        "removed": len(removed),
        "removed_percent": int(round(ratio * 100)),
        "source": source,
    }
