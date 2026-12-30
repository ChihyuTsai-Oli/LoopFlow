# -*- coding: utf-8 -*-
"""LF_Extract_CP：把 Section 線稿複製成可編輯 Drawing。

依 1.x 顏色拆到 LoopFlow_Extract 子層，但辨識前次產出、寫 drawing_id
與來源索引，不靜默覆寫人工修改，也不解鎖無關圖層。
"""
from __future__ import annotations

import json
import uuid
from typing import Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from loopflow.features.dictionary.layer_paths import LAYER_PREFIX_2D, project_id_from_session
from loopflow.features.drawing import keys as drawing_keys
from loopflow.features.infuser.reader import load_published_registry
from loopflow.features.view.keys import SCHEMA_ID_KEY as VIEW_SCHEMA_ID_KEY
from loopflow.features.view.keys import VIEW_ID_KEY, VIEW_NAME_KEY, VIEW_SCHEMA_ID
from loopflow.features.view.register import is_view_host, match_clipping_planes, resolve_section_hint
from loopflow.foundation import results
from loopflow.foundation.usertext import OBJECT_ID_KEY, read_text
from loopflow.platform.rhino.session import EXTRACT_LAYER_ROOT, RhinoSession, run_guarded
from loopflow.features.tagger.binding import UUID_V4_RE, text
from loopflow.foundation.i18n import t

COMMAND_ID = "LF_Extract_CP"
STAGE = "extract_drawing"
ShowMessage = Callable[[str], None]
PickRoots = Callable[[RhinoSession, Sequence[str]], Optional[Sequence[str]]]
PickMode = Callable[[RhinoSession, Mapping], Optional[str]]


def _new_id() -> str:
    return str(uuid.uuid4())


def _norm(value) -> Optional[str]:
    raw = text(value)
    return raw.casefold() if raw else None


def _layer_kind(path: str) -> Optional[str]:
    terminal = str(path or "").rsplit("::", 1)[-1].upper()
    if "VISIBLE" in terminal:
        return drawing_keys.KIND_VISIBLE
    if "HATCH" in terminal:
        return drawing_keys.KIND_HATCH
    if "CURVE" in terminal:
        return drawing_keys.KIND_CURVE
    return None


def _is_extract_path(path: str) -> bool:
    text_path = str(path or "")
    return text_path == EXTRACT_LAYER_ROOT or text_path.startswith(EXTRACT_LAYER_ROOT + "::")


def _parent_name(path: str) -> str:
    return str(path or "").split("::", 1)[0]


def _is_text_dot(session: RhinoSession, object_id: str) -> bool:
    checker = getattr(session, "is_text_dot", None)
    return bool(callable(checker) and checker(object_id))


def _is_block(session: RhinoSession, object_id: str) -> bool:
    checker = getattr(session, "is_block_instance", None)
    return bool(callable(checker) and checker(object_id))


def _block_label(session: RhinoSession, object_id: str) -> Optional[str]:
    """圖塊對名。有物件名稱就用它，沒有才用圖塊定義名稱。"""
    if not _is_block(session, object_id):
        return None
    name = session.object_name(object_id)
    if name:
        return name
    definition = getattr(session, "block_definition_name", None)
    if callable(definition):
        return definition(object_id)
    return None


def _section_block_ids(session: RhinoSession, root: str) -> Tuple[str, ...]:
    """名稱與剖面根圖層完整相同的圖塊。`LF_立面` 不會用到 `LF_立面2`。"""
    needle = _norm(root)
    if needle is None:
        return ()
    found = []
    for object_id in session.iter_object_ids():
        if _norm(_block_label(session, object_id)) == needle:
            found.append(object_id)
    return tuple(found)


def _source_color(session: RhinoSession, object_id: str, path: str):
    color_fn = getattr(session, "object_display_color", None)
    color = color_fn(object_id) if callable(color_fn) else None
    if not color:
        color = getattr(session, "layer_color", lambda _path: None)(path)
    return color


