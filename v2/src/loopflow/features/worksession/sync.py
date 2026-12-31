# -*- coding: utf-8 -*-
"""LF_Sync_Worksession：監看同資料夾 .3dm，Rhino idle 時 Refresh Worksession。

只呼叫 Rhino Worksession Refresh，不 Attach／Detach、不改 .rws。
失敗時保留上一份有效參照，延遲後再試。

參照檔還沒寫完就 Refresh，Rhino 會把它移出 Worksession，所以先確認全部寫完；
Refresh 後再核對參照檔是否都在。
"""
from __future__ import annotations

import os
from typing import Any, Callable, Dict, MutableMapping, Optional, Sequence, Set, Tuple

from loopflow.foundation import results
from loopflow.foundation.i18n import t

COMMAND_ID = "LF_Sync_Worksession"
STAGE = "sync_worksession"
STICKY_KEY = "lf_worksession_monitor"
DEFAULT_DELAY_SECONDS = 0.5
MODEL_FILTER = "*.3dm"

StopFn = Callable[[], None]
FileChanged = Callable[[str], None]
IdleFn = Callable[[], None]
FileState = Tuple[int, float]


def is_temp_model_name(name: str) -> bool:
    """略過暫存／自動存檔名稱，避免 Refresh 打到半寫入檔。"""
    text = str(name or "")
    return "~" in text or "tmp" in text.lower()


def is_model_name(name: str) -> bool:
    """只認 .3dm。Windows 的 *.3dm 篩選也會送來備份檔 .3dmbak。"""
    return str(name or "").lower().endswith(".3dm") and not is_temp_model_name(name)


def watch_directory(document_path: Optional[str]) -> Optional[str]:
    text = str(document_path or "").strip()
    if not text:
        return None
    parent = os.path.dirname(text)
    return parent or None


def same_directory(left: str, right: str) -> bool:
    return os.path.normcase(os.path.normpath(left)) == os.path.normcase(
        os.path.normpath(right)
    )


def _path_key(path: str) -> str:
    return os.path.normcase(os.path.normpath(str(path)))


def _file_names(paths: Sequence[str]) -> str:
    return ", ".join(os.path.basename(str(path)) for path in paths)


def is_active_monitor(existing: Any) -> bool:
    """不依賴 class 身分：ScriptEditor 重跑後 isinstance 會失效。"""
    return bool(getattr(existing, "active", False)) and callable(
        getattr(existing, "stop", None)
    )


def refresh_due(
    needs_refresh: bool,
    last_change: float,
    now: float,
    delay_seconds: float,
) -> bool:
    return bool(needs_refresh) and (now - last_change) > float(delay_seconds)


class WorksessionMonitor:
    """狀態機：檔案事件只記旗標，真正 Refresh 只在 idle。"""

    def __init__(
        self,
        directory: str,
        *,
        delay_seconds: float,
        refresh: Callable[[], bool],
        models: Callable[[], Sequence[str]],
        file_state: Callable[[str], Optional[FileState]],
        file_readable: Callable[[str], bool],
        now: Callable[[], float],
        note: Callable[[str], None],
        start_watch: Callable[[str, FileChanged], StopFn],
        start_idle: Callable[[IdleFn], StopFn],
    ) -> None:
        self.directory = directory
        self.delay_seconds = float(delay_seconds)
        self._refresh = refresh
        self._models = models
        self._file_state = file_state
        self._file_readable = file_readable
        self._now = now
        self.last_note = ""
        self._print = note
        self._start_watch = start_watch
        self._start_idle = start_idle
        self.needs_refresh = False
        self.last_change = 0.0
        self.active = False
        self._seen_states: Dict[str, Optional[FileState]] = {}
        self._noted_changes: Set[str] = set()
        self._noted_waiting = False
        self._stop_watch: Optional[StopFn] = None
        self._stop_idle: Optional[StopFn] = None

    def _note(self, message: str) -> None:
        """印到命令列，並記住最近一則，讓 AI 之後能查到更新結果。"""
        self.last_note = message
        self._print(message)

    def start(self) -> None:
        if self.active:
            return
        try:
            self._stop_watch = self._start_watch(self.directory, self.on_file_changed)
            self._stop_idle = self._start_idle(self.on_idle)
        except Exception:
            self.stop()
            raise
        self.active = True

    def stop(self) -> None:
        self._release(self._stop_watch)
        self._stop_watch = None
        self._release(self._stop_idle)
        self._stop_idle = None
        self.active = False
        self.needs_refresh = False
        self._reset_burst()

    @staticmethod
    def _release(handle: Any) -> None:
        if handle is None:
            return
        try:
            if callable(handle):
                handle()
                return
            stop = getattr(handle, "stop", None)
            if callable(stop):
                stop()
        except Exception:
            pass

    def on_file_changed(self, name: str) -> None:
        if not self.active or not is_model_name(name):
            return
        self.last_change = self._now()
        self.needs_refresh = True
        if name in self._noted_changes:
            return
        self._noted_changes.add(name)
        self._note(t("sync_worksession.004") % name)

    def _reset_burst(self) -> None:
        self._seen_states = {}
        self._noted_changes = set()
        self._noted_waiting = False

    def _unfinished_models(self, models: Sequence[str]) -> Tuple[Tuple[str, ...], bool]:
        """還不能更新的參照檔，以及其中是否有讀不到的。

        大小與時間要和上次檢查相同，才試著讀取。存檔途中大小會停住一秒以上，
        所以兩項都要通過；大小還在變時不開檔，避免擋到正在存檔的 Rhino。
        """
        unfinished = []
        blocked = False
        for path in models:
            state = self._file_state(path)
            known = path in self._seen_states
            stable = known and state is not None and self._seen_states[path] == state
            self._seen_states[path] = state
            if stable and self._file_readable(path):
                continue
            unfinished.append(path)
            blocked = blocked or stable or (known and state is None)
        return tuple(unfinished), blocked

    def on_idle(self) -> None:
        if not self.active:
            return
        if not refresh_due(
            self.needs_refresh,
            self.last_change,
            self._now(),
            self.delay_seconds,
        ):
            return
        before = tuple(self._models())
        unfinished, blocked = self._unfinished_models(before)
        if unfinished:
            self.last_change = self._now()
            if blocked and not self._noted_waiting:
                self._noted_waiting = True
                self._note(t("sync_worksession.009") % _file_names(unfinished))
            return
        self.needs_refresh = False
        self._reset_burst()
        try:
            success = bool(self._refresh())
        except Exception:
            success = False
        after = {_path_key(path) for path in self._models()}
        lost = tuple(path for path in before if _path_key(path) not in after)
        if lost:
            # 參照已經不在，再 Refresh 也補不回來，只能由使用者重新附加。
            self._note(t("sync_worksession.010") % _file_names(lost))
            return
        if success:
            self._note(t("sync_worksession.005"))
            return
        self.needs_refresh = True
        self.last_change = self._now()
        self._note(t("sync_worksession.002"))


