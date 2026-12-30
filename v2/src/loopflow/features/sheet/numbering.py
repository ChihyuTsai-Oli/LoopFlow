# -*- coding: utf-8 -*-
"""Layout ID 的編號試算（共用）。只算不寫：每個現有 sheet_id 目前應有的系列、號碼與圖名（fc-19）。"""
from __future__ import annotations

from typing import Dict, Tuple

from loopflow.platform.rhino.session import RhinoSession


def expected_sheets(session: RhinoSession, catalog) -> Dict[str, Tuple[str, str, str]]:
    """{sheet_id: (series, sequence, drawing_name)}。跟 Layout ID 用同一套規則：只認 ** 起點，// 手動頁不佔連號。"""
    from loopflow.features.sheet.metadata import scan_layout_pages
    from loopflow.features.sheet.naming import load_naming_rules
    from loopflow.features.tagger.layout_id import build_sheet_rows

    rows, _skipped = build_sheet_rows(session, scan_layout_pages(session, catalog), load_naming_rules(session))
    expected = {}
    for row in rows:
        if not row.sheet_id:
            continue
        expected[row.sheet_id] = (
            str(row.plan.series or ""),
            str(row.plan.sequence or ""),
            str(row.plan.drawing_name or ""),
        )
    return expected


def expected_sheet_numbers(session: RhinoSession, catalog) -> Dict[str, Tuple[str, str]]:
    """{sheet_id: (series, sequence)}。只引用圖號的 Tag 用這個，不受圖名影響。"""
    return {sheet_id: item[:2] for sheet_id, item in expected_sheets(session, catalog).items()}
