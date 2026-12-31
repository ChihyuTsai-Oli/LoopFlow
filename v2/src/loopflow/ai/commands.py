# -*- coding: utf-8 -*-
"""每個正式指令對應的無視窗執行方式。業務邏輯都在 features，這裡只轉交答案。"""
from __future__ import annotations

import contextlib
from dataclasses import dataclass
from typing import Callable, Optional, Tuple

from loopflow.ai.answers import Answers, option
from loopflow.foundation import results
from loopflow.foundation.i18n import t

STAGE = "dispatch"


@dataclass(frozen=True)
class Spec:
    name: str
    run: Callable
    answers: Tuple[str, ...] = ()
    keep: Tuple[str, ...] = ()


def _waiting(command_id: Optional[str] = None) -> results.Result:
    return results.cancelled(STAGE, t("ai.008"), command_id=command_id)


@contextlib.contextmanager
def _showing(session, page: Optional[str]):
    """切到指定 Layout 頁（None 為模型空間），結束後回到原本的畫面。"""
    before = session.capture_active_view()
    shown = session.activate_layout_page(page) if page else session.activate_model_view()
    try:
        yield shown
    finally:
        session.restore_active_view(before)


def _in_model(session, action) -> results.Result:
    if not session.is_layout_active():
        return action()
    with _showing(session, None):
        return action()


# ---------------------------------------------------------------- 可選項目


def _object_label(session, object_id: str) -> str:
    return " · ".join(
        text for text in (session.object_layer(object_id), session.object_name(object_id)) if text
    )


def _closed_curves(session):
    """還沒登記為高程框或空間框的封閉曲線。"""
    from loopflow.foundation.usertext import LEVEL_ID_KEY, SPACE_ID_KEY, read_text

    return tuple(
        option(oid, _object_label(session, oid))
        for oid in session.iter_curve_ids()
        if session.is_closed_curve(oid)
        and not (read_text(session, oid, LEVEL_ID_KEY) or read_text(session, oid, SPACE_ID_KEY))
    )


def _tags(session, template_ids):
    from loopflow.ai.overview import list_tags

    return tuple(
        option(row["id"], "%s · %s" % (row["page"], row["block"]), bound=row["bound"])
        for row in list_tags(session)
        if row["template"] in template_ids and not row["locked"]
    )


def _pages(session):
    return tuple(option(page["name"]) for page in session.listed_layout_pages())


def _workbooks(session):
    from loopflow.foundation.paths import export_dictionary_filename, resolve_project_folder

    located = resolve_project_folder(session)
    if not located.ok:
        return ()
    names = sorted(
        path.name for path in located.details["paths"].root.glob("*.xlsx")
        if not path.name.startswith("~$")
    )
    exports = {export_dictionary_filename(name) for name in names}
    return tuple(option(name) for name in names if name not in exports)


# ---------------------------------------------------------------- 3D


def _nexus_sync(session, answers: Answers, open_console) -> results.Result:
    """同步字典。還沒同步過的專案，兩題都要問；設定檔可能只有舊檔留下的名稱。"""
    from loopflow.features.dictionary.layer_paths import project_id_from_session
    from loopflow.foundation.project_config import remembered_dictionary_filename

    def ask_dictionary(_default=None):
        return answers.need("dictionary", t("nexus.031"), _workbooks(session))

    stored = project_id_from_session(session)
    prefix = answers.get("prefix")
    if not remembered_dictionary_filename(session):
        prefix = answers.need("prefix", t("nexus.030"), (option(stored),) if stored else ())
        if None in (prefix, ask_dictionary()):
            return _waiting("LF_Nexus")
    return open_console(
        session,
        step="sync_type_layers",
        show_message=answers.note,
        layer_prefix=prefix or stored,
        dictionary_filename=answers.get("dictionary"),
        ask_dictionary=ask_dictionary,
    )


