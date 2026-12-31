# -*- coding: utf-8 -*-
"""唯讀的專案狀態。AI 靠這裡找到物件、空間、剖面、頁面與 Tag 的編號。"""
from __future__ import annotations

from typing import Optional

from loopflow.foundation.i18n import t

PARTS = ("objects", "spaces", "sections", "pages", "tags", "catalogs")


def _templates():
    from loopflow.features.tagger.templates import load_tag_templates

    loaded = load_tag_templates()
    return loaded.details["catalog"] if loaded.ok else None


def _flat_box(session, object_id):
    """紙面範圍 [左, 下, 右, 上]。"""
    box = session.object_bbox(object_id)
    return [round(value, 2) for value in (box[0], box[1], box[3], box[4])] if box else None


def bind_command(template_id: str) -> str:
    """這種 Tag 用哪個指令綁定。空字串表示不綁來源，由人填寫或自動帶圖號。"""
    from loopflow.features.tagger import keys

    for command, template_ids in (
        ("LFTaggerLaser", keys.LASER_OBJECT_TEMPLATE_IDS),
        ("LFTaggerGrab", keys.GRAB_TEMPLATE_IDS),
        ("LFTaggerIndex", keys.INDEX_TEMPLATE_IDS),
    ):
        if template_id in template_ids:
            return command
    return ""


def list_tags(session):
    """Layout 頁上的官方 Tag 圖塊。不含圖框。"""
    from loopflow.features.tagger.keys import (
        HEALTH_STATE_KEY,
        SOURCE_BLOCK_NAME_KEY,
        SOURCE_OBJECT_ID_KEY,
        TARGET_VIEW_ID_KEY,
        is_tag_locked,
    )

    templates = _templates()
    if templates is None:
        return ()
    rows = []
    for page in session.listed_layout_pages():
        for object_id in session.objects_on_layout_page(page["name"]):
            if not session.is_block_instance(object_id):
                continue
            block = session.block_definition_name(object_id) or ""
            template = templates.by_block_name(block)
            if template is None or template.role == "title_frame":
                continue
            source = next(
                filter(
                    None,
                    (
                        session.get_object_user_text(object_id, key)
                        for key in (SOURCE_OBJECT_ID_KEY, SOURCE_BLOCK_NAME_KEY, TARGET_VIEW_ID_KEY)
                    ),
                ),
                "",
            )
            health = session.get_object_user_text(object_id, HEALTH_STATE_KEY) or ""
            rows.append(
                {
                    "id": str(object_id),
                    "page": page["name"],
                    "block": block,
                    "box": _flat_box(session, object_id),
                    "template": template.template_id,
                    "bind": bind_command(template.template_id),
                    "bound": bool(source),
                    "source": source,
                    "locked": is_tag_locked(session, object_id),
                    "health": health if source or not health else "unbound",
                }
            )
    return tuple(rows)


def _objects(session):
    from loopflow.features.model_data.identity import iter_scan_targets
    from loopflow.features.model_data.space import SPACE_DISPLAY_KEY
    from loopflow.foundation.usertext import (
        DATA_REVISION_KEY,
        ELEVATION_DISPLAY_KEY,
        OBJECT_ID_KEY,
        read_text,
    )

    return tuple(
        {
            "id": str(oid),
            "layer": session.object_layer(oid) or "",
            "name": session.object_name(oid) or "",
            "uuid": read_text(session, oid, OBJECT_ID_KEY) or "",
            "space": read_text(session, oid, SPACE_DISPLAY_KEY) or "",
            "elevation": read_text(session, oid, ELEVATION_DISPLAY_KEY) or "",
            "revision": read_text(session, oid, DATA_REVISION_KEY) or "",
        }
        for oid in iter_scan_targets(session)
    )


def _spaces(session):
    from loopflow.features.model_data.placement import collect_spaces
    from loopflow.features.model_data.space import collect_level_frames

    _status, spaces = collect_spaces(session)
    return {
        "levels": tuple(
            {
                "id": str(frame.object_id),
                "kind": "FFL" if frame.prefer_ffl else "FL",
                "datum": frame.datum,
                "level_id": frame.level_id or "",
            }
            for frame in collect_level_frames(session)
        ),
        "spaces": tuple(
            {
                "id": str(space["object_id"]),
                "name": space["space_display"],
                "space_id": space["space_id"],
                "level_id": space["level_id"],
            }
            for space in spaces
        ),
    }


