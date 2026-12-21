# -*- coding: utf-8 -*-
"""發布前比對原有與這次的物件 UUID（決定 B）。只計算，不寫檔、不彈窗。"""
from __future__ import annotations

from typing import Mapping, Optional

# 原有 UUID 消失達這個比例就要另外確認。初始門檻，日後可調整。
MASS_REMOVAL_RATIO = 0.5

KIND_NORMAL = "normal"
KIND_EMPTIED = "emptied"
KIND_MASS_REMOVAL = "mass_removal"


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
    原有 UUID 消失 MASS_REMOVAL_RATIO 以上 → mass_removal（另外確認）；
    其他 → normal（只顯示件數）。
    """
    before = object_ids(previous)
    after = object_ids(new)
    kept = before & after
    removed = before - after
    added = after - before
    ratio = (len(removed) / float(len(before))) if before else 0.0
    if before and not after:
        kind = KIND_EMPTIED
    elif before and ratio >= MASS_REMOVAL_RATIO:
        kind = KIND_MASS_REMOVAL
    else:
        kind = KIND_NORMAL
    return {
        "kind": kind,
        "previous": len(before),
        "current": len(after),
        "added": len(added),
        "kept": len(kept),
        "removed": len(removed),
        "removed_percent": int(round(ratio * 100)),
        "source": source,
    }
