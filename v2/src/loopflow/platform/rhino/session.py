# -*- coding: utf-8 -*-
"""Rhino session 契約與成功／取消／失敗的狀態還原。"""
from __future__ import annotations

import traceback
from typing import Callable, Optional, Protocol, Sequence, Tuple

from loopflow.foundation import results
from loopflow.platform.rhino.state import DocumentSnapshot, ObjectViewState
from loopflow.foundation.i18n import t


class RhinoSession(Protocol):
    def iter_object_ids(
        self,
        *,
        include_hidden: bool = True,
        include_locked: bool = True,
    ) -> Sequence[str]:
        ...

    def get_view_state(self, object_id: str) -> Optional[ObjectViewState]:
        ...

    def set_view_state(self, state: ObjectViewState) -> None:
        ...

    def document_modified(self) -> bool:
        ...

    def set_document_modified(self, value: bool) -> None:
        ...

    def document_user_text(self, key: str) -> Optional[str]:
        ...

    def set_document_user_text(self, key: str, value: str) -> None:
        ...

    def model_unit_system(self) -> str:
        ...

    def layer_paths(self) -> Sequence[str]:
        ...

    def has_layer(self, path: str) -> bool:
        ...

    def ensure_layer(self, path: str) -> bool:
        ...

    def delete_layer(self, path: str) -> None:
        ...

    def get_layer_user_text(self, path: str, key: str) -> Optional[str]:
        ...

    def set_layer_user_text(self, path: str, key: str, value: str) -> None:
        ...

    def set_layer_appearance(
        self,
        path: str,
        rgb: Sequence[int],
        material_name: Optional[str] = None,
    ) -> None:
        ...

    def set_layer_printable(self, path: str, printable: bool) -> None:
        ...

    def layer_printable(self, path: str) -> Optional[bool]:
        ...

    def set_layer_print_color(self, path: str, rgb: Sequence[int]) -> None:
        ...

    def layer_print_color(self, path: str) -> Optional[Sequence[int]]:
        ...

    def object_name(self, object_id: str) -> Optional[str]:
        ...

    def set_object_name(self, object_id: str, name: str) -> None:
        ...

    def object_layer(self, object_id: str) -> Optional[str]:
        ...

    def set_object_layer(self, object_id: str, path: str) -> None:
        ...

    def object_color_by_layer(self, object_id: str) -> bool:
        ...

    def set_object_color(self, object_id: str, rgb: Sequence[int]) -> None:
        ...

    def object_display_color(self, object_id: str):
        ...

    def reset_object_to_bylayer(self, object_id: str) -> None:
        ...

    def get_object_user_text(self, object_id: str, key: str) -> Optional[str]:
        ...

    def object_user_text_keys(self, object_id: str) -> Sequence[str]:
        ...

    def set_object_user_text(self, object_id: str, key: str, value: str) -> None:
        ...

    def objects_on_layer(self, path: str) -> Sequence[str]:
        ...

    def add_placeholder(self, *, layer: str, name: str) -> str:
        ...

    def delete_object(self, object_id: str) -> None:
        ...

    def is_closed_curve(self, object_id: str) -> bool:
        ...

    def curve_polygon(self, object_id: str) -> Optional[Sequence[Sequence[float]]]:
        ...

    def curve_elevation(self, object_id: str) -> Optional[float]:
        ...

    def is_model_object(self, object_id: str) -> bool:
        ...

    def object_bbox(self, object_id: str) -> Optional[Sequence[float]]:
        ...

    def object_outline(self, object_id: str) -> Optional[Sequence[Sequence[float]]]:
        """物件實際形狀投影到 XY 的點。取不到時回傳 None。"""
        ...

    def capture_active_view(self):
        """目前畫面的代號，交給 restore_active_view 還原。"""
        ...

    def restore_active_view(self, token) -> None:
        ...

    def activate_model_view(self) -> bool:
        ...

    def page_point_to_model(self, page_name: str, x: float, y: float):
        """Layout 紙面座標換成 2D 模型座標。不在任何 Detail 內時回傳 None。"""
        ...

    def has_object(self, object_id: str) -> bool:
        ...

    def is_local_object(self, object_id: str) -> bool:
        ...

    def is_block_instance(self, object_id: str) -> bool:
        ...

    def block_definition_name(self, object_id: str) -> Optional[str]:
        ...

    def is_empty_block(self, object_id: str) -> bool:
        """圖塊定義裡沒有任何物件。3D 參照卸下後，Rhino 會把剖面清成這樣。"""
        ...

    def insertion_point(self, object_id: str) -> Optional[Sequence[float]]:
        ...

    def shoot_ray_hits(self, origin, direction):
        ...

    def is_text_dot(self, object_id: str) -> bool:
        ...

    def text_dot_text(self, object_id: str) -> Optional[str]:
        ...

    def is_clipping_plane(self, object_id: str) -> bool:
        ...

    def iter_clipping_plane_ids(self) -> Sequence[str]:
        ...

    def clipping_plane_plane(self, object_id: str):
        ...

    def clipping_plane_section_bbox_local(self, object_id: str):
        ...

    def objects_bbox(self, object_ids: Sequence[str]):
        ...

    def add_closed_polyline(self, points, *, layer: str, name: str) -> str:
        ...

    def replace_closed_polyline(self, object_id: str, points) -> bool:
        ...

    def is_curve_or_hatch(self, object_id: str) -> bool:
        ...

    def zoom_to_object(self, object_id: str) -> None:
        ...

    def is_layout_active(self) -> bool:
        ...

    def current_layout_page_name(self) -> Optional[str]:
        ...

    def listed_layout_details(self) -> Sequence[dict]:
        ...

    def listed_layout_pages(self) -> Sequence[dict]:
        ...

    def objects_on_layout_page(self, page_name: str) -> Sequence[str]:
        ...

    def layout_page_size(self, page_name: str):
        ...

    def add_layout_page(self, name: str, width: float, height: float) -> Optional[str]:
        ...

    def delete_layout_page(self, page_name: str) -> bool:
        ...

    def copy_layout_page_objects(self, source_page: str, target_page: str):
        ...

    def rename_layout_page(self, page_name: str, new_name: str) -> bool:
        ...

    def detail_model_point(self, detail_id: str):
        ...

    def zoom_to_layout_detail(self, layout: str, detail_id: str) -> None:
        ...

    def activate_layout_page(self, page_name: str) -> bool:
        ...

    def zoom_to_layout_object(self, page_name: str, object_id: str) -> None:
        ...

    def is_point(self, object_id: str) -> bool:
        ...

    def point_xyz(self, object_id: str):
        ...

    def layout_page_name_of(self, object_id: str) -> Optional[str]:
        ...

    def add_text(
        self,
        content: str,
        point,
        *,
        layer: str,
        page_name: Optional[str] = None,
        height: float = 1.0,
        font: Optional[str] = None,
    ) -> str:
        ...

    def update_text(self, object_id: str, content: str, origin=None) -> bool:
        ...

    def text_font(self, object_id: str) -> Optional[str]:
        ...

    def set_text_font(self, object_id: str, font: str) -> None:
        ...

    def text_height(self, object_id: str) -> Optional[float]:
        ...

    def set_text_height(self, object_id: str, height: float) -> None:
        ...

    def document_path(self) -> Optional[str]:
        ...

    def snapshot(self) -> DocumentSnapshot:
        ...

    def restore(
        self,
        snapshot: DocumentSnapshot,
        *,
        restore_document_modified: bool,
    ) -> results.Result:
        ...


