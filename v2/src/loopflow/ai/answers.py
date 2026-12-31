# -*- coding: utf-8 -*-
"""收集 AI 事先給的答案；沒有給的記成問題，讓指令走原本的取消路徑。"""
from __future__ import annotations

from typing import Mapping, Optional, Sequence

from loopflow.foundation.i18n import t

MAX_OPTIONS = 100


def option(value, label=None, **extra) -> dict:
    row = {"value": value}
    if label not in (None, "", value):
        row["label"] = str(label)
    row.update(extra)
    return row


def _same(left, right) -> bool:
    return str(left).strip().casefold() == str(right).strip().casefold()


class Answers:
    def __init__(self, given: Mapping, exists=None) -> None:
        self.given = dict(given)
        self._exists = exists or (lambda _object_id: True)
        self.questions = []
        self.notices = []

    def note(self, message, *_args, **_kwargs) -> None:
        self.notices.append(str(message))

    def get(self, name: str, default=None):
        value = self.given.get(name)
        return default if value is None else value

    def ask(self, name: str, message: str, options: Sequence[dict] = (), **extra) -> None:
        """記下問題，回傳 None 讓指令取消。同一個答案只問一次。"""
        if any(item["answer"] == name for item in self.questions):
            return None
        question = {"answer": name, "message": str(message)}
        options = tuple(options)
        if options:
            question["options"] = options[:MAX_OPTIONS]
            if len(options) > MAX_OPTIONS:
                question["option_count"] = len(options)
        question.update(extra)
        self.questions.append(question)
        return None

    def need(self, name: str, message: str, options: Sequence[dict] = ()):
        value = self.get(name)
        if value in (None, "", (), []):
            return self.ask(name, message, options)
        return value

    def ids(self, name: str, message: str, options: Sequence[dict] = ()):
        """一個或多個物件編號。單一字串也接受。"""
        value = self.need(name, message, options)
        if value is None:
            return None
        return (value,) if isinstance(value, str) else tuple(str(item) for item in value)

    def objects(self, name: str, message: str, options: Sequence[dict] = ()):
        """物件編號；檔案裡找不到的再問一次，不往下執行。"""
        found = self.ids(name, message, options)
        for item in found or ():
            if not self._exists(item):
                return self.ask(name, "%s %s" % (t("ai.009") % item, message), options)
        return found

    def object(self, name: str, message: str, options: Sequence[dict] = ()):
        found = self.objects(name, message, options)
        return found[0] if found else None

    def pick(self, options: Sequence[dict], given) -> Optional[dict]:
        """以 value 或 label 對應，恰好一項才算。"""
        for key in ("value", "label"):
            hits = [row for row in options if key in row and _same(row[key], given)]
            if len(hits) == 1:
                return hits[0]
        return None

    def choose(self, name: str, message: str, options: Sequence[dict]):
        """單選，回傳該項的 value。沒給或對不到時記成問題。"""
        options = tuple(options)
        given = self.get(name)
        if given is None:
            return self.ask(name, message, options)
        hit = self.pick(options, given)
        if hit is None:
            return self.ask(name, "%s %s" % (t("ai.006") % given, message), options)
        return hit["value"]

    def choose_many(self, name: str, message: str, options: Sequence[dict]):
        options = tuple(options)
        given = self.ids(name, message, options)
        if given is None:
            return None
        found = []
        for item in given:
            hit = self.pick(options, item)
            if hit is None:
                return self.ask(name, "%s %s" % (t("ai.006") % item, message), options)
            if hit["value"] not in found:
                found.append(hit["value"])
        return tuple(found)

    def confirm(self, name: str, message: str, **extra) -> bool:
        """只有明確的 True 才算同意；False 是拒絕，不再問。"""
        given = self.given.get(name)
        if given is True:
            return True
        if given is not False:
            self.ask(name, message, (option(True), option(False)), **extra)
        return False

    def respond(self, prompt: str, args, _kwargs):
        """保險：沒有預先處理的視窗一律不開。訊息收進 notices，詢問記成問題。"""
        texts = [str(item) for item in args if isinstance(item, str)]
        if prompt.startswith("show_"):
            self.notices.extend(texts[:1])
            return None
        self.ask("unsupported:%s" % prompt, " ".join([t("ai.007")] + texts))
        return None
