# -*- coding: utf-8 -*-
"""LF_Anchor_Frame：在 2D 模型空間登記 View。寫固定 transform，不射線。"""
from __future__ import annotations

import re
import uuid
from typing import Callable, Optional, Sequence

from loopflow.features.view.keys import (
    ANCHOR_COLOR,
    ANCHOR_LAYER,
    CLIPPING_PLANE_ID_KEY,
    DEFAULT_OFFSET,
    DETAIL_ID_KEY,
    FRAME_OFFSET_KEY,
    INVERT_Y,
    LEGACY_ROLE_KEY,
    LEGACY_ROLE_VALUE,
    MIRROR_KEYWORDS,
    SCHEMA_ID_KEY,
    SCHEMA_VERSION_KEY,
    VIEW_ID_KEY,
    VIEW_NAME_KEY,
    VIEW_SCHEMA_ID,
    VIEW_SCHEMA_VERSION,
    VIEW_TRANSFORM_KEY,
)
from loopflow.features.view.transform import (
    bbox_center_2d,
    bbox_center_local,
    build_transform,
    encode_transform,
    transform_ok,
)
from loopflow.foundation import results
from loopflow.platform.rhino.session import RhinoSession, run_guarded
from loopflow.foundation.i18n import t

COMMAND_ID = "LF_Anchor_Frame"
UUID_V4_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)
PickSelection = Callable[[RhinoSession], Optional[Sequence[str]]]
AskOffset = Callable[[RhinoSession], Optional[float]]
AskCeilingProjection = Callable[[RhinoSession], Optional[float]]


def _text(value) -> Optional[str]:
    if value in (None, ""):
        return None
    text = str(value).strip()
    return text or None


def _new_id() -> str:
    return str(uuid.uuid4())


def is_view_host(session: RhinoSession, object_id: str) -> bool:
    schema = _text(session.get_object_user_text(object_id, SCHEMA_ID_KEY))
    if schema == VIEW_SCHEMA_ID:
        return True
    role = _text(session.get_object_user_text(object_id, LEGACY_ROLE_KEY))
    return role == LEGACY_ROLE_VALUE


def mirror_scale(hint: str) -> float:
    upper = hint.upper()
    for keyword in MIRROR_KEYWORDS:
        if keyword.upper() in upper:
            return -1.0
    return 1.0


def unique_named_records(hint: str, records: Sequence, get_name) -> tuple:
    """先完整名稱（不分大小寫）。較長名稱須在提示字後接空白或符號。"""
    needle = (hint or "").strip().casefold()
    if not needle:
        return ()
    indexed = []
    for record in records:
        name = str(get_name(record) or "").strip().casefold()
        indexed.append((record, name))
    exact = tuple(record for record, name in indexed if name == needle)
    if exact:
        return exact
    pattern = re.compile(re.escape(needle) + r"(?=[\W_])")
    return tuple(record for record, name in indexed if pattern.search(name))


def match_clipping_planes(session: RhinoSession, hint: str):
    return unique_named_records(
        hint,
        session.iter_clipping_plane_ids(),
        lambda cp_id: session.object_name(cp_id) or "",
    )


def section_block_name(session: RhinoSession, object_id: str) -> Optional[str]:
    """圖塊先用物件名稱，沒有再用定義名稱。不是圖塊則沒有名稱。"""
    if not session.is_block_instance(object_id):
        return None
    return _text(session.object_name(object_id)) or _text(session.block_definition_name(object_id))


def matching_user_text_keys(session: RhinoSession, object_id: str) -> tuple:
    """UserText 鍵名能唯一對上 Clipping Plane 的那些鍵。不看鍵的值。"""
    found = []
    for key in session.object_user_text_keys(object_id):
        name = _text(key)
        if name and len(match_clipping_planes(session, name)) == 1:
            found.append(name)
    return tuple(found)


def resolve_section_hint(session: RhinoSession, dots: Sequence[str], geom: Sequence[str]):
    """三種對名只採用一種。回傳 (hint, reason)；reason 為 None 代表可以再對剖面。"""
    if len(dots) > 1:
        return None, "ambiguous_text_dot"
    if len(dots) == 1:
        displayed = session.text_dot_text(dots[0])
        if displayed and match_clipping_planes(session, displayed):
            return displayed, None
        from loopflow.features.drawing.keys import DRAWING_SCHEMA_ID

        if session.get_object_user_text(dots[0], SCHEMA_ID_KEY) == DRAWING_SCHEMA_ID:
            saved = _text(session.get_object_user_text(dots[0], VIEW_NAME_KEY))
            if saved and match_clipping_planes(session, saved):
                return saved, None
        keys = matching_user_text_keys(session, dots[0])
        if len(keys) == 1:
            return keys[0], None
        if len(keys) > 1:
            return None, "ambiguous_text_dot"
        if not displayed:
            return None, "missing_text_dot"
        return displayed, None
    names = []
    for object_id in geom:
        name = section_block_name(session, object_id)
        if name:
            names.append(name)
    if len(names) == 1:
        return names[0], None
    if len(names) > 1:
        return None, "ambiguous_text_dot"
    return None, "missing_text_dot"