def listed_section_roots(session: RhinoSession) -> Tuple[str, ...]:
    """可取出的剖面根圖層。`M2D` 是一般 2D 圖層，底下有 HATCH 也不算剖面。"""
    roots = []
    for path in session.layer_paths():
        if _is_extract_path(path):
            continue
        if _layer_kind(path) is None:
            continue
        root = str(path).split("::", 1)[0]
        if str(root).startswith("//") or _norm(root) == _norm(LAYER_PREFIX_2D):
            continue
        if root and root not in roots:
            roots.append(root)
    return tuple(roots)


def rgb_to_hex(rgb) -> str:
    values = tuple(int(item) for item in (rgb or (0, 0, 0))[:3])
    while len(values) < 3:
        values = values + (0,)
    return "#%02X%02X%02X" % values


def curve_layer_path(rgb) -> str:
    return drawing_keys.CURVE_LAYER_PREFIX + rgb_to_hex(rgb)


def target_layer_for(kind: str, rgb) -> str:
    if kind == drawing_keys.KIND_VISIBLE:
        return drawing_keys.LAYER_VISIBLE
    if kind == drawing_keys.KIND_HATCH:
        return drawing_keys.LAYER_HATCH
    return curve_layer_path(rgb)


def _parse_source_ids(raw) -> Tuple[str, ...]:
    cleaned = text(raw)
    if cleaned is None:
        return ()
    if cleaned.startswith("["):
        try:
            payload = json.loads(cleaned)
        except (TypeError, ValueError):
            payload = None
        if isinstance(payload, list):
            ids = []
            for item in payload:
                value = text(item)
                if value and value not in ids:
                    ids.append(value)
            return tuple(ids)
    return (cleaned,)


def source_object_ids(session: RhinoSession, object_id: str) -> Tuple[str, ...]:
    ids = []
    for key in (
        drawing_keys.SOURCE_OBJECT_IDS_KEY,
        "lf_source_object_id",
        OBJECT_ID_KEY,
        "SourceId",
    ):
        if key == OBJECT_ID_KEY:
            values = _parse_source_ids(read_text(session, object_id, OBJECT_ID_KEY))
        else:
            values = _parse_source_ids(session.get_object_user_text(object_id, key))
        for value in values:
            if value not in ids:
                ids.append(value)
        if ids:
            break
    extra = getattr(session, "clipping_drawing_source_ids", None)
    if callable(extra):
        for value in extra(object_id) or ():
            item = text(value)
            if item and item not in ids:
                ids.append(item)
    return tuple(ids)


def classify_sources(source_ids: Sequence[str]) -> Tuple[str, str, str]:
    unique = tuple(dict.fromkeys(text(item) for item in source_ids if text(item)))
    if not unique:
        return drawing_keys.STATE_UNINDEXED, "unindexed", drawing_keys.METHOD_LOOPFLOW
    if len(unique) == 1:
        method = (
            drawing_keys.METHOD_RHINO
            if UUID_V4_RE.match(unique[0].strip("{}").casefold())
            else drawing_keys.METHOD_LOOPFLOW
        )
        return drawing_keys.STATE_CURRENT, "indexed", method
    return drawing_keys.STATE_AMBIGUOUS, "ambiguous", drawing_keys.METHOD_LOOPFLOW


def listed_views(session: RhinoSession):
    views = []
    for object_id in session.iter_object_ids():
        schema = text(session.get_object_user_text(object_id, VIEW_SCHEMA_ID_KEY))
        if schema != VIEW_SCHEMA_ID and not is_view_host(session, object_id):
            continue
        view_id = text(session.get_object_user_text(object_id, VIEW_ID_KEY))
        if not view_id:
            continue
        views.append(
            {
                "frame_id": object_id,
                "view_id": view_id,
                "name": session.object_name(object_id) or "",
            }
        )
    return tuple(views)


def match_view_for_root(root: str, views: Sequence[Mapping]) -> results.Result:
    needle = _norm(root)
    if needle is None:
        return results.ok(STAGE, t("extract_cp.006"), details={"view": None})
    hits = [
        dict(view)
        for view in views
        if _norm(view.get("name")) == needle
    ]
    if len(hits) == 1:
        return results.ok(STAGE, t("extract_cp.007"), details={"view": hits[0]})
    if len(hits) > 1:
        return results.blocked(
            STAGE,
            t("extract_cp.015") % root,
            ("ambiguous_view",),
            command_id=COMMAND_ID,
            details={"root": root},
        )
    return results.ok(STAGE, t("extract_cp.001"), details={"view": None})