def _nexus_level(session, answers: Answers, open_console) -> results.Result:
    kind = answers.choose("kind", t("nexus_metadata.034"), (option("FFL"), option("FL")))
    objects = answers.objects("objects", t("ai.010"), _closed_curves(session))
    datum = answers.need("datum", t("nexus_metadata.037"))
    if None in (kind, objects, datum):
        return _waiting("LF_Nexus")
    return open_console(
        session, step="level_boundary", level_kind=kind, object_ids=objects,
        datum=str(datum), isolate=False, show_message=answers.note,
    )


def _nexus_space(session, answers: Answers, open_console) -> results.Result:
    objects = answers.objects("objects", t("ai.010"), _closed_curves(session))
    name = answers.need("name", t("nexus_metadata.040"))
    if None in (objects, name):
        return _waiting("LF_Nexus")
    return open_console(
        session, step="space_boundary", object_ids=objects, space_name=str(name),
        isolate=False, show_message=answers.note,
    )


def _nexus_write(session, answers: Answers, open_console) -> results.Result:
    from loopflow.features.model_data.identity import conflict_message, iter_scan_targets

    if not answers.confirm("confirm", t("ai.011") % len(iter_scan_targets(session))):
        return _waiting("LF_Nexus")
    chosen = answers.get("spaces") or {}
    unresolved = []

    def ask_space(object_id, labels):
        rows = tuple(option(label) for label in labels)
        given = chosen.get(str(object_id)) if hasattr(chosen, "get") else None
        hit = answers.pick(rows, given) if given is not None else None
        if hit is None:
            unresolved.append(
                option(str(object_id), _object_label(session, object_id), spaces=list(labels))
            )
            return None
        return hit["value"]

    result = open_console(
        session,
        step="scan_apply_verify",
        identity_action="apply",
        show_message=answers.note,
        ask_space=ask_space,
        confirm_conflicts=lambda rows: answers.confirm(
            "new_identity", conflict_message(rows) + "\n" + t("nexus_metadata.079")
        ),
        choose_registry_action=lambda info: answers.choose(
            "registry",
            t("registry.076") % (info.get("old_project_id"), info.get("revision")),
            (option("reuse", t("registry.077")), option("new", t("registry.078"))),
        ),
    )
    if unresolved:
        answers.ask("spaces", t("ai.012"), unresolved)
    return result


def _nexus(session, answers: Answers) -> results.Result:
    from loopflow.features.project.console import open_console

    step = answers.choose(
        "step",
        t("ai.030"),
        (
            option("check", t("nexus.021")),
            option("sync", t("nexus.022")),
            option("level", t("nexus.023")),
            option("space", t("nexus.024")),
            option("write", t("nexus.025")),
            option("verify", t("nexus.026")),
        ),
    )
    if step is None:
        return _waiting("LF_Nexus")
    if step == "check":
        return open_console(session, step="open_check", show_message=answers.note)
    if step == "sync":
        return _nexus_sync(session, answers, open_console)
    if step == "level":
        return _nexus_level(session, answers, open_console)
    if step == "space":
        return _nexus_space(session, answers, open_console)
    if step == "write":
        return _nexus_write(session, answers, open_console)
    return open_console(
        session, step="scan_apply_verify", identity_action="verify", show_message=answers.note
    )


def _publish(session, answers: Answers) -> results.Result:
    from loopflow.features.dictionary.layer_paths import project_id_from_session
    from loopflow.features.registry.handoff import run_publish_exchange
    from loopflow.features.registry.publisher import change_question

    source = str(session.document_path() or "").replace("\\", "/").rsplit("/", 1)[-1]
    if not answers.confirm(
        "confirm", t("ai.013") % (project_id_from_session(session) or "?", source or "?")
    ):
        return _waiting("LF_Publish_Exchange")
    return run_publish_exchange(
        session,
        show_message=answers.note,
        confirm_foreign_lock=lambda owner: answers.confirm(
            "release_lock",
            t("registry.054")
            % ((owner or {}).get("host") or "?", (owner or {}).get("acquired_at") or "?"),
        ),
        confirm_changes=lambda summary: answers.confirm("accept_changes", change_question(summary)),
    )