def split_selection(session: RhinoSession, selected_ids: Sequence[str]):
    dots = []
    hosts = []
    geom = []
    for object_id in selected_ids:
        if session.is_text_dot(object_id):
            dots.append(object_id)
        elif is_view_host(session, object_id):
            hosts.append(object_id)
        else:
            geom.append(object_id)
    return tuple(dots), tuple(hosts), tuple(geom)


def _offset_rectangle(box, offset: float):
    min_x, min_y, min_z, max_x, max_y, _max_z = box
    return (
        (min_x - offset, min_y - offset, min_z),
        (max_x + offset, min_y - offset, min_z),
        (max_x + offset, max_y + offset, min_z),
        (min_x - offset, max_y + offset, min_z),
    )


def write_frame_offset(session: RhinoSession, frame_id: str, offset: float) -> None:
    """記住畫框時的外擴，Anchor Update 直接沿用。"""
    session.set_object_user_text(frame_id, FRAME_OFFSET_KEY, "%.10g" % float(offset))


def _write_view_usertext(
    session: RhinoSession,
    frame_id: str,
    *,
    view_id: str,
    clipping_plane_id: str,
    transform_payload: dict,
    hint: str,
    detail_id: Optional[str],
) -> None:
    session.set_object_name(frame_id, hint)
    session.set_object_layer(frame_id, ANCHOR_LAYER)
    session.set_object_user_text(frame_id, VIEW_ID_KEY, view_id)
    session.set_object_user_text(frame_id, SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
    session.set_object_user_text(frame_id, SCHEMA_VERSION_KEY, VIEW_SCHEMA_VERSION)
    session.set_object_user_text(frame_id, CLIPPING_PLANE_ID_KEY, clipping_plane_id)
    session.set_object_user_text(frame_id, VIEW_NAME_KEY, hint)
    session.set_object_user_text(frame_id, VIEW_TRANSFORM_KEY, encode_transform(transform_payload))
    if detail_id:
        session.set_object_user_text(frame_id, DETAIL_ID_KEY, detail_id)


def register_view(
    session: RhinoSession,
    selected_ids: Sequence[str],
    offset: float,
    *,
    detail_id: Optional[str] = None,
    scale_x: Optional[float] = None,
) -> results.Result:
    """依選取寫入 View。測試可直接呼叫，不經選取。"""
    dots, hosts, geom = split_selection(session, selected_ids)
    hint, reason = resolve_section_hint(session, dots, geom)
    # 空白 Text Dot 且沒有對得上的鍵，落到下面的 005。其餘缺名稱或多名稱用 004。
    blank_dot = reason == "missing_text_dot" and len(dots) == 1
    if reason in ("missing_text_dot", "ambiguous_text_dot") and not blank_dot:
        return results.blocked(
            "register_view",
            t("anchor_frame.004"),
            (reason,),
            command_id=COMMAND_ID,
            details={"text_dot_count": len(dots)},
        )
    if hint is None:
        return results.blocked(
            "register_view",
            t("anchor_frame.005"),
            ("missing_text_dot",),
            command_id=COMMAND_ID,
        )
    if len(hosts) > 1:
        return results.blocked(
            "register_view",
            t("anchor_frame.006"),
            ("ambiguous_host",),
            command_id=COMMAND_ID,
            details={"host_count": len(hosts)},
        )
    source_ids = geom if geom else hosts
    if not source_ids:
        return results.blocked(
            "register_view",
            t("anchor_frame.007"),
            ("missing_geometry",),
            command_id=COMMAND_ID,
        )
    if any(session.is_empty_block(object_id) for object_id in source_ids):
        return results.blocked(
            "register_view",
            t("anchor_update.012") % hint,
            ("empty_section",),
            command_id=COMMAND_ID,
        )
    box = session.objects_bbox(source_ids)
    if not box:
        return results.blocked(
            "register_view",
            t("anchor_frame.008"),
            ("missing_geometry",),
            command_id=COMMAND_ID,
        )
    hits = match_clipping_planes(session, hint)
    if not hits:
        return results.blocked(
            "register_view",
            t("anchor_frame.011") % hint,
            ("missing_clipping_plane",),
            command_id=COMMAND_ID,
            details={"hint": hint},
        )
    if len(hits) > 1:
        return results.blocked(
            "register_view",
            t("anchor_frame.012") % (hint, len(hits)),
            ("ambiguous_clipping_plane",),
            command_id=COMMAND_ID,
            details={"hint": hint, "clipping_plane_ids": list(hits)},
        )
    cp_id = hits[0]
    linked = tuple(
        oid for oid in session.iter_object_ids(include_hidden=True, include_locked=True)
        if _text(session.get_object_user_text(oid, CLIPPING_PLANE_ID_KEY)) == cp_id
        and is_view_host(session, oid)
    )
    if len(linked) > 1 or (linked and hosts and linked != hosts):
        return results.blocked(
            "register_view", t("anchor_frame.017"), ("ambiguous_host",),
            command_id=COMMAND_ID,
        )
    hosts = linked or hosts
    plane = session.clipping_plane_plane(cp_id)
    section_box = session.clipping_plane_section_bbox_local(cp_id)
    origin_2d = bbox_center_2d(box)
    origin_3d_local = bbox_center_local(section_box)
    if plane is None or origin_2d is None or origin_3d_local is None:
        return results.blocked(
            "register_view",
            t("anchor_frame.009"),
            ("missing_section_intersection",),
            command_id=COMMAND_ID,
            details={"clipping_plane_id": cp_id},
        )
    payload = build_transform(
        origin_2d=origin_2d,
        origin_3d_local=origin_3d_local,
        scale_x=mirror_scale(hint) if scale_x is None else scale_x,
        scale_y=-1.0 if INVERT_Y else 1.0,
        plane=plane,
    )
    if not transform_ok(payload):
        return results.failed(
            "register_view",
            t("anchor_frame.010"),
            command_id=COMMAND_ID,
        )
    if linked and geom and not session.replace_closed_polyline(
        linked[0], _offset_rectangle(box, float(offset))
    ):
        return results.failed("register_view", t("anchor_frame.018"), command_id=COMMAND_ID)
    session.ensure_layer(ANCHOR_LAYER)
    session.set_layer_appearance(ANCHOR_LAYER, ANCHOR_COLOR)
    created = False
    if hosts:
        frame_id = hosts[0]
        existing = _text(session.get_object_user_text(frame_id, VIEW_ID_KEY))
        view_id = existing if existing and UUID_V4_RE.match(existing) else _new_id()
    else:
        frame_id = session.add_closed_polyline(
            _offset_rectangle(box, float(offset)),
            layer=ANCHOR_LAYER,
            name=hint,
        )
        created = True
        view_id = _new_id()
    try:
        _write_view_usertext(
            session,
            frame_id,
            view_id=view_id,
            clipping_plane_id=cp_id,
            transform_payload=payload,
            hint=hint,
            detail_id=_text(detail_id),
        )
        # 只選框、沒有重畫時，框仍是原來的外擴，不改紀錄。
        if created or (linked and geom):
            write_frame_offset(session, frame_id, offset)
    except Exception:
        if created:
            session.delete_object(frame_id)
        raise
    return results.ok(
        "register_view",
        t("anchor_frame.002"),
        command_id=COMMAND_ID,
        details={
            "frame_id": frame_id,
            "view_id": view_id,
            "clipping_plane_id": cp_id,
            "upgraded": bool(hosts),
            "created": created,
        },
    )


def _default_pick(session: RhinoSession) -> Optional[Sequence[str]]:
    from loopflow.platform.rhino.prompts import pick_anchor_selection

    return pick_anchor_selection()


def _default_offset(_session: RhinoSession) -> Optional[float]:
    from loopflow.platform.rhino.prompts import ask_popup_real

    return ask_popup_real(t("anchor_frame.003"), DEFAULT_OFFSET, 0.0)


def _default_ceiling_projection(_session: RhinoSession) -> Optional[float]:
    from loopflow.platform.rhino.prompts import ask_ceiling_projection_choice

    manual = t("anchor_frame.015")
    reflected = t("anchor_frame.016")
    chosen = ask_ceiling_projection_choice(t("anchor_frame.014"), manual, reflected)
    return -1.0 if chosen == manual else 1.0 if chosen == reflected else None


def run_anchor_frame(
    session: RhinoSession,
    *,
    pick_selection: Optional[PickSelection] = None,
    ask_offset: Optional[AskOffset] = None,
    ask_ceiling_projection: Optional[AskCeilingProjection] = None,
) -> results.Result:
    """框選剖面物件與 Text Dot，再問 offset。Esc 取消不寫入。"""
    picker = pick_selection or _default_pick
    offsetter = ask_offset or _default_offset
    projection_picker = ask_ceiling_projection or _default_ceiling_projection

    def action(current: RhinoSession) -> results.Result:
        selected = picker(current)
        if not selected:
            return results.cancelled(
                "register_view",
                t("anchor_frame.013"),
                command_id=COMMAND_ID,
            )
        offset = offsetter(current)
        if offset is None:
            return results.cancelled(
                "register_view",
                t("anchor_frame.013"),
                command_id=COMMAND_ID,
            )
        dots, _hosts, geom = split_selection(current, selected)
        hint, _reason = resolve_section_hint(current, dots, geom)
        scale_x = None
        if hint and mirror_scale(hint) < 0:
            scale_x = projection_picker(current)
            if scale_x is None:
                return results.cancelled(
                    "register_view", t("anchor_frame.013"), command_id=COMMAND_ID
                )
        return register_view(current, selected, offset, scale_x=scale_x)

    return run_guarded(session, action, command_id=COMMAND_ID)
