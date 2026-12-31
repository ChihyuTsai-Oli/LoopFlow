# -*- coding: utf-8 -*-
"""AI 用命令列執行 LF 指令時的處理：不開視窗，回傳取得說明的程式碼。"""
from __future__ import annotations

from loopflow.foundation import results
from loopflow.foundation.i18n import t


def called_by_ai() -> bool:
    """MCP 的 run_command 會先打開命令列擷取，把輸出交給 AI；人按按鈕或打指令時不會開。"""
    try:
        import Rhino  # type: ignore

        return Rhino.RhinoApp.CommandWindowCaptureEnabled is True
    except Exception:
        return False


def guide_code(root) -> str:
    """印出操作說明全文的 Python 3 程式碼。"""
    return "import sys\nsys.path.insert(0, %r)\nfrom loopflow import ai\nprint(ai.guide())" % str(root)


def show_guide(root) -> results.Result:
    return results.blocked("dispatch", t("ai.031") + "\n\n" + guide_code(root), ("called_by_ai",))
