# -*- coding: utf-8 -*-
"""Nexus Project Console。開案檢查、同步 Type Layers、高程／空間框、寫入／檢核 Metadata。"""
from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence, Tuple

from loopflow.features.dictionary.layer_paths import project_id_from_session
from loopflow.features.dictionary.loader import load_dictionary
from loopflow.foundation import results
from loopflow.foundation.paths import (
    resolve_project_folder,
    resolve_registry_for_document,
)
from loopflow.foundation.project_config import (
    SCHEMA_ID_FIELD,
    SCHEMA_VERSION_FIELD,
    dictionary_filename_from_session,
    ensure_schema,
)
from loopflow.foundation.version import PACKAGE_VERSION, check_schema
from loopflow.platform.rhino.session import RhinoSession, run_guarded
from loopflow.foundation.i18n import is_english, t

COMMAND_ID = "LF_Nexus"
CM_UNITS = frozenset(("cm", "centimeter", "centimeters"))

CONSOLE_STEPS: Tuple[dict, ...] = (
    {"id": "open_check", "title": "開案檢查", "status": "available"},
    {
        "id": "sync_type_layers",
        "title": "從字典同步 Type Layers",
        "status": "available",
        "task": "NX-02",
    },
    {
        "id": "level_boundary",
        "title": "登記高程框（封閉曲線）",
        "status": "available",
        "task": "NX-03",
    },
    {
        "id": "space_boundary",
        "title": "登記空間框（封閉曲線，須在高程框內）",
        "status": "available",
        "task": "NX-03",
    },
    {
        "id": "scan_apply_verify",
        "title": "寫入／檢核模型 Metadata",
        "status": "available",
        "task": "NX-04～05",
    },
)


def _is_cm(unit: str) -> bool:
    return (unit or "").strip().lower() in CM_UNITS


STEP_TITLE_IDS = {
    "open_check": "nexus.002",
    "sync_type_layers": "nexus.003",
    "level_boundary": "nexus.004",
    "space_boundary": "nexus.005",
    "scan_apply_verify": "nexus.006",
}


def _copy_steps() -> Tuple[dict, ...]:
    copied = []
    for step in CONSOLE_STEPS:
        item = dict(step)
        title_id = STEP_TITLE_IDS.get(step["id"])
        if title_id:
            item["title"] = t(title_id)
        copied.append(item)
    return tuple(copied)


def compose_scan_apply_message(mode: str, identity, placement) -> str:
    """把 ID／空間兩句合併成一句，避免「未寫／已寫」互相打架。"""
    details = identity.details or {}
    count = details.get("count")
    if count is None:
        count = len(details.get("applied") or details.get("items") or ())
    ext = len((placement.details or {}).get("ext") or ())
    if mode == "scan":
        return t("nexus.009") % (count, ext)
    if details.get("conflicts"):
        return identity.message
    if details.get("confirmed_ids") or details.get("remaining"):
        return t("nexus_metadata.080") % (
            len(details.get("applied", ())), len(details.get("remaining", ())), 0
        ) + " " + t("nexus_metadata.086")
    written = []
    if details.get("applied"):
        written.append(t("nexus.033"))
    if (placement.details or {}).get("applied"):
        written.append(t("nexus.010"))
    n_applied = len(details.get("applied") or ())
    sep = ", " if is_english() else "、"
    if written:
        message = t("nexus.011") % (n_applied, sep.join(written))
    else:
        message = t("nexus.007")
    return "%s %s" % (message, t("nexus.008"))


def _select_ext_objects(session, rows):
    from loopflow.features.model_data.placement import (
        EXT_EMPTY_LAYER, EXT_MISS, EXT_NO_BBOX, EXT_NO_LAYER,
    )
    from loopflow.features.model_data.verify import select_only
    from loopflow.platform.rhino.prompts import ask_checklist

    reasons = {
        EXT_NO_LAYER: t("nexus_metadata.089"),
        EXT_EMPTY_LAYER: t("nexus_metadata.090"),
        EXT_NO_BBOX: t("nexus_metadata.091"),
        EXT_MISS: t("nexus_metadata.092"),
    }
    options = {}
    for index, row in enumerate(rows, 1):
        oid = row["rhino_id"]
        label = session.object_name(oid) or (session.object_layer(oid) or "").split("::")[-1]
        options["%s. %s — %s [%s]" % (index, reasons[row["reason"]], label, oid)] = oid
    selected = ask_checklist(tuple(options), t("nexus_metadata.093"), title="EXT")
    if selected:
        select_only(session, tuple(options[label] for label in selected))