def _monitor_from(
    host: Any,
    directory: str,
    delay_seconds: float,
) -> WorksessionMonitor:
    return WorksessionMonitor(
        directory,
        delay_seconds=delay_seconds,
        refresh=host.refresh_worksession,
        models=host.referenced_models,
        file_state=host.file_state,
        file_readable=host.file_readable,
        now=host.now,
        note=host.note,
        start_watch=host.start_watch,
        start_idle=host.start_idle,
    )


def _start_monitor(
    host: Any,
    store: MutableMapping[str, Any],
    directory: str,
    delay_seconds: float,
    *,
    action: str,
    message: str,
) -> results.Result:
    monitor = _monitor_from(host, directory, delay_seconds)
    try:
        monitor.start()
    except Exception as exc:
        monitor.stop()
        return results.failed(
            STAGE,
            t("sync_worksession.007") % (directory, exc),
            command_id=COMMAND_ID,
            details={"action": "failed", "directory": directory, "exception": repr(exc)},
        )
    store[STICKY_KEY] = monitor
    host.note(message)
    return results.ok(
        STAGE,
        message,
        command_id=COMMAND_ID,
        details={
            "action": action,
            "directory": directory,
            "delay_seconds": delay_seconds,
        },
    )


def run_sync_worksession(
    host: Any,
    store: Optional[MutableMapping[str, Any]] = None,
    *,
    delay_seconds: Optional[float] = None,
) -> results.Result:
    """第一次開始監看，再跑一次停止；資料夾變了則改監看新位置。"""
    bag: MutableMapping[str, Any] = store if store is not None else {}
    delay = DEFAULT_DELAY_SECONDS if delay_seconds is None else float(delay_seconds)
    directory = watch_directory(host.document_path())
    existing = bag.get(STICKY_KEY)
    running = is_active_monitor(existing)

    if running:
        if directory and not same_directory(existing.directory, directory):
            existing.stop()
            bag.pop(STICKY_KEY, None)
            return _start_monitor(
                host,
                bag,
                directory,
                delay,
                action="reloaded",
                message=t("sync_worksession.008")
                % (directory, delay),
            )
        existing.stop()
        bag.pop(STICKY_KEY, None)
        message = t("sync_worksession.001")
        host.note(message)
        return results.ok(
            STAGE,
            message,
            command_id=COMMAND_ID,
            details={"action": "stopped", "directory": existing.directory},
        )

    if not directory:
        return results.failed(
            STAGE,
            t("sync_worksession.003"),
            command_id=COMMAND_ID,
            details={"action": "unsaved"},
        )

    return _start_monitor(
        host,
        bag,
        directory,
        delay,
        action="started",
        message=t("sync_worksession.006") % (directory, delay),
    )