def is_drawing_element(session: RhinoSession, object_id: str) -> bool:
    schema = text(session.get_object_user_text(object_id, drawing_keys.SCHEMA_ID_KEY))
    return schema == drawing_keys.DRAWING_SCHEMA_ID


def previous_elements(
    session: RhinoSession,
    *,
    view_id: Optional[str],
    source_root: str,
) -> Tuple[str, ...]:
    found = []
    for object_id in session.iter_object_ids():
        if not is_drawing_element(session, object_id):
            continue
        layer = session.object_layer(object_id) or ""
        if not _is_extract_path(layer):
            continue
        stored_view = text(session.get_object_user_text(object_id, VIEW_ID_KEY))
        stored_root = text(
            session.get_object_user_text(object_id, drawing_keys.SOURCE_LAYER_ROOT_KEY)
        )
        if view_id and stored_view == view_id:
            found.append(object_id)
        # 先擷取再登記時，舊稿還沒有 View。呼叫端已排除根圖層對到多個 View。
        elif (not view_id or not stored_view) and _norm(stored_root) == _norm(source_root):
            found.append(object_id)
    return tuple(found)


def previous_is_modified(session: RhinoSession, object_ids: Sequence[str]) -> bool:
    for object_id in object_ids:
        state = text(
            session.get_object_user_text(object_id, drawing_keys.PROVENANCE_STATE_KEY)
        )
        status = text(
            session.get_object_user_text(object_id, drawing_keys.DRAWING_STATUS_KEY)
        )
        if state == drawing_keys.STATE_MODIFIED or status == drawing_keys.STATUS_MODIFIED:
            return True
    return False


def previous_drawings(session: RhinoSession, object_ids: Sequence[str]) -> Tuple[dict, ...]:
    """前次產出依 lf_drawing_id 分組：每份舊稿的編號、物件與是否人工修改。"""
    groups = {}
    order = []
    for object_id in object_ids:
        drawing_id = text(session.get_object_user_text(object_id, drawing_keys.DRAWING_ID_KEY)) or ""
        if drawing_id not in groups:
            groups[drawing_id] = []
            order.append(drawing_id)
        groups[drawing_id].append(object_id)
    found = []
    for index, drawing_id in enumerate(order, 1):
        ids = tuple(groups[drawing_id])
        found.append(
            {
                "index": index,
                "drawing_id": drawing_id,
                "ids": ids,
                "count": len(ids),
                "modified": previous_is_modified(session, ids),
            }
        )
    return tuple(found)


def _highlight(session: RhinoSession, object_ids: Sequence[str]) -> None:
    from loopflow.features.model_data.verify import select_only

    select_only(session, tuple(object_ids))


def _remove_created(session: RhinoSession, created: Sequence[str]) -> None:
    for object_id in created:
        try:
            session.delete_object(object_id)
        except Exception:
            pass


def _snapshot_layers(session: RhinoSession):
    snapshot = {}
    locked_fn = getattr(session, "layer_locked", None)
    visible_fn = getattr(session, "layer_visible", None)
    for path in session.layer_paths():
        snapshot[path] = {
            "locked": bool(locked_fn(path)) if callable(locked_fn) else False,
            "visible": bool(visible_fn(path)) if callable(visible_fn) else True,
        }
    return snapshot


def _restore_layers(session: RhinoSession, snapshot: Mapping[str, Mapping]) -> None:
    locked_fn = getattr(session, "set_layer_locked", None)
    visible_fn = getattr(session, "set_layer_visible", None)
    for path, state in snapshot.items():
        if not session.has_layer(path):
            continue
        if callable(locked_fn):
            locked_fn(path, bool(state.get("locked")))
        if callable(visible_fn):
            visible_fn(path, bool(state.get("visible")))


def _clear_object_user_text(session: RhinoSession, object_id: str) -> None:
    keys_fn = getattr(session, "object_user_text_keys", None)
    if not callable(keys_fn):
        return
    for key in tuple(keys_fn(object_id) or ()):
        session.set_object_user_text(object_id, str(key), "")


