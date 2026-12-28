# -*- coding: utf-8 -*-
"""NX-07：Verify 通過後組 payload，呼叫 C03 寫入。不自己做 lock。"""
from __future__ import annotations

from typing import Callable, Optional

from loopflow.features.dictionary.layer_paths import project_id_from_session
from loopflow.features.model_data.identity import _load_catalog
from loopflow.features.model_data.verify import compare_apply_usertext, format_verify_popup, select_only
from loopflow.features.registry.payload import assemble_payload
from loopflow.features.registry.publisher import publish_registry
from loopflow.foundation import results
from loopflow.platform.rhino.session import RhinoSession, run_guarded
from loopflow.foundation.i18n import t
from loopflow.features.model_data.identity_map import (
    IdentityMapError,
    KEY as IDENTITY_MAP_KEY,
    identity_map_from_payload,
    snapshot_identity_map,
)

COMMAND_ID = "LF_Publish_Exchange"


def _ask_confirm_changes(summary: dict) -> bool:
    """原有物件大量消失或發布來源改名：列出件數與來源檔，問使用者是否繼續。無 Rhino 時回 False。"""
    from loopflow.features.registry.publisher import change_question
    from loopflow.platform.rhino.prompts import ask_yes_no

    return ask_yes_no(change_question(summary))


def _ask_release_foreign_lock(owner: dict) -> bool:
    """另一台電腦留下的舊 lock：問使用者是否解除。無 Rhino 時回 False。"""
    from loopflow.platform.rhino.prompts import ask_yes_no

    return ask_yes_no(
        t("registry.054")
        % (
            (owner or {}).get("host") or "?",
            (owner or {}).get("acquired_at") or "?",
        )
    )


def publish_from_session(
    session: RhinoSession,
    *,
    catalog=None,
    selected_only: bool = False,
    cancel: bool = False,
    guarded: bool = True,
    command_id: str = COMMAND_ID,
    show_message: Optional[Callable[[str], None]] = None,
    confirm_foreign_lock: Optional[Callable[[dict], bool]] = None,
    confirm_changes: Optional[Callable[[dict], bool]] = None,
) -> results.Result:
    """全案 Verify 通過才發布。局部選取不得宣告可發布。"""

    def action(current: RhinoSession) -> results.Result:
        if cancel:
            return results.cancelled(
                "publish_registry",
                t("registry.001"),
                command_id=command_id,
            )
        if selected_only:
            return results.blocked(
                "publish_registry",
                t("registry.002"),
                blocking=("partial_scan_cannot_publish",),
                command_id=command_id,
                details={"publish_ready": False},
            )
        project_id = project_id_from_session(current)
        if not project_id:
            return results.blocked(
                "publish_registry",
                t("registry.003"),
                blocking=("missing_project_id",),
                command_id=command_id,
            )
        from loopflow.features.registry.history import diagnose_registry_gap, gap_stop

        gap = diagnose_registry_gap(current)
        if gap is not None:
            return gap_stop(gap, "publish_registry", command_id)
        verified = compare_apply_usertext(
            current,
            catalog=catalog,
            selected_only=False,
            command_id=command_id,
        )
        if not verified.ok:
            return verified
        mismatches = (verified.details or {}).get("mismatch_count") or 0
        if mismatches or "usertext_mismatch" in (verified.warnings or ()):
            return results.blocked(
                "publish_registry",
                format_verify_popup(verified, cannot_publish=True),
                blocking=("verify_not_passed",),
                command_id=command_id,
                details=dict(verified.details or {}, publish_ready=False),
            )
        loaded = _load_catalog(catalog, current)
        if not loaded.ok:
            return loaded
        type_catalog = loaded.details["catalog"]
        payload = assemble_payload(
            current,
            type_catalog,
            project_id=project_id,
            model_unit=current.model_unit_system(),
        )
        from loopflow.features.model_data.identity import iter_scan_targets

        targets = iter_scan_targets(current, selected_only=False)

        def with_identity_map(registry_now):
            """取得鎖後才執行：以鎖內重讀的 Registry 組身分對照。"""
            try:
                previous = identity_map_from_payload(registry_now, project_id)
                body = dict(payload)
                body["extension"] = dict(payload.get("extension") or {})
                body["extension"][IDENTITY_MAP_KEY] = snapshot_identity_map(current, previous, targets)
            except IdentityMapError as exc:
                return results.blocked(
                    "publish_registry", t("registry.073") % exc, blocking=("invalid_identity_map",), command_id=command_id
                )
            return body

        try:
            verified_revision = int((verified.details or {}).get("verified_revision") or 0)
        except (TypeError, ValueError):
            verified_revision = 0
        written = publish_registry(
            payload,
            document_path=current.document_path() if hasattr(current, "document_path") else None,
            command_id=command_id,
            confirm_foreign_lock=confirm_foreign_lock if callable(confirm_foreign_lock) else _ask_release_foreign_lock,
            expected_revision=verified_revision,
            prepare_payload=with_identity_map,
            confirm_changes=confirm_changes if callable(confirm_changes) else _ask_confirm_changes,
        )
        details = dict(written.details or {})
        details["publish_ready"] = bool(written.ok)
        details["object_count"] = len(payload.get("objects") or ())
        if not written.ok:
            return results.Result(
                ok=written.ok,
                status=written.status,
                stage=written.stage,
                message=written.message,
                command_id=command_id,
                warnings=written.warnings,
                blocking=written.blocking,
                details=details,
            )
        from loopflow.features.model_data.identity import iter_scan_targets
        from loopflow.foundation.usertext import DATA_REVISION_KEY, relabel_objects, write_text

        revision = details.get("registry_revision")
        if revision is not None:
            revision_text = str(revision)
            targets = iter_scan_targets(current, selected_only=False)
            relabel_objects(current, targets)
            for object_id in targets:
                write_text(current, object_id, DATA_REVISION_KEY, revision_text)
        message = written.message
        if callable(show_message):
            show_message(message)
        else:
            from loopflow.platform.rhino.prompts import show_message as live_popup

            live_popup(message)
        return results.ok(
            "publish_registry",
            message,
            command_id=command_id,
            details=details,
        )

    if not guarded:
        outcome = action(session)
    else:
        outcome = run_guarded(session, action, command_id=command_id)
    if "verify_not_passed" in (outcome.blocking or ()):
        select_only(session, (outcome.details or {}).get("mismatch_object_ids") or ())
    return outcome


def run_publish_exchange(
    session: RhinoSession,
    *,
    catalog=None,
    selected_only: bool = False,
    show_message: Optional[Callable[[str], None]] = None,
    command_id: str = COMMAND_ID,
    confirm_foreign_lock: Optional[Callable[[dict], bool]] = None,
    confirm_changes: Optional[Callable[[dict], bool]] = None,
) -> results.Result:
    """獨立發布指令：先開案檢查，再走既有發布。"""
    from loopflow.features.project.console import run_open_check

    checked = run_open_check(session, command_id=command_id)
    if not checked.ok:
        return checked
    return publish_from_session(
        session,
        catalog=catalog,
        selected_only=selected_only,
        cancel=False,
        guarded=False,
        command_id=command_id,
        show_message=show_message,
        confirm_foreign_lock=confirm_foreign_lock,
        confirm_changes=confirm_changes,
    )

