# -*- coding: utf-8 -*-
"""Registry exclusive lock。含 PID、主機與時間。

規則見資料契約「發布鎖」：同機持有者仍在執行或無法查證時保留；確認已結束才解除；
另一台電腦的 lock 由使用者確認後解除，解除前再核對持有者。
"""
from __future__ import annotations

import json
import os
import socket
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional

from loopflow.foundation import results
from loopflow.foundation.i18n import t

COMMAND_ID = "LF_Publish_Exchange"
STALE_LOCK_SECONDS = 30.0


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_time(raw) -> Optional[datetime]:
    text = str(raw or "").strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        value = datetime.fromisoformat(text)
    except ValueError:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value


_PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
_STILL_ACTIVE = 259
_ERROR_INVALID_PARAMETER = 87


def _win_open_process(pid: int):
    """回 (kernel32, handle, error)。只要求唯讀查詢權限，不會影響對方。"""
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    handle = kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
    if not handle:
        return kernel32, None, ctypes.get_last_error()
    return kernel32, handle, 0


def _win_pid_alive(pid: int) -> Optional[bool]:
    import ctypes
    from ctypes import wintypes

    kernel32, handle, error = _win_open_process(pid)
    if handle is None:
        if error == _ERROR_INVALID_PARAMETER:
            return False
        return None
    try:
        code = wintypes.DWORD()
        kernel32.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
            return None
        return code.value == _STILL_ACTIVE
    finally:
        kernel32.CloseHandle(handle)


def _win_pid_started(pid: int) -> Optional[int]:
    import ctypes
    from ctypes import wintypes

    kernel32, handle, _error = _win_open_process(pid)
    if handle is None:
        return None
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        kernel32.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
        if not kernel32.GetProcessTimes(handle, *(ctypes.byref(item) for item in times)):
            return None
        created = times[0]
        return (int(created.dwHighDateTime) << 32) | int(created.dwLowDateTime)
    finally:
        kernel32.CloseHandle(handle)


def default_pid_alive(pid: int) -> Optional[bool]:
    """唯讀查詢程序是否仍在執行：True／False；查不到回 None。

    Windows 上 os.kill(pid, 0) 會結束對方程序，所以不可使用。
    """
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return None
    if pid <= 0:
        return False
    if os.name != "nt":
        return None
    try:
        return _win_pid_alive(pid)
    except Exception:
        return None


def default_pid_started(pid: int) -> Optional[int]:
    """程序啟動時間（Windows FILETIME 整數）。查不到或非 Windows 回 None。"""
    if os.name != "nt":
        return None
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return None
    if pid <= 0:
        return None
    try:
        return _win_pid_started(pid)
    except Exception:
        return None


def _owner_payload(
    *,
    pid: int,
    host: str,
    acquired_at: datetime,
    command_id: str,
    process_started: Optional[int] = None,
) -> dict:
    stamp = acquired_at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    body = {
        "pid": pid,
        "host": host,
        "acquired_at": stamp,
        "command_id": command_id,
    }
    if process_started is not None:
        body["process_started"] = int(process_started)
    return body


def _read_lock(path: Path) -> Optional[dict]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    return data


HOLDER_RUNNING = "running"
HOLDER_ENDED = "ended"
HOLDER_UNKNOWN = "unknown"
HOLDER_FOREIGN_RECENT = "foreign_recent"
HOLDER_FOREIGN = "foreign"


def _same_owner(left: Optional[dict], right: Optional[dict]) -> bool:
    if not isinstance(left, dict) or not isinstance(right, dict):
        return False
    keys = ("pid", "host", "acquired_at", "command_id", "process_started")
    return all(str(left.get(key)) == str(right.get(key)) for key in keys)


def _owner_text(data: Optional[dict]) -> str:
    if not isinstance(data, dict):
        return "?"
    return "%s, PID %s, %s" % (
        data.get("host") or "?",
        data.get("pid") if data.get("pid") is not None else "?",
        data.get("acquired_at") or "?",
    )


def _owner_changed(target: Path, current: Optional[dict], command_id: str) -> results.Result:
    return results.blocked(
        "acquire_registry_lock",
        t("registry.053") % _owner_text(current),
        blocking=("registry_lock_owner_changed",),
        command_id=command_id,
        details={"lock": str(target), "owner": current},
    )


def classify_holder(
    data: Optional[dict],
    *,
    now: datetime,
    host: str,
    pid_alive: Callable[[int], Optional[bool]],
    stale_seconds: float,
    pid_started: Optional[Callable[[int], Optional[int]]] = None,
) -> str:
    """判斷既有 lock 的持有者（決定 A）。

    同機：唯讀查程序，確認已結束才可解除；查不到就保留。lock 記有程序啟動時間時，
    同編號程序的啟動時間不同，代表編號已被別的程式重用，原持有者已結束。
    另一台：未滿 stale_seconds 視為仍在發布；之後須由使用者確認。
    stale_seconds 只觸發重新檢查，不單獨作為解除的理由。
    """
    if not isinstance(data, dict):
        return HOLDER_UNKNOWN
    lock_host = str(data.get("host") or "").strip()
    acquired = _parse_time(data.get("acquired_at"))
    try:
        lock_pid = int(data.get("pid"))
    except (TypeError, ValueError):
        lock_pid = None
    if not lock_host or acquired is None or lock_pid is None:
        return HOLDER_UNKNOWN
    if lock_host.lower() == str(host or "").strip().lower():
        alive = pid_alive(lock_pid)
        if alive is True:
            recorded = data.get("process_started")
            if recorded is None or not callable(pid_started):
                return HOLDER_RUNNING
            actual = pid_started(lock_pid)
            if actual is None:
                return HOLDER_UNKNOWN
            try:
                same = int(recorded) == int(actual)
            except (TypeError, ValueError):
                return HOLDER_UNKNOWN
            return HOLDER_RUNNING if same else HOLDER_ENDED
        if alive is False:
            return HOLDER_ENDED
        return HOLDER_UNKNOWN
    if now - acquired < timedelta(seconds=stale_seconds):
        return HOLDER_FOREIGN_RECENT
    return HOLDER_FOREIGN