def _finish_copy(
    session: RhinoSession,
    new_id: Optional[str],
    source_id: str,
    *,
    target: str,
    drawing_id: str,
    view_id: Optional[str],
    source_root: str,
    revision,
    coverage: Dict[str, int],
    created: Optional[list] = None,
    failures: Optional[list] = None,
) -> bool:
    if not new_id:
        if failures is not None:
            failures.append(source_id)
        return False
    if created is not None:
        created.append(new_id)
    source_ids = source_object_ids(session, source_id)
    session.set_object_layer(new_id, target)
    reset = getattr(session, "reset_object_to_bylayer", None)
    if callable(reset):
        reset(new_id)
    section_name = None
    if target == drawing_keys.LAYER_TEXT:
        hint, _ = resolve_section_hint(session, (new_id,), ())
        if hint and len(match_clipping_planes(session, hint)) == 1:
            section_name = hint
    _clear_object_user_text(session, new_id)
    if section_name:
        session.set_object_user_text(new_id, VIEW_NAME_KEY, section_name)
    state, bucket, method = classify_sources(source_ids)
    coverage[bucket] = coverage.get(bucket, 0) + 1
    _write_element(
        session,
        new_id,
        drawing_id=drawing_id,
        view_id=view_id,
        source_root=source_root,
        revision=revision,
        source_ids=source_ids,
        state=state,
        method=method,
    )
    return True


def _copy_loose_text_dots(
    session: RhinoSession,
    root: str,
    *,
    copier,
    drawing_id: str,
    view_id: Optional[str],
    revision,
    coverage: Dict[str, int],
    created: Optional[list] = None,
    failures: Optional[list] = None,
) -> int:
    """複製剖面根圖層底下已散開的 Text Dot。圖塊裡的點由成員迴圈處理。"""
    prefix = root + "::"
    copied = 0
    ensured = False
    ids = tuple(session.iter_object_ids(include_hidden=True, include_locked=True))
    for object_id in ids:
        if _is_block(session, object_id) or not _is_text_dot(session, object_id):
            continue
        layer = str(session.object_layer(object_id) or "")
        if _is_extract_path(layer):
            continue
        if layer != root and not layer.startswith(prefix):
            continue
        if not ensured:
            _ensure_extract_layer(session, drawing_keys.LAYER_TEXT)
            ensured = True
        if _finish_copy(
            session,
            copier(object_id),
            object_id,
            target=drawing_keys.LAYER_TEXT,
            drawing_id=drawing_id,
            view_id=view_id,
            source_root=root,
            revision=revision,
            coverage=coverage,
            created=created,
            failures=failures,
        ):
            copied += 1
    return copied


def _ensure_extract_layer(session: RhinoSession, path: str, rgb=None) -> None:
    session.ensure_layer(path)
    if rgb is not None:
        setter = getattr(session, "set_layer_appearance", None)
        if callable(setter):
            setter(path, rgb)


def _registry_revision(session: RhinoSession):
    project_id = project_id_from_session(session)
    loaded = load_published_registry(
        project_id,
        document_path=session.document_path() if hasattr(session, "document_path") else None,
        command_id=COMMAND_ID,
    )
    if not loaded.ok:
        return None
    return loaded.details.get("registry_revision")


def _write_element(
    session: RhinoSession,
    object_id: str,
    *,
    drawing_id: str,
    view_id: Optional[str],
    source_root: str,
    revision,
    source_ids: Sequence[str],
    state: str,
    method: str,
) -> None:
    session.set_object_user_text(object_id, drawing_keys.SCHEMA_ID_KEY, drawing_keys.DRAWING_SCHEMA_ID)
    session.set_object_user_text(
        object_id, drawing_keys.SCHEMA_VERSION_KEY, drawing_keys.DRAWING_SCHEMA_VERSION
    )
    session.set_object_user_text(object_id, drawing_keys.DRAWING_ID_KEY, drawing_id)
    session.set_object_user_text(object_id, drawing_keys.DRAWING_ELEMENT_ID_KEY, _new_id())
    session.set_object_user_text(object_id, drawing_keys.SOURCE_LAYER_ROOT_KEY, source_root)
    session.set_object_user_text(object_id, drawing_keys.DRAWING_STATUS_KEY, drawing_keys.STATUS_GENERATED)
    session.set_object_user_text(object_id, drawing_keys.PROVENANCE_STATE_KEY, state)
    session.set_object_user_text(object_id, drawing_keys.PROVENANCE_METHOD_KEY, method)
    session.set_object_user_text(
        object_id,
        drawing_keys.SOURCE_OBJECT_IDS_KEY,
        json.dumps(list(source_ids), ensure_ascii=False),
    )
    if view_id:
        session.set_object_user_text(object_id, VIEW_ID_KEY, view_id)
    if revision not in (None, ""):
        session.set_object_user_text(object_id, drawing_keys.SOURCE_REVISION_KEY, str(revision))