def run_open_check(
    session: Optional[RhinoSession],
    *,
    cancel: bool = False,
    command_id: str = COMMAND_ID,
    lenient_dictionary: bool = False,
) -> results.Result:
    """開案檢查。lenient_dictionary（選單 2 用）時，字典讀不出來只警告，讓使用者重新選檔。"""
    if cancel:
        return results.cancelled(
            "open_check",
            t("nexus.012"),
            command_id=command_id,
        )
    if session is None:
        return results.failed(
            "rhino_session",
            t("nexus.013"),
            command_id=command_id,
        )
    located = resolve_project_folder(session)
    if not located.ok:
        return located
    document_path = located.details["paths"].document
    config = ensure_schema(session)
    if not config.ok:
        return config
    values = config.details["values"]
    schema_id = values.get(SCHEMA_ID_FIELD)
    raw_version = values.get(SCHEMA_VERSION_FIELD)
    try:
        schema_version = int(raw_version)
    except (TypeError, ValueError):
        return results.failed(
            "check_schema",
            t("nexus.018") % raw_version,
            command_id=command_id,
        )
    version = check_schema(schema_id, schema_version)
    if not version.ok:
        return version

    filename = dictionary_filename_from_session(session)
    catalog = load_dictionary(session, dictionary_filename=filename)
    extra_warnings: Sequence[str] = ()
    catalog_warnings: Sequence[str] = ()
    type_count = None
    if not catalog.ok and catalog.stage == "resolve_dictionary":
        extra_warnings = (
            t("nexus.015")
            % ((catalog.details or {}).get("filename") or filename),
        )
    elif not catalog.ok and lenient_dictionary:
        extra_warnings = (t("nexus.034") % (filename, catalog.message),)
    elif not catalog.ok:
        details = dict(catalog.details or {})
        details["dictionary_failed"] = True
        return results.Result(
            ok=False,
            status=catalog.status,
            stage=catalog.stage,
            message="%s %s" % (catalog.message, t("dictionary.047")),
            command_id=catalog.command_id,
            warnings=catalog.warnings,
            blocking=catalog.blocking,
            details=details,
        )
    else:
        catalog_warnings = catalog.warnings
        type_count = catalog.details.get("type_count")
    paths_result = resolve_project_folder(session, dictionary_filename=filename)
    if not paths_result.ok:
        return paths_result
    paths = paths_result.details["paths"]

    project_id = project_id_from_session(session)
    registry_exists = False
    if project_id:
        resolved = resolve_registry_for_document(document_path, project_id)
        if resolved.ok:
            registry_exists = Path(resolved.details["folder"]).exists()

    unit = session.model_unit_system()
    warnings: Sequence[str] = catalog_warnings
    extra = []
    if not project_id:
        extra.append(t("nexus.014"))
    if not _is_cm(unit):
        extra.append(t("nexus.016") % unit)
    if session.__class__.__name__ == "LiveSession":
        from loopflow.platform.rhino.live import LIVE_VERIFIED_IN_RHINO

        if not LIVE_VERIFIED_IN_RHINO:
            extra.append("live_adapter_unverified")
    warnings = tuple(catalog_warnings) + tuple(extra) + tuple(extra_warnings)
    payload = {
        "project_id": project_id,
        "schema_id": schema_id,
        "schema_version": schema_version,
        "model_unit": unit,
        "dictionary_filename": paths.dictionary.name,
        "type_count": type_count,
        "project_folder": str(paths.root),
        "config_dir": str(paths.config_dir),
        "registry_exists": registry_exists,
        "package_version": PACKAGE_VERSION,
        "steps": _copy_steps(),
        "executable_steps": (
            "open_check",
            "sync_type_layers",
            "level_boundary",
            "space_boundary",
            "scan_apply_verify",
        ),
    }
    message = t("nexus.001")
    if warnings:
        return results.ok_with_warnings(
            "open_check",
            message,
            tuple(warnings),
            command_id=command_id,
            details=payload,
        )
    return results.ok("open_check", message, command_id=command_id, details=payload)