def capture_snapshot(session: RhinoSession) -> DocumentSnapshot:
    states = []
    for object_id in session.iter_object_ids(include_hidden=True, include_locked=True):
        name = session.object_name(object_id) or ""
        if name.startswith("DNA_REF_"):
            continue
        state = session.get_view_state(object_id)
        if state is not None:
            states.append(state)
    return DocumentSnapshot(objects=tuple(states), document_modified=session.document_modified())


def restore_snapshot(
    session: RhinoSession,
    snapshot: DocumentSnapshot,
    *,
    restore_document_modified: bool,
) -> results.Result:
    redraw = getattr(session, "set_redraw_enabled", None)
    if callable(redraw):
        redraw(False)
    try:
        missing = []
        for state in snapshot.objects:
            current = session.get_view_state(state.object_id)
            if current is None:
                missing.append(state.object_id)
                continue
            if current == state:
                continue
            session.set_view_state(state)
        if restore_document_modified:
            session.set_document_modified(snapshot.document_modified)
    finally:
        if callable(redraw):
            redraw(True)
    if missing:
        return results.failed(
            "restore",
            t("rhino.012") % len(missing),
            blocking=tuple(missing),
        )
    return results.ok("restore", t("rhino.010"))


def run_guarded(
    session: RhinoSession,
    action: Callable[[RhinoSession], results.Result],
    *,
    command_id: Optional[str] = None,
) -> results.Result:
    """執行動作後還原選取／鎖定／顯示／顏色。

    成功：保留文件 modified（指令可能已寫入資料）；允許刪除快照中的物件
    （例如 Refresh 精準刪舊目錄文字再重建）。
    取消、失敗、例外：連 modified 一併還原。
    """
    try:
        snapshot = capture_snapshot(session)
    except Exception as exc:
        return results.failed(
            "guarded_run",
            t("rhino.013") % exc,
            command_id=command_id,
            details={"exception": repr(exc), "traceback": traceback.format_exc()},
        )
    try:
        outcome = action(session)
    except Exception as exc:
        restore_snapshot(session, snapshot, restore_document_modified=True)
        return results.failed(
            "guarded_run",
            t("rhino.014") % exc,
            command_id=command_id,
            details={"exception": repr(exc), "traceback": traceback.format_exc()},
        )
    if not isinstance(outcome, results.Result):
        restore_snapshot(session, snapshot, restore_document_modified=True)
        return results.failed(
            "guarded_run",
            t("rhino.011"),
            command_id=command_id,
        )
    restored = restore_snapshot(
        session,
        snapshot,
        restore_document_modified=not outcome.ok,
    )
    if not restored.ok and not outcome.ok:
        return results.failed(
            "restore",
            restored.message,
            command_id=command_id,
            blocking=restored.blocking,
            details={"action_status": outcome.status},
        )
    return outcome


