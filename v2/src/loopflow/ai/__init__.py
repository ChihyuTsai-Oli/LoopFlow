# -*- coding: utf-8 -*-
"""給 AI 用的入口。不開視窗：缺答案時不寫入，改回傳問題與可選項目。

使用方式寫在套件 `templates/AI_GUIDE*.md`，也可用 guide() 取得全文。
"""
from __future__ import annotations

import contextlib
import dataclasses
from typing import Optional

from loopflow.ai.answers import Answers
from loopflow.ai.commands import COMMANDS, find
from loopflow.foundation import results
from loopflow.foundation.i18n import t

MAX_ITEMS = 200
MAX_TEXT = 3000


def _plain(value):
    """轉成可直接印成 JSON 的內容。過長的清單截斷並註明總數。"""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        value = dataclasses.asdict(value)
    if hasattr(value, "items"):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        items = [_plain(item) for item in list(value)[:MAX_ITEMS]]
        if len(value) > MAX_ITEMS:
            items.append("... %s total" % len(value))
        return items
    return str(value)


def _shorten(text) -> str:
    """逐項列出物件的訊息可能很長；物件編號另在 details。"""
    text = str(text)
    return text if len(text) <= MAX_TEXT else text[:MAX_TEXT].rstrip() + " ..."


def _report(command: str, result: results.Result, answers: Answers, keep=()) -> dict:
    details = dict(result.details or {})
    waiting = bool(answers.questions) and not result.ok
    report = {
        "command": command,
        "ok": bool(result.ok),
        "status": "needs_input" if waiting else result.status,
        "message": t("ai.001") if waiting else _shorten(result.message),
    }
    if answers.questions:
        report["questions"] = _plain(answers.questions)
    notices = [text for text in dict.fromkeys(answers.notices) if text != result.message]
    if notices:
        report["notices"] = [_shorten(text) for text in notices]
    if result.warnings:
        report["warnings"] = _plain(dict.fromkeys(result.warnings))
        report["warnings"] = list(report["warnings"])
    if result.blocking and not waiting:
        report["blocking"] = _plain(result.blocking)
    kept = {key: _plain(details[key]) for key in keep if details.get(key) not in (None, (), [], {})}
    if details.get("exception"):
        kept["exception"] = str(details["exception"])
    if details.get("issues") and "issues" not in kept and not result.ok:
        kept["issues"] = _plain(details["issues"])
    if kept:
        report["details"] = kept
    return report


@contextlib.contextmanager
def _document(doc):
    """執行期間以指定的文件為準，結束後還原。"""
    try:
        import scriptcontext as sc  # type: ignore
    except ImportError:
        yield
        return
    before = sc.doc
    if doc is not None:
        sc.doc = doc
    try:
        yield
    finally:
        sc.doc = before


def _unused(spec, given) -> Optional[results.Result]:
    unknown = [name for name in given if name not in spec.answers and name != "language"]
    if not unknown:
        return None
    return results.blocked(
        "dispatch",
        t("ai.002") % (", ".join(unknown), ", ".join(spec.answers) or "-"),
        ("unknown_answer",),
    )


def execute(command: str, session, **given) -> dict:
    """已有 session 時直接執行。測試與 run() 共用。"""
    from loopflow.platform.rhino import prompts

    answers = Answers(given, session.has_object)
    spec = find(command)
    if spec is None:
        names = ", ".join(item.name for item in COMMANDS)
        return _report(
            str(command), results.failed("dispatch", t("ai.003") % (command, names)), answers
        )
    problem = _unused(spec, given)
    if problem is not None:
        return _report(spec.name, problem, answers)
    modified = session.document_modified()
    with prompts.answered_by(answers.respond):
        try:
            result = spec.run(session, answers)
        except Exception as exc:
            import traceback

            result = results.failed(
                "dispatch",
                t("rhino.014") % exc,
                details={"exception": "%r\n%s" % (exc, traceback.format_exc())},
            )
    if not result.ok and not modified:
        session.set_document_modified(False)  # 沒有寫入；切換畫面也會讓 Rhino 標成已修改
    return _report(spec.name, result, answers, spec.keep)


def _prepare(given: dict) -> Optional[dict]:
    """首次使用：放好範本與說明，並記住介面語言。"""
    from loopflow.features.document.language import ensure_locale, locale_options
    from loopflow.foundation.templates import seed_official_templates

    try:
        seed_official_templates(open_folder=False)
    except Exception:
        pass
    answers = Answers({"language": given.get("language")} if given.get("language") else {})
    pending = ensure_locale(
        ask=lambda: answers.choose("language", t("ai.004"), locale_options())
    )
    return _report("language", pending, answers) if pending is not None else None


def _with_session(doc, given, action) -> dict:
    from loopflow.platform.rhino.live import open_session

    with _document(doc):
        waiting = _prepare(given)
        if waiting is not None:
            return waiting
        opened = open_session()
        if not opened.ok:
            return _report("session", opened, Answers({}))
        return action(opened.details["session"])


def run(command: str, doc=None, **given) -> dict:
    """執行一個 LoopFlow 指令。doc 傳入目前文件；其餘具名參數是答案。"""
    return _with_session(doc, given, lambda session: execute(command, session, **given))


def status(doc=None, part: Optional[str] = None, **given) -> dict:
    """只讀目前專案狀態。part 可取 objects、spaces、sections、pages、tags、catalogs。"""
    from loopflow.ai.overview import overview

    return _with_session(doc, given, lambda session: _plain(overview(session, part)))


def commands() -> dict:
    """指令名稱與可接受的答案。"""
    return {spec.name: list(spec.answers) for spec in COMMANDS}


def guide(topic: Optional[str] = None) -> str:
    """說明全文，依介面語言取中文或英文。不給 topic 是 AI 操作說明；給 topic 是使用說明。"""
    from loopflow.foundation import i18n, templates

    if topic is None:
        names, find_source = ("AI_GUIDE_TW.md", "AI_GUIDE.md"), templates.find_template_source
    elif topic in templates.HELP_TOPICS:
        stem = templates.HELP_TOPICS[topic]
        names, find_source = (stem + "_TW.md", stem + ".md"), templates.find_help_source
    else:
        return t("ai.032") % (topic, ", ".join(templates.HELP_TOPICS))
    for name in reversed(names) if i18n.is_english() else names:
        path = find_source(name)
        if path is not None:
            return path.read_text(encoding="utf-8")
    return t("ai.005")