def _export_layers(session, answers: Answers) -> results.Result:
    from loopflow.features.dictionary.export_command import run_export_type_layers

    return run_export_type_layers(session, show_message=answers.note)


def _open_workbook(kind_name: str):
    def action(session, _answers: Answers) -> results.Result:
        from loopflow.features.dictionary import open_workbook

        return open_workbook.open_workbook(session, kind=getattr(open_workbook, kind_name))

    return action


def _viewer(session, answers: Answers) -> results.Result:
    from loopflow.features.viewer.command import run_data_viewer

    objects = answers.objects("objects", t("ai.029"))
    if objects is None:
        return _waiting("LF_Data_Viewer")
    queue = list(objects)
    return run_data_viewer(
        session,
        pick_object=lambda _session: queue.pop(0) if queue else None,
        show_report=lambda _text: None,
        notify=answers.note,
    )


# ---------------------------------------------------------------- 剖面與圖面


def _anchor_frame(session, answers: Answers) -> results.Result:
    from loopflow.features.view.keys import DEFAULT_OFFSET
    from loopflow.features.view.register import run_anchor_frame

    signs = {"reflected": 1.0, "manual": -1.0}
    return _in_model(session, lambda: run_anchor_frame(
        session,
        pick_selection=lambda _s: answers.objects("objects", t("ai.027")),
        ask_offset=lambda _s: float(answers.get("offset", DEFAULT_OFFSET)),
        ask_ceiling_projection=lambda _s: signs.get(
            answers.choose(
                "ceiling",
                t("anchor_frame.014"),
                (option("reflected", t("anchor_frame.016")), option("manual", t("anchor_frame.015"))),
            )
        ),
    ))


def _anchor_update(session, _answers: Answers) -> results.Result:
    from loopflow.features.view.update import run_anchor_update

    return _in_model(session, lambda: run_anchor_update(session))


def _extract(session, answers: Answers) -> results.Result:
    from loopflow.features.drawing import keys as drawing_keys
    from loopflow.features.drawing.extract import run_extract_cp

    return _in_model(session, lambda: run_extract_cp(
        session,
        show_message=answers.note,
        pick_roots=lambda _s, roots: answers.choose_many(
            "sections", t("extract_cp.003"), tuple(option(root) for root in roots)
        ),
        pick_mode=lambda _s, info: answers.choose(
            "mode",
            t("extract_cp.010") % info.get("root"),
            tuple(option(mode, label) for label, mode in drawing_keys.mode_labels()),
        ),
        pick_target=lambda _s, info: answers.choose(
            "drawing",
            t("extract_cp.031") % (info.get("root"), len(info.get("drawings") or ())),
            tuple(
                option(item["drawing_id"], "%s/%s" % (item["index"], item["count"]))
                for item in info.get("drawings") or ()
            ),
        ),
        confirm_replace=lambda _s, info: answers.confirm(
            "confirm", t("extract_cp.033") % (info.get("root"), info.get("count"))
        ),
    ))


def _duplicate(session, answers: Answers) -> results.Result:
    from loopflow.features.sheet.duplicate import run_duplicate_layout

    return run_duplicate_layout(
        session,
        show_message=answers.note,
        pick_pages=lambda _s, names: answers.choose_many(
            "pages", t("ai.014"), tuple(option(name) for name in names)
        ),
        pick_count=lambda _s: answers.get("count", 1),
    )