def _resolve_target(session, root, previous, target):
    """取代對象：指定的那一份舊稿。回 (舊稿資料, None) 或 (None, 停止結果)。"""
    groups = previous_drawings(session, previous)
    if target is None:
        if len(groups) != 1:
            return None, results.blocked(
                STAGE,
                t("extract_cp.034") % root,
                ("replace_target_required",),
                command_id=COMMAND_ID,
                details={"root": root},
            )
        chosen = groups[0]
    else:
        chosen = next((item for item in groups if item["drawing_id"] == target), None)
        if chosen is None:
            return None, results.blocked(
                STAGE,
                t("extract_cp.034") % root,
                ("replace_target_required",),
                command_id=COMMAND_ID,
                details={"root": root},
            )
    if chosen["modified"]:
        return None, results.blocked(
            STAGE,
            t("extract_cp.024") % root,
            ("modified_drawing",),
            command_id=COMMAND_ID,
            details={"root": root},
        )
    return chosen, None


def extract_root(
    session: RhinoSession,
    root: str,
    *,
    mode: str,
    views: Sequence[Mapping],
    revision,
    target: Optional[str] = None,
) -> results.Result:
    """抽出一個剖面。取代時先複製整批新稿並核對，全部成功才刪除指定的那一份舊稿。"""
    matched = match_view_for_root(root, views)
    if not matched.ok:
        return matched
    view = (matched.details or {}).get("view")
    view_id = text((view or {}).get("view_id"))
    previous = previous_elements(session, view_id=view_id, source_root=root)
    drawing_id = None
    replaced = ()
    if previous:
        if mode == drawing_keys.MODE_SKIP:
            return results.ok(
                STAGE,
                t("extract_cp.021") % root,
                command_id=COMMAND_ID,
                details={"root": root, "mode": mode, "copied": 0, "coverage": {}},
            )
        if mode == drawing_keys.MODE_REPLACE:
            chosen, stopped = _resolve_target(session, root, previous, target)
            if stopped is not None:
                return stopped
            drawing_id = chosen["drawing_id"] or None
            replaced = chosen["ids"]
        elif mode == drawing_keys.MODE_ADD:
            drawing_id = _new_id()
        else:
            return results.blocked(
                STAGE,
                t("extract_cp.022"),
                ("invalid_mode",),
                command_id=COMMAND_ID,
            )
    if not drawing_id:
        drawing_id = _new_id()

    copier = getattr(session, "copy_object", None)
    if not callable(copier):
        return results.failed(
            STAGE,
            t("extract_cp.023"),
            command_id=COMMAND_ID,
        )
    member_lister = getattr(session, "block_members", None)
    member_copier = getattr(session, "copy_block_member", None)
    section_blocks = _section_block_ids(session, root)
    if section_blocks and not (callable(member_lister) and callable(member_copier)):
        return results.failed(
            STAGE,
            t("extract_cp.023"),
            command_id=COMMAND_ID,
        )

    created = []
    failures = []
    coverage = {"indexed": 0, "unindexed": 0, "ambiguous": 0}
    try:
        copied = _copy_root(
            session,
            root,
            copier=copier,
            member_lister=member_lister,
            member_copier=member_copier,
            section_blocks=section_blocks,
            drawing_id=drawing_id,
            view_id=view_id,
            revision=revision,
            coverage=coverage,
            created=created,
            failures=failures,
        )
    except Exception as exc:
        _remove_created(session, created)
        return results.failed(
            STAGE,
            t("extract_cp.030") % (root, exc),
            command_id=COMMAND_ID,
            details={"root": root, "exception": str(exc)},
        )

    if mode == drawing_keys.MODE_REPLACE and replaced:
        if failures:
            _remove_created(session, created)
            return results.failed(
                STAGE,
                t("extract_cp.029") % (root, len(failures)),
                command_id=COMMAND_ID,
                details={"root": root, "failed": len(failures)},
            )
        if copied == 0:
            _remove_created(session, created)
            return results.blocked(
                STAGE,
                t("extract_cp.028") % root,
                ("empty_source",),
                command_id=COMMAND_ID,
                details={"root": root},
            )
        # 新稿全部成功才刪除指定的那一份舊稿；其他舊稿不動。
        for object_id in replaced:
            session.delete_object(object_id)

    return results.ok(
        STAGE,
        t("extract_cp.008") % (root, copied),
        command_id=COMMAND_ID,
        details={
            "root": root,
            "view_id": view_id,
            "drawing_id": drawing_id,
            "mode": mode,
            "copied": copied,
            "coverage": coverage,
            "replaced": len(replaced),
        },
    )