def open_console(
    session: Optional[RhinoSession] = None,
    *,
    cancel: bool = False,
    step: str = "open_check",
    export_path=None,
    drafts=None,
    mappings=None,
    selected_only: bool = False,
    identity_action: str = "scan",
    command_id: str = COMMAND_ID,
    layer_prefix=None,
    ask_prefix=None,
    pick_objects=None,
    ask_text=None,
    ask_kind=None,
    object_ids=None,
    space_name=None,
    datum=None,
    level_kind=None,
    isolate: bool = True,
    show_message=None,
    ask_space=None,
    confirm_conflicts=None,
    ask_dictionary=None,
) -> results.Result:
    """開案檢查並列出 Console 步驟。step 指定時才執行該步。"""
    from loopflow.features.dictionary.sync import sync_type_layers
    from loopflow.features.model_data.identity import (
        apply_identity,
        rollback_identity,
        scan_identity,
    )
    from loopflow.features.model_data.placement import (
        apply_placement,
        has_registered_boundaries,
        scan_placement,
    )
    from loopflow.features.model_data.space import (
        drafts_from_selection,
        register_level_boundaries_interactive,
        register_space_boundaries,
        register_space_boundaries_interactive,
    )
    from loopflow.features.model_data.verify import select_only, verify_model_data

    def action(current: RhinoSession) -> results.Result:
        checked = run_open_check(
            current,
            cancel=cancel,
            command_id=command_id,
            lenient_dictionary=(step == "sync_type_layers"),
        )
        if not checked.ok or step in (None, "open_check"):
            return checked
        if step == "sync_type_layers":
            return sync_type_layers(
                current,
                cancel=False,
                export_path=export_path,
                guarded=False,
                command_id=command_id,
                layer_prefix=layer_prefix,
                ask_prefix=ask_prefix,
                ask_dictionary=ask_dictionary,
                show_message=show_message,
            )
        if step == "level_boundary":
            return register_level_boundaries_interactive(
                current,
                kind=level_kind,
                object_ids=object_ids,
                datum=datum,
                ask_kind=ask_kind,
                pick_objects=pick_objects,
                ask_text=ask_text,
                isolate=isolate,
                guarded=False,
                command_id=command_id,
            )
        if step == "space_boundary":
            if drafts is not None:
                return register_space_boundaries(
                    current,
                    drafts,
                    cancel=False,
                    guarded=False,
                    command_id=command_id,
                )
            return register_space_boundaries_interactive(
                current,
                object_ids=object_ids,
                space_name=space_name,
                pick_objects=pick_objects,
                ask_text=ask_text,
                isolate=isolate,
                guarded=False,
                command_id=command_id,
            )
        if step in ("scan_apply_verify", "scan_identity", "apply_identity", "verify_identity", "rollback_identity"):
            kwargs = {
                "selected_only": selected_only,
                "cancel": False,
                "guarded": False,
                "command_id": command_id,
            }

            def _merge(stage, mode, *named):
                primary = named[0][1]
                details = dict(primary.details)
                warnings = list(primary.warnings)
                by_name = {key: result for key, result in named}
                for key, result in named[1:]:
                    details[key] = result.details
                    warnings.extend(result.warnings)
                    if result.blocking:
                        warnings.extend(result.blocking)
                details["publish_ready"] = False
                message = compose_scan_apply_message(
                    mode,
                    by_name["identity"],
                    by_name["placement"],
                )
                unique = tuple(dict.fromkeys(warnings))
                if unique:
                    return results.ok_with_warnings(
                        stage,
                        message,
                        unique,
                        command_id=command_id,
                        details=details,
                    )
                return results.ok(stage, message, command_id=command_id, details=details)

            def scan_all():
                identity = scan_identity(current, **kwargs)
                if not identity.ok:
                    return identity
                placement = scan_placement(current, **kwargs)
                if not placement.ok:
                    return placement
                return _merge(
                    "scan_identity",
                    "scan",
                    ("identity", identity),
                    ("placement", placement),
                )

            def apply_all():
                if not has_registered_boundaries(current):
                    return results.blocked(
                        "apply_identity",
                        t("nexus.020"),
                        blocking=("missing_level_or_space_boundary",),
                        command_id=command_id,
                        details={"publish_ready": False},
                    )
                def confirm(rows):
                    from loopflow.features.model_data.identity import conflict_message
                    from loopflow.platform.rhino.prompts import ask_yes_no

                    if not selected_only:
                        select_only(current, tuple(row["rhino_id"] for row in rows))
                    if confirm_conflicts:
                        return confirm_conflicts(rows)
                    return ask_yes_no(conflict_message(rows) + "\n" + t("nexus_metadata.079"))

                identity = apply_identity(current, mappings=mappings, confirm_conflicts=confirm, **kwargs)
                if not identity.ok:
                    return identity
                placement = apply_placement(
                    current, ask_space=ask_space, exclude_ids=identity.details["conflict_ids"], **kwargs
                )
                return _merge(
                    "apply_identity",
                    "apply",
                    ("identity", identity),
                    ("placement", placement),
                )

            action_name = identity_action if step == "scan_apply_verify" else step
            if action_name in ("scan", "scan_identity", "scan_apply_verify"):
                if step == "scan_apply_verify":
                    return scan_all()
                return scan_identity(current, **kwargs)
            if action_name == "apply_identity" or action_name == "apply":
                if step == "scan_apply_verify":
                    return apply_all()
                return apply_identity(current, mappings=mappings, **kwargs)
            if action_name == "verify_identity" or action_name == "verify":
                return verify_model_data(
                    current,
                    selected_only=selected_only,
                    guarded=False,
                    command_id=command_id,
                    show_popup=False,
                )
            if action_name == "rollback_identity" or action_name == "rollback":
                return rollback_identity(
                    current,
                    mappings or (),
                    cancel=False,
                    guarded=False,
                    command_id=command_id,
                )
            return results.not_implemented(
                "dispatch",
                t("nexus.019") % action_name,
                command_id=command_id,
            )
        return results.not_implemented(
            "dispatch",
            t("nexus.017") % step,
            command_id=command_id,
        )

    if session is None:
        return run_open_check(None, cancel=cancel, command_id=command_id)
    outcome = run_guarded(session, action, command_id=command_id)
    ext = ((outcome.details or {}).get("placement") or {}).get("ext") or ()
    summary = ("\n" + t("nexus_metadata.094") % len(ext)) if ext else ""
    if identity_action in ("verify", "verify_identity") and step in (
        "scan_apply_verify",
        "verify_identity",
    ):
        from loopflow.features.model_data.verify import format_verify_popup

        popup = format_verify_popup(outcome) + summary
        if callable(show_message):
            show_message(popup)
        elif outcome.ok:
            from loopflow.platform.rhino.prompts import show_message as live_popup

            live_popup(popup)
    if outcome.stage == "apply_identity" and outcome.ok:
        from loopflow.platform.rhino.prompts import show_message as live_popup

        if outcome.details.get("conflict_ids"):
            select_only(session, outcome.details["conflict_ids"])
        (show_message or live_popup)(outcome.message + summary)
    mismatch_ids = (outcome.details or {}).get("mismatch_object_ids")
    if mismatch_ids:
        select_only(session, mismatch_ids)
    if outcome.ok and ext and step == "scan_apply_verify":
        if identity_action == "scan":
            from loopflow.platform.rhino.prompts import show_message as live_popup

            (show_message or live_popup)(outcome.message)
        _select_ext_objects(session, ext)
    return outcome