def _layout_id(session, answers: Answers) -> results.Result:
    from loopflow.features.tagger.layout_id import run_tagger_layout_id

    unanswered = []

    def frames(names):
        given = answers.given.get("title_frames")
        if names and given is None:
            unanswered.append(True)
            answers.ask("title_frames", t("ai.015"), tuple(option(name) for name in names))
        return (given,) if isinstance(given, str) else tuple(given or ())

    def confirm(rows):
        table = [list(row) for row in rows]
        agreed = answers.confirm(
            "confirm", t("ai.016"),
            columns=[t("layout_id.002"), t("layout_id.003"), t("layout_id.004")], rows=table,
        )
        return agreed and not unanswered

    return run_tagger_layout_id(session, confirm=confirm, ask_register=frames)


# ---------------------------------------------------------------- Tag


def _grab(session, answers: Answers) -> results.Result:
    from loopflow.features.tagger.grab import run_tagger_grab
    from loopflow.features.tagger.keys import GRAB_TEMPLATE_IDS

    return run_tagger_grab(
        session,
        pick_tag=lambda _s: answers.object("tag", t("ai.017"), _tags(session, GRAB_TEMPLATE_IDS)),
        pick_source=lambda _s: answers.object("source", t("ai.018")),
    )


def _laser(session, answers: Answers) -> results.Result:
    from loopflow.features.tagger import laser
    from loopflow.features.tagger.keys import LASER_OBJECT_TEMPLATE_IDS

    def point(_session):
        given = answers.get("point")
        if given is not None:
            return tuple(float(value) for value in given) + (0.0,) * (3 - len(given))
        paper = answers.get("page_point")
        if paper is None:
            return answers.ask("point", t("ai.019"))
        page = answers.get("page") or session.layout_page_name_of(str(answers.get("tag")))
        found = session.page_point_to_model(page, float(paper[0]), float(paper[1]))
        return found or answers.ask("page_point", t("prompts.018"))

    def source(hits):
        if len(hits) == 1:
            return hits[0]
        rows = tuple(
            option(hit["object_id"], label) for hit, label in zip(hits, laser.choice_labels(hits))
        )
        picked = answers.choose("source", t("laser.005"), rows)
        return next((hit for hit in hits if hit["object_id"] == picked), None)

    def frame(current, frame_ids):
        labels = laser.numbered_labels([laser.frame_choice_label(current, fid) for fid in frame_ids])
        return answers.choose(
            "frame", t("laser.018"), tuple(option(fid, name) for fid, name in zip(frame_ids, labels))
        )

    return laser.run_tagger_laser(
        session,
        pick_tag=lambda _s: answers.object(
            "tag", t("ai.017"), _tags(session, LASER_OBJECT_TEMPLATE_IDS)
        ),
        pick_point=point,
        choose_hit=source,
        choose_frame=frame,
    )


def _index(session, answers: Answers) -> results.Result:
    from loopflow.features.tagger.index import run_tagger_index, with_detail_labels
    from loopflow.features.tagger.keys import INDEX_TEMPLATE_IDS

    tag = answers.object("tag", t("ai.017"), _tags(session, INDEX_TEMPLATE_IDS))
    if tag is None:
        return _waiting("LF_Tagger_Index")

    def detail(rows):
        rows = with_detail_labels(rows)
        picked = answers.choose(
            "detail", t("ai.020"), tuple(option(row["detail_id"], row["label"]) for row in rows)
        )
        return next((row for row in rows if row["detail_id"] == picked), None)

    page = session.layout_page_name_of(str(tag))
    if not page:
        answers.ask("tag", t("ai.006") % tag, _tags(session, INDEX_TEMPLATE_IDS))
        return _waiting("LF_Tagger_Index")
    with _showing(session, page):
        return run_tagger_index(session, pick_tag=lambda _s: str(tag), choose_detail=detail)