def _copy_root(
    session: RhinoSession,
    root: str,
    *,
    copier,
    member_lister,
    member_copier,
    section_blocks,
    drawing_id: str,
    view_id: Optional[str],
    revision,
    coverage: Dict[str, int],
    created: list,
    failures: list,
) -> int:
    _ensure_extract_layer(session, EXTRACT_LAYER_ROOT)
    _ensure_extract_layer(session, drawing_keys.LAYER_VISIBLE, drawing_keys.COLOR_VISIBLE)
    _ensure_extract_layer(session, drawing_keys.LAYER_HATCH, drawing_keys.COLOR_HATCH)
    copied = 0
    prefix = root + "::"
    for path in session.layer_paths():
        if path != root and not str(path).startswith(prefix):
            continue
        kind = _layer_kind(path)
        if kind is None:
            continue
        for object_id in session.objects_on_layer(path):
            if _is_block(session, object_id) or _is_text_dot(session, object_id):
                continue
            color = _source_color(session, object_id, path)
            target = target_layer_for(kind, color)
            if kind == drawing_keys.KIND_CURVE:
                _ensure_extract_layer(session, target, color)
            if _finish_copy(
                session,
                copier(object_id),
                object_id,
                target=target,
                drawing_id=drawing_id,
                view_id=view_id,
                source_root=root,
                revision=revision,
                coverage=coverage,
                created=created,
                failures=failures,
            ):
                copied += 1

    root_name = _norm(root)
    for instance_id in section_blocks:
        for member in member_lister(instance_id) or ():
            layer = str(member.get("layer") or "")
            if _norm(_parent_name(layer)) != root_name:
                continue
            kind = _layer_kind(layer)
            is_dot = bool(member.get("text_dot"))
            if kind is None and not is_dot:
                continue
            member_id = str(member.get("id") or "")
            if not member_id:
                continue
            if is_dot:
                target = drawing_keys.LAYER_TEXT
                _ensure_extract_layer(session, target)
            else:
                color = _source_color(session, member_id, layer)
                target = target_layer_for(kind, color)
                if kind == drawing_keys.KIND_CURVE:
                    _ensure_extract_layer(session, target, color)
            if _finish_copy(
                session,
                member_copier(instance_id, member_id),
                member_id,
                target=target,
                drawing_id=drawing_id,
                view_id=view_id,
                source_root=root,
                revision=revision,
                coverage=coverage,
                created=created,
                failures=failures,
            ):
                copied += 1

    copied += _copy_loose_text_dots(
        session,
        root,
        copier=copier,
        drawing_id=drawing_id,
        view_id=view_id,
        revision=revision,
        coverage=coverage,
        created=created,
        failures=failures,
    )
    return copied