def acquire_lock(
    path: Path,
    *,
    command_id: str = COMMAND_ID,
    pid: Optional[int] = None,
    host: Optional[str] = None,
    now: Optional[datetime] = None,
    pid_alive: Optional[Callable[[int], Optional[bool]]] = None,
    stale_seconds: float = STALE_LOCK_SECONDS,
    release_owner: Optional[dict] = None,
    pid_started: Optional[Callable[[int], Optional[int]]] = None,
) -> results.Result:
    """以 O_EXCL 建立 lock。

    既有 lock 依 classify_holder 處理：同機已結束才自動解除；另一台電腦的舊 lock
    回 registry_locked_foreign，由呼叫端問過使用者後帶 release_owner 再呼叫。
    解除前再讀一次 lock，持有者換人就停止。
    """
    target = Path(path)
    owner_pid = os.getpid() if pid is None else int(pid)
    owner_host = socket.gethostname() if host is None else str(host)
    clock = now or _utc_now()
    alive = pid_alive or default_pid_alive
    if pid_started is not None:
        started = pid_started
    elif pid_alive is None:
        started = default_pid_started
    else:
        started = None
    payload = _owner_payload(
        pid=owner_pid,
        host=owner_host,
        acquired_at=clock,
        command_id=command_id,
        process_started=started(owner_pid) if callable(started) else None,
    )
    raw = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    def try_create() -> Optional[results.Result]:
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
        try:
            fd = os.open(str(target), flags)
        except FileExistsError:
            return None
        except OSError as exc:
            if getattr(exc, "errno", None) == 17:
                return None
            return results.failed(
                "acquire_registry_lock",
                t("registry.011") % exc,
                command_id=command_id,
            )
        try:
            os.write(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)
        return results.ok(
            "acquire_registry_lock",
            t("registry.006"),
            command_id=command_id,
            details={"lock": str(target), "pid": owner_pid, "host": owner_host},
        )

    created = try_create()
    if created is not None:
        return created
    existing = _read_lock(target)
    state = classify_holder(
        existing,
        now=clock,
        host=owner_host,
        pid_alive=alive,
        stale_seconds=stale_seconds,
        pid_started=started,
    )
    details = {"lock": str(target), "owner": existing, "holder": state}
    if release_owner is not None and not _same_owner(existing, release_owner):
        return _owner_changed(target, existing, command_id)
    if state == HOLDER_FOREIGN and release_owner is not None:
        pass
    elif state == HOLDER_FOREIGN:
        return results.blocked(
            "acquire_registry_lock",
            t("registry.051") % _owner_text(existing),
            blocking=("registry_locked_foreign",),
            command_id=command_id,
            details=details,
        )
    elif state != HOLDER_ENDED:
        message = t("registry.004")
        if state == HOLDER_UNKNOWN:
            message = t("registry.050") % target.name
        elif state == HOLDER_FOREIGN_RECENT:
            message = t("registry.052") % _owner_text(existing)
        return results.blocked(
            "acquire_registry_lock",
            message,
            blocking=("registry_locked",),
            command_id=command_id,
            details=details,
        )
    again = _read_lock(target)
    if not _same_owner(again, existing):
        return _owner_changed(target, again, command_id)
    try:
        target.unlink()
    except OSError as exc:
        return results.failed(
            "acquire_registry_lock",
            t("registry.009") % exc,
            command_id=command_id,
        )
    created = try_create()
    if created is not None:
        return created
    return results.blocked(
        "acquire_registry_lock",
        t("registry.004"),
        blocking=("registry_locked",),
        command_id=command_id,
        details={"lock": str(target)},
    )


def release_lock(
    path: Path,
    *,
    pid: Optional[int] = None,
    host: Optional[str] = None,
    command_id: str = COMMAND_ID,
) -> results.Result:
    """只刪自己持有的 lock，避免清掉別人的。"""
    target = Path(path)
    if not target.exists():
        return results.ok("acquire_registry_lock", t("registry.007"), command_id=command_id)
    owner_pid = os.getpid() if pid is None else int(pid)
    owner_host = socket.gethostname() if host is None else str(host)
    data = _read_lock(target)
    if data is not None:
        try:
            lock_pid = int(data.get("pid"))
        except (TypeError, ValueError):
            lock_pid = None
        if lock_pid != owner_pid or str(data.get("host") or "") != owner_host:
            return results.ok(
                "acquire_registry_lock",
                t("registry.008"),
                command_id=command_id,
            )
    try:
        target.unlink()
    except OSError as exc:
        return results.failed(
            "acquire_registry_lock",
            t("registry.010") % exc,
            command_id=command_id,
        )
    return results.ok("acquire_registry_lock", t("registry.005"), command_id=command_id)
