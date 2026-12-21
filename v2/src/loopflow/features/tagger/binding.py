# -*- coding: utf-8 -*-
"""Tag 身分與來源欄寫入。Grab／Laser／Index 共用；不寫 Infuser 顯示欄。"""
from __future__ import annotations

import re
import uuid
from typing import Optional

from loopflow.features.tagger.keys import (
    BINDING_MODE_KEY,
    HEALTH_STATE_KEY,
    HEALTH_STATE_STALE,
    LAST_SYNCED_REVISION_KEY,
    LAST_SYNCED_PROJECT_KEY,
    SOURCE_BLOCK_NAME_KEY,
    SOURCE_OBJECT_ID_KEY,
    TAG_ID_KEY,
    TARGET_LAYOUT_KEY,
    TARGET_SHEET_ID_KEY,
    TARGET_VIEW_ID_KEY,
    TEMPLATE_ID_KEY,
    TEMPLATE_VERSION_KEY,
)
from loopflow.features.tagger.templates import TagTemplate
from loopflow.platform.rhino.session import RhinoSession

UUID_V4_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)


def text(value) -> Optional[str]:
    if value in (None, ""):
        return None
    stripped = str(value).strip()
    return stripped or None


def canonical_uuid(value) -> Optional[str]:
    """去 `{}`、不分大小寫後核對 UUID v4。"""
    raw = text(value)
    if raw is None:
        return None
    folded = raw.strip("{}").casefold()
    return folded if UUID_V4_RE.match(folded) else None


def new_id() -> str:
    return str(uuid.uuid4())


def ensure_identity(
    session: RhinoSession,
    tag_id: str,
    template: TagTemplate,
    binding_mode: str,
) -> None:
    block_name = session.block_definition_name(tag_id) or template.template_id
    if text(session.get_object_user_text(tag_id, TAG_ID_KEY)) is None:
        session.set_object_user_text(tag_id, TAG_ID_KEY, new_id())
    session.set_object_user_text(tag_id, TEMPLATE_ID_KEY, block_name)
    session.set_object_user_text(tag_id, TEMPLATE_VERSION_KEY, "1")
    session.set_object_user_text(tag_id, BINDING_MODE_KEY, binding_mode)
    session.set_object_user_text(tag_id, HEALTH_STATE_KEY, "")


def _binding_values(session: RhinoSession, tag_id: str, keys) -> tuple:
    return tuple((text(session.get_object_user_text(tag_id, key)) or "").strip("{}").casefold() for key in keys)


def _mark_rebound(session: RhinoSession, tag_id: str, before: tuple, keys) -> None:
    """改綁到不同來源：清掉舊同步版次並標為過期，直到重新灌入（fc-08）。"""
    if _binding_values(session, tag_id, keys) == before:
        return
    session.set_object_user_text(tag_id, LAST_SYNCED_REVISION_KEY, "")
    session.set_object_user_text(tag_id, LAST_SYNCED_PROJECT_KEY, "")
    session.set_object_user_text(tag_id, HEALTH_STATE_KEY, HEALTH_STATE_STALE)


_OBJECT_KEYS = (SOURCE_OBJECT_ID_KEY,)
_BLOCK_KEYS = (SOURCE_BLOCK_NAME_KEY, SOURCE_OBJECT_ID_KEY)
_VIEW_KEYS = (TARGET_VIEW_ID_KEY, TARGET_LAYOUT_KEY, TARGET_SHEET_ID_KEY)


def write_object_binding(
    session: RhinoSession,
    tag_id: str,
    template: TagTemplate,
    object_uuid: str,
) -> None:
    before = _binding_values(session, tag_id, _OBJECT_KEYS)
    ensure_identity(session, tag_id, template, "object")
    session.set_object_user_text(tag_id, SOURCE_OBJECT_ID_KEY, object_uuid)
    session.set_object_user_text(tag_id, SOURCE_BLOCK_NAME_KEY, "")
    _mark_rebound(session, tag_id, before, _OBJECT_KEYS)


def write_block_binding(
    session: RhinoSession,
    tag_id: str,
    template: TagTemplate,
    block_name: str,
    instance_id: Optional[str] = None,
) -> None:
    before = _binding_values(session, tag_id, _BLOCK_KEYS)
    ensure_identity(session, tag_id, template, "block_name")
    session.set_object_user_text(tag_id, SOURCE_BLOCK_NAME_KEY, block_name)
    session.set_object_user_text(tag_id, SOURCE_OBJECT_ID_KEY, instance_id or "")
    _mark_rebound(session, tag_id, before, _BLOCK_KEYS)


def write_view_binding(
    session: RhinoSession,
    tag_id: str,
    template: TagTemplate,
    view_id: str,
    layout: Optional[str] = None,
    sheet_id: Optional[str] = None,
) -> None:
    """Index 綁定：寫 View、目標頁名與目標頁圖框的 sheet_id（fc-33，之後以 sheet_id 認頁）。"""
    before = _binding_values(session, tag_id, _VIEW_KEYS)
    ensure_identity(session, tag_id, template, "view")
    session.set_object_user_text(tag_id, TARGET_VIEW_ID_KEY, view_id)
    session.set_object_user_text(tag_id, TARGET_LAYOUT_KEY, text(layout) or "")
    session.set_object_user_text(tag_id, TARGET_SHEET_ID_KEY, canonical_uuid(sheet_id) or "")
    session.set_object_user_text(tag_id, SOURCE_OBJECT_ID_KEY, "")
    session.set_object_user_text(tag_id, SOURCE_BLOCK_NAME_KEY, "")
    _mark_rebound(session, tag_id, before, _VIEW_KEYS)