def extract_drawings(
    session: RhinoSession,
    roots: Sequence[str],
    *,
    mode: str = drawing_keys.MODE_ADD,
    revision=None,
) -> results.Result:
    views = listed_views(session)
    notes = []
    total = {"copied": 0, "indexed": 0, "unindexed": 0, "ambiguous": 0, "skipped": 0}
    drawings = []
    for root in roots:
        outcome = extract_root(
            session, root, mode=mode, views=views, revision=revision
        )
        if not outcome.ok:
            return outcome
        details = outcome.details or {}
        copied = int(details.get("copied") or 0)
        total["copied"] += copied
        coverage = details.get("coverage") or {}
        for key in ("indexed", "unindexed", "ambiguous"):
            total[key] += int(coverage.get(key) or 0)
        if details.get("mode") == drawing_keys.MODE_SKIP:
            total["skipped"] += 1
        drawings.append(details)
        notes.append(outcome.message)
    incomplete = (total["unindexed"] + total["ambiguous"]) > 0
    return results.ok(
        STAGE,
        t("extract_cp.009") % total["copied"],
        command_id=COMMAND_ID,
        details={
            "counts": total,
            "drawings": drawings,
            "notes": notes,
            "coverage_incomplete": incomplete,
        },
    )


def _default_pick_roots(session: RhinoSession, roots: Sequence[str]) -> Optional[Sequence[str]]:
    from loopflow.platform.rhino.prompts import ask_checklist

    return ask_checklist(
        list(roots),
        t("extract_cp.002"),
        t("extract_cp.003"),
    )


def _default_pick_mode(_session: RhinoSession, info: Mapping) -> Optional[str]:
    from loopflow.platform.rhino.prompts import ask_popup_choice

    labels = [label for label, _mode in drawing_keys.mode_labels()]
    chosen = ask_popup_choice(
        t("extract_cp.010") % info.get("root"),
        labels,
        t("extract_cp.004"),
        default=labels[0],
    )
    if chosen is None:
        return None
    for label, mode in drawing_keys.mode_labels():
        if chosen == label:
            return mode
    return None


def _target_label(item: Mapping) -> str:
    return t("extract_cp.032") % (item.get("index"), item.get("count"), str(item.get("drawing_id") or "?")[:8])


def _default_pick_target(_session: RhinoSession, info: Mapping) -> Optional[str]:
    from loopflow.platform.rhino.prompts import ask_popup_choice

    items = list(info.get("drawings") or ())
    labels = [_target_label(item) for item in items]
    chosen = ask_popup_choice(
        t("extract_cp.031") % (info.get("root"), len(items)),
        labels,
        t("extract_cp.004"),
    )
    for label, item in zip(labels, items):
        if chosen == label:
            return item.get("drawing_id")
    return None


def _default_confirm_replace(_session: RhinoSession, info: Mapping) -> bool:
    from loopflow.platform.rhino.prompts import ask_yes_no

    return ask_yes_no(t("extract_cp.033") % (info.get("root"), info.get("count")))


def _summary(details: Mapping) -> str:
    counts = details.get("counts") or {}
    lines = [
        t("extract_cp.005"),
        t("extract_cp.011")
        % (counts.get("copied", 0), EXTRACT_LAYER_ROOT),
        t("extract_cp.012")
        % (
            counts.get("indexed", 0),
            counts.get("unindexed", 0),
            counts.get("ambiguous", 0),
        ),
    ]
    if details.get("coverage_incomplete"):
        lines.append(t("extract_cp.013"))
    if counts.get("skipped"):
        lines.append(t("extract_cp.016") % counts.get("skipped"))
    return "\n".join(lines)