def _sections(session):
    from loopflow.features.drawing.extract import listed_section_roots
    from loopflow.features.view.keys import FRAME_OFFSET_KEY, VIEW_NAME_KEY
    from loopflow.features.view.register import section_block_name
    from loopflow.features.view.update import registered_frames

    planes = {session.object_name(oid) or "": str(oid) for oid in session.iter_clipping_plane_ids()}
    names = {name.casefold() for name in planes if name}
    return {
        "clipping_planes": tuple({"id": oid, "name": name} for name, oid in planes.items()),
        "section_layers": listed_section_roots(session),
        "section_blocks": tuple(
            {
                "id": str(oid),
                "name": section_block_name(session, oid),
                "empty": session.is_empty_block(oid),
            }
            for oid in session.iter_object_ids(include_hidden=True, include_locked=True)
            if session.is_block_instance(oid)
            and (section_block_name(session, oid) or "").casefold() in names
        ),
        "frames": tuple(
            {
                "id": str(oid),
                "name": session.get_object_user_text(oid, VIEW_NAME_KEY) or "",
                "offset": session.get_object_user_text(oid, FRAME_OFFSET_KEY) or "",
                "bbox": session.object_bbox(oid),
            }
            for oid in registered_frames(session)
        ),
    }


def _pages(session):
    from loopflow.features.tagger.index import (
        listed_details,
        resolve_view_for_detail,
        with_detail_labels,
    )
    from loopflow.features.view.keys import VIEW_NAME_KEY

    details = {}
    for row in with_detail_labels(listed_details(session)):
        view = resolve_view_for_detail(session, row)
        frame = view.details.get("frame_id") if view.ok else None
        details.setdefault(row.get("layout"), []).append(
            {
                "id": str(row.get("detail_id")),
                "label": row["label"],
                "section": (session.get_object_user_text(frame, VIEW_NAME_KEY) or "") if frame else "",
                "box": _flat_box(session, str(row.get("detail_id"))),
            }
        )
    return tuple(
        {"name": page["name"], "details": details.get(page["name"], [])}
        for page in session.listed_layout_pages()
    )


def _catalogs(session):
    from loopflow.features.catalog.catalog import catalog_choices

    return tuple({"id": cid, "name": name} for name, cid in catalog_choices(session).items())


_READERS = {
    "objects": _objects,
    "spaces": _spaces,
    "sections": _sections,
    "pages": _pages,
    "tags": list_tags,
    "catalogs": _catalogs,
}


def _registry(session, project):
    from loopflow.features.infuser.reader import load_published_registry

    if not project:
        return None
    loaded = load_published_registry(
        project, document_path=session.document_path(), command_id="LF_Data_Viewer"
    )
    return (loaded.details or {}).get("registry_revision") if loaded.ok else None


def overview(session, part: Optional[str] = None) -> dict:
    """不帶 part 時回傳摘要與各項數量；帶 part 時回傳該項明細。"""
    if part is not None:
        reader = _READERS.get(str(part))
        if reader is None:
            return {"ok": False, "message": t("ai.003") % (part, ", ".join(PARTS))}
        return {"ok": True, part: reader(session)}
    from loopflow.features.dictionary.layer_paths import project_id_from_session
    from loopflow.foundation.i18n import current_locale
    from loopflow.foundation.project_config import remembered_dictionary_filename
    from loopflow.foundation.version import PACKAGE_VERSION

    project = project_id_from_session(session)
    spaces = _spaces(session)
    sections = _sections(session)
    tags = list_tags(session)
    return {
        "ok": True,
        "version": PACKAGE_VERSION,
        "language": current_locale(),
        "document": session.document_path(),
        "project": project,
        "dictionary": remembered_dictionary_filename(session),
        "registry_revision": _registry(session, project),
        "active_page": session.current_layout_page_name(),
        "counts": {
            "objects": len(_objects(session)),
            "levels": len(spaces["levels"]),
            "spaces": len(spaces["spaces"]),
            "clipping_planes": len(sections["clipping_planes"]),
            "empty_sections": sum(1 for row in sections["section_blocks"] if row["empty"]),
            "frames": len(sections["frames"]),
            "pages": len(session.listed_layout_pages()),
            "tags": len(tags),
            "bound_tags": sum(1 for row in tags if row["bound"]),
        },
        "parts": PARTS,
    }