def _infuser_part(session, answers: Answers) -> results.Result:
    from loopflow.features.infuser.part import run_infuser_part

    page = answers.get("page") or session.current_layout_page_name()
    if page is None:
        page = answers.ask("page", t("ai.014"), _pages(session))
    elif answers.pick(_pages(session), page) is None:
        page = answers.ask("page", t("ai.006") % page, _pages(session))
    if page is None:
        return _waiting("LF_Infuser_Part")
    with _showing(session, page):
        return run_infuser_part(session, show_message=answers.note)


def _infuser_all(session, answers: Answers) -> results.Result:
    from loopflow.features.infuser.all import run_infuser_all

    return run_infuser_all(session, show_message=answers.note)


def _tag_o(session, _answers: Answers) -> results.Result:
    from loopflow.features.health.tag_o import run_tag_o

    return run_tag_o(session)


# ---------------------------------------------------------------- 圖目錄


def _catalog_sheets(session, answers: Answers):
    from loopflow.features.sheet.metadata import list_active_sheets
    from loopflow.features.tagger.templates import load_tag_templates

    loaded = load_tag_templates()
    if not loaded.ok:
        return None
    rows = tuple(
        option(sheet.sheet_id, sheet.page_name)
        for sheet in list_active_sheets(session, loaded.details["catalog"])
    )
    if not rows:
        answers.note(t("catalog.024"))
    return answers.choose_many("sheets", t("ai.021"), rows)


def _catalog(session, answers: Answers) -> results.Result:
    from loopflow.features.catalog import catalog
    from loopflow.features.catalog.keys import FIELD_DRAWING_NAME, FIELD_DRAWING_NO

    action = answers.choose(
        "action",
        t("ai.022"),
        (
            option("number_points", t("catalog.049")),
            option("name_points", t("catalog.050")),
            option("build", t("catalog.052")),
            option("reset", t("catalog.053")),
            option("export", t("catalog.054")),
        ),
    )
    groups = catalog.catalog_choices(session)
    target = next(iter(groups.values()), None)
    if len(groups) > 1:
        target = answers.choose(
            "catalog", t("catalog.057"), tuple(option(cid, name) for name, cid in groups.items())
        )
    if action is None or (groups and target is None):
        return _waiting("LF_Catalog")
    if action in ("number_points", "name_points"):
        field = FIELD_DRAWING_NO if action == "number_points" else FIELD_DRAWING_NAME
        points = answers.objects("points", t("ai.028"))
        if points is None:
            return _waiting("LF_Catalog")
        return catalog.assign_catalog_points(session, points, field, catalog_id=target)
    if action == "build":
        sheets = _catalog_sheets(session, answers)
        if sheets is None:
            return _waiting("LF_Catalog")
        return catalog.build_catalog(
            session, sheets, catalog_id=target,
            confirm=lambda lines: answers.confirm("confirm", t("ai.023"), rows=list(lines)),
        )
    if action == "reset":
        return catalog.reset_catalog_points(
            session, catalog_id=target,
            confirm=lambda: answers.confirm("confirm", t("catalog.032") % target),
        )
    return catalog.export_catalog_txt(session, answers.get("path"), catalog_id=target)


# ---------------------------------------------------------------- 其他


def _sync_worksession(_session, answers: Answers) -> results.Result:
    from loopflow.features.worksession import sync
    from loopflow.foundation.config import DEFAULT_CONFIG
    from loopflow.platform.rhino.worksession import LiveWorksessionHost, sticky_store

    store = sticky_store()
    running = sync.is_active_monitor(store.get(sync.STICKY_KEY))
    wanted = answers.given.get("watch")
    if not isinstance(wanted, bool):
        answers.ask("watch", t("ai.024"), (option(True), option(False)), running=running)
        return _waiting("LF_Sync_Worksession")
    if wanted == running:
        return results.ok(
            sync.STAGE,
            t("ai.025" if running else "ai.026"),
            command_id="LF_Sync_Worksession",
            details={"last": getattr(store.get(sync.STICKY_KEY), "last_note", "")} if running else {},
        )
    return sync.run_sync_worksession(
        LiveWorksessionHost(), store, delay_seconds=DEFAULT_CONFIG.worksession_refresh_delay
    )