LOOPFLOW_LAYER_ROOT = "LoopFlow"
EXTRACT_LAYER_ROOT = "LoopFlow_Extract"


def is_loopflow_layer(path: str) -> bool:
    text = str(path or "")
    return text == LOOPFLOW_LAYER_ROOT or text.startswith(LOOPFLOW_LAYER_ROOT + "::")


def is_extract_layer(path: str) -> bool:
    text = str(path or "")
    return text == EXTRACT_LAYER_ROOT or text.startswith(EXTRACT_LAYER_ROOT + "::")


def is_section_or_extract_layer(path: str) -> bool:
    """Extract 產出或 Clipping Drawing 的 Visible／Hatch／Curve 子層。"""
    if is_extract_layer(path):
        return True
    terminal = str(path or "").rsplit("::", 1)[-1].upper()
    return "VISIBLE" in terminal or "HATCH" in terminal or "CURVE" in terminal


def is_section_cut_layer(path: str) -> bool:
    """剖面交線／填充（Hatch、Curve），不含 Visible 背景線。"""
    terminal = str(path or "").rsplit("::", 1)[-1].upper()
    if "VISIBLE" in terminal:
        return False
    return "HATCH" in terminal or "CURVE" in terminal


def loopflow_layer_chain(path: str) -> Tuple[str, ...]:
    if not is_loopflow_layer(path):
        return ()
    current = ""
    chain = []
    for index, part in enumerate(str(path).split("::")):
        current = part if index == 0 else current + "::" + part
        chain.append(current)
    return tuple(chain)


def silence_loopflow_layers(session: RhinoSession, path: str) -> None:
    """LoopFlow 與其子圖層一律不列印。建立任一子層時一併關掉既有同族圖層。"""
    if not is_loopflow_layer(path):
        return
    setter = getattr(session, "set_layer_printable", None)
    if not callable(setter):
        return
    for item in loopflow_layer_chain(path):
        setter(item, False)
    lister = getattr(session, "layer_paths", None)
    if not callable(lister):
        return
    for existing in lister() or ():
        if is_loopflow_layer(str(existing)):
            setter(str(existing), False)


def extract_layer_chain(path: str) -> Tuple[str, ...]:
    if not is_extract_layer(path):
        return ()
    current = ""
    chain = []
    for index, part in enumerate(str(path).split("::")):
        current = part if index == 0 else current + "::" + part
        chain.append(current)
    return tuple(chain)


EXTRACT_PRINT_BLACK = (0, 0, 0)
EXTRACT_PRINT_GRAY = (190, 190, 190)  # #BEBEBE


def extract_layer_print_color(path: str):
    """Visible／Hatch 列印灰，其餘 Extract 圖層列印黑。"""
    terminal = str(path or "").rsplit("::", 1)[-1]
    if terminal in ("Visible", "Hatch"):
        return EXTRACT_PRINT_GRAY
    return EXTRACT_PRINT_BLACK


def apply_extract_layer_print(session: RhinoSession, path: str) -> None:
    """LoopFlow_Extract 可列印（Default）。列印色：Visible／Hatch 灰，其餘黑。"""
    if not is_extract_layer(path):
        return
    printable = getattr(session, "set_layer_printable", None)
    color = getattr(session, "set_layer_print_color", None)
    targets = list(extract_layer_chain(path))
    lister = getattr(session, "layer_paths", None)
    if callable(lister):
        for existing in lister() or ():
            if is_extract_layer(str(existing)) and str(existing) not in targets:
                targets.append(str(existing))
    for item in targets:
        if callable(printable):
            printable(item, True)
        if callable(color):
            color(item, extract_layer_print_color(item))