def run_extract_cp(
    session: RhinoSession,
    *,
    pick_roots: Optional[PickRoots] = None,
    pick_mode: Optional[PickMode] = None,
    show_message: Optional[ShowMessage] = None,
    pick_target=None,
    confirm_replace=None,
) -> results.Result:
    """pick_target(session, info) 選要取代哪一份舊稿；confirm_replace(session, info) 反白後確認。"""
    if session is None:
        return results.failed(STAGE, t("extract_cp.014"), command_id=COMMAND_ID)

    def _action(current: RhinoSession) -> results.Result:
        if current.is_layout_active():
            return results.blocked(
                STAGE,
                t("extract_cp.017"),
                ("layout_active",),
                command_id=COMMAND_ID,
            )
        roots = listed_section_roots(current)
        if not roots:
            return results.blocked(
                STAGE,
                t("extract_cp.018"),
                ("missing_section_layers",),
                command_id=COMMAND_ID,
            )
        picker = pick_roots or _default_pick_roots
        selected = picker(current, roots)
        if selected is None:
            return results.cancelled(STAGE, t("extract_cp.019"), command_id=COMMAND_ID)
        wanted = [name for name in selected if name in roots]
        if not wanted:
            return results.cancelled(STAGE, t("extract_cp.020"), command_id=COMMAND_ID)

        views = listed_views(current)
        modes = {}
        targets = {}
        chooser = pick_mode or _default_pick_mode
        target_picker = pick_target or _default_pick_target
        confirmer = confirm_replace or _default_confirm_replace
        for root in wanted:
            matched = match_view_for_root(root, views)
            if not matched.ok:
                return matched
            view = (matched.details or {}).get("view")
            view_id = text((view or {}).get("view_id"))
            previous = previous_elements(current, view_id=view_id, source_root=root)
            if not previous:
                modes[root] = drawing_keys.MODE_ADD
                continue
            chosen = chooser(
                current,
                {
                    "root": root,
                    "view_id": view_id,
                    "count": len(previous),
                    "modified": previous_is_modified(current, previous),
                },
            )
            if chosen is None:
                return results.cancelled(STAGE, t("extract_cp.019"), command_id=COMMAND_ID)
            modes[root] = chosen
            if chosen != drawing_keys.MODE_REPLACE:
                continue
            groups = previous_drawings(current, previous)
            replaceable = [item for item in groups if not item["modified"]]
            if not replaceable:
                return results.blocked(
                    STAGE,
                    t("extract_cp.024") % root,
                    ("modified_drawing",),
                    command_id=COMMAND_ID,
                    details={"root": root},
                )
            if len(replaceable) == 1:
                target = replaceable[0]
            else:
                picked = target_picker(
                    current,
                    {
                        "root": root,
                        "drawings": tuple(
                            {key: item[key] for key in ("index", "drawing_id", "count")}
                            for item in replaceable
                        ),
                    },
                )
                if picked is None:
                    return results.cancelled(STAGE, t("extract_cp.019"), command_id=COMMAND_ID)
                target = next((item for item in replaceable if item["drawing_id"] == picked), None)
                if target is None:
                    return results.blocked(
                        STAGE,
                        t("extract_cp.024") % root,
                        ("modified_drawing",),
                        command_id=COMMAND_ID,
                        details={"root": root},
                    )
            # 取代前反白目標、顯示件數，並提醒手改線條會一起刪除。
            _highlight(current, target["ids"])
            if not confirmer(
                current,
                {"root": root, "drawing_id": target["drawing_id"], "count": target["count"]},
            ):
                _highlight(current, ())
                return results.cancelled(STAGE, t("extract_cp.019"), command_id=COMMAND_ID)
            targets[root] = target["drawing_id"]

        layer_snapshot = _snapshot_layers(current)
        revision = _registry_revision(current)
        copied_total = {
            "copied": 0,
            "indexed": 0,
            "unindexed": 0,
            "ambiguous": 0,
            "skipped": 0,
        }
        drawings = []
        try:
            for root in wanted:
                outcome = extract_root(
                    current,
                    root,
                    mode=modes[root],
                    views=views,
                    revision=revision,
                    target=targets.get(root),
                )
                if not outcome.ok:
                    return outcome
                details = outcome.details or {}
                copied_total["copied"] += int(details.get("copied") or 0)
                coverage = details.get("coverage") or {}
                for key in ("indexed", "unindexed", "ambiguous"):
                    copied_total[key] += int(coverage.get(key) or 0)
                if details.get("mode") == drawing_keys.MODE_SKIP:
                    copied_total["skipped"] += 1
                drawings.append(details)
        finally:
            _restore_layers(current, layer_snapshot)

        incomplete = (copied_total["unindexed"] + copied_total["ambiguous"]) > 0
        payload = {
            "counts": copied_total,
            "drawings": drawings,
            "coverage_incomplete": incomplete,
        }
        message = _summary(payload)
        if callable(show_message):
            show_message(message)
        return results.ok(STAGE, message, command_id=COMMAND_ID, details=payload)

    return run_guarded(session, _action, command_id=COMMAND_ID)