def _document(_session, _answers: Answers) -> results.Result:
    from loopflow.features.document.open_guide import open_document

    return open_document()


def _language(session, answers: Answers) -> results.Result:
    from loopflow.features.document.language import locale_options, run_language

    return run_language(
        ask=lambda: answers.choose("language", t("ai.004"), locale_options()), session=session
    )


COMMANDS = (
    Spec("LFOpenDictionary", _open_workbook("KIND_OFFICIAL"), keep=("path", "filename")),
    Spec("LFOpenDictExport", _open_workbook("KIND_EXPORT"), keep=("path", "filename")),
    Spec(
        "LFNexus",
        _nexus,
        (
            "step", "prefix", "dictionary", "kind", "datum", "objects", "name",
            "confirm", "spaces", "new_identity", "registry",
        ),
        (
            "count", "kind", "datum", "layer", "level_ids", "space_ids", "created_layer_count",
            "conflict_ids", "mismatch_count", "mismatch_object_ids", "invalid_object_ids",
            "verified_revision",
        ),
    ),
    Spec("LFExportTypeLayers", _export_layers, keep=("path", "row_count")),
    Spec(
        "LFPublishExchange",
        _publish,
        ("confirm", "release_lock", "accept_changes"),
        ("registry_revision", "object_count", "mismatch_count", "mismatch_object_ids"),
    ),
    Spec("LFDataViewer", _viewer, ("objects",), ("reports",)),
    Spec("LFAnchorFrame", _anchor_frame, ("objects", "offset", "ceiling"), ("frame_id", "view_id", "created")),
    Spec("LFAnchorUpdate", _anchor_update, keep=("updated", "skipped")),
    Spec(
        "LFExtractCP",
        _extract,
        ("sections", "mode", "drawing", "confirm"),
        ("counts", "notes", "coverage_incomplete"),
    ),
    Spec("LFDuplicateLayout", _duplicate, ("pages", "count"), ("created",)),
    Spec(
        "LFTaggerLayoutID",
        _layout_id,
        ("title_frames", "confirm"),
        ("sheets", "created_sheet_ids", "renamed_pages", "skipped", "unregistered_blocks"),
    ),
    Spec(
        "LFCatalog",
        _catalog,
        ("action", "catalog", "points", "sheets", "confirm", "path"),
        ("catalog_id", "count", "created", "skipped", "points", "texts", "path"),
    ),
    Spec("LFTaggerGrab", _grab, ("tag", "source"), ("tag_id", "source_object_id", "source_block_name")),
    Spec(
        "LFTaggerLaser",
        _laser,
        ("tag", "point", "page_point", "page", "frame", "source"),
        ("tag_id", "source_object_id", "frame_id", "hit_count"),
    ),
    Spec("LFTaggerIndex", _index, ("tag", "detail"), ("tag_id", "target_layout", "target_view_id")),
    Spec("LFInfuserPart", _infuser_part, ("page",), ("counts", "page_name")),
    Spec("LFInfuserAll", _infuser_all, keep=("counts",)),
    Spec("LFTagO", _tag_o, keep=("counts", "issues", "space_missing", "registry_revision")),
    Spec("LFSyncWorksession", _sync_worksession, ("watch",), ("action", "directory", "last")),
    Spec("LFDocument", _document, keep=("url", "folder")),
    Spec("LFLanguage", _language, ("language",), ("locale", "conflicts", "failed")),
)


def _key(name) -> str:
    text = "".join(ch for ch in str(name) if ch.isalnum()).casefold()
    return text.replace("dictionaryexport", "dictexport")


def find(name) -> Optional[Spec]:
    """正式名稱或開發期名稱（含底線、連字號）都認。"""
    wanted = _key(name)
    return next((spec for spec in COMMANDS if _key(spec.name) == wanted), None)
