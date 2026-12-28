# -*- coding: utf-8 -*-
"""物件欄名、標點與對話框文字跟著介面語言切換。"""
from __future__ import annotations

import ast
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.features.dictionary.schema import DISPLAY_COLUMNS
from loopflow.features.document.language import run_language
from loopflow.features.viewer.inspect import format_report, inspect_object
from loopflow.foundation import i18n, usertext
from loopflow.foundation import locale as locale_store
from loopflow.foundation.usertext import (
    CONSTRUCTION_KEY,
    ENGLISH_KEYS,
    OBJECT_ID_KEY,
    REMARKS_KEY,
    SPACE_DISPLAY_KEY,
    SPACE_FRAME_DISPLAY_KEY,
    TYPE_ID_KEY,
    clear_object_metadata,
    read_text,
    relabel_objects,
    stored_key,
    write_text,
)
from loopflow.platform.rhino.memory import MemorySession

EN = locale_store.LOCALE_EN
ZH = locale_store.LOCALE_ZH_TW
CJK_RE = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")


class LocaleCase(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.get(locale_store.PREFS_ENV)
        self._dir = tempfile.TemporaryDirectory()
        os.environ[locale_store.PREFS_ENV] = str(Path(self._dir.name) / "preferences.json")
        self.session = MemorySession()
        self.session.add_object("obj")

    def tearDown(self):
        if self._old is None:
            os.environ.pop(locale_store.PREFS_ENV, None)
        else:
            os.environ[locale_store.PREFS_ENV] = self._old
        self._dir.cleanup()

    def use(self, locale):
        locale_store.write_locale(locale)

    def keys(self, object_id="obj"):
        return set(self.session.object_user_text_keys(object_id))

    def text(self, key, object_id="obj"):
        return self.session.get_object_user_text(object_id, key)


class FieldNameTests(LocaleCase):
    def test_every_field_has_an_english_name(self):
        fields = {
            value
            for name, value in vars(usertext).items()
            if name.endswith("_KEY") and isinstance(value, str)
        }
        self.assertEqual(set(ENGLISH_KEYS), fields)
        self.assertEqual(len(set(ENGLISH_KEYS.values())), len(ENGLISH_KEYS))
        for chinese, english in ENGLISH_KEYS.items():
            self.assertIsNone(CJK_RE.search(english), english)
            self.assertEqual(chinese.split("_")[1], english.split("_")[1])
            self.assertEqual(chinese.endswith("*"), english.endswith("*"))

    def test_shared_fields_match_english_dictionary_columns(self):
        catalog = i18n.load_catalog()
        columns = {row["zh-TW"]: row["en"] for row in catalog.values()}
        for chinese, english in ENGLISH_KEYS.items():
            column = chinese.rstrip("*")
            if column in DISPLAY_COLUMNS:
                self.assertEqual(columns[column], english.rstrip("*"))

    def test_write_uses_current_language_and_clears_the_other(self):
        for key, english in ENGLISH_KEYS.items():
            with self.subTest(key=key):
                self.use(ZH)
                write_text(self.session, "obj", key, "a")
                self.assertEqual(self.keys(), {key})
                self.use(EN)
                self.assertEqual(read_text(self.session, "obj", key), "a")
                write_text(self.session, "obj", key, "b")
                self.assertEqual(self.keys(), {english})
                self.use(ZH)
                self.assertEqual(read_text(self.session, "obj", key), "b")
                write_text(self.session, "obj", key, "")
                self.assertEqual(self.keys(), set())

    def test_older_names_are_still_read_in_english(self):
        self.use(EN)
        self.session.set_object_user_text("obj", "_12_UUID", "old")
        self.assertEqual(read_text(self.session, "obj", OBJECT_ID_KEY), "old")
        write_text(self.session, "obj", OBJECT_ID_KEY, "new")
        self.assertEqual(self.keys(), {"_07_UUID"})

    def test_clear_removes_both_languages(self):
        for key, english in ENGLISH_KEYS.items():
            self.session.set_object_user_text("obj", key, "a")
            self.session.set_object_user_text("obj", english, "a")
        clear_object_metadata(self.session, "obj")
        # 樓層高程屬於高程框，不在物件欄位清除範圍。
        self.assertEqual(self.keys(), {usertext.LEVEL_DATUM_KEY, ENGLISH_KEYS[usertext.LEVEL_DATUM_KEY]})


class RelabelTests(LocaleCase):
    def fill(self, locale):
        self.use(locale)
        self.session.add_object("frame")
        for key in ENGLISH_KEYS:
            owner = "frame" if key == SPACE_FRAME_DISPLAY_KEY else "obj"
            self.session.set_object_user_text(owner, stored_key(key), "v:" + key)
        self.session.set_object_user_text("obj", "lf_tag_id", "keep")
        self.session.set_object_user_text("obj", "使用者自訂", "keep")

    def test_switching_command_renames_fields_both_ways_without_touching_values(self):
        self.fill(ZH)
        for label, locale in (("English", EN), ("正體中文", ZH)):
            result = run_language(ask=lambda: label, session=self.session)
            self.assertTrue(result.ok)
            self.assertEqual(result.warnings, ())
            self.assertEqual(set(result.details["relabelled"]), {"obj", "frame"})
            self.assertEqual(
                self.keys(),
                {stored_key(key, locale) for key in ENGLISH_KEYS if key != SPACE_FRAME_DISPLAY_KEY}
                | {"lf_tag_id", "使用者自訂"},
            )
            self.assertEqual(self.keys("frame"), {stored_key(SPACE_FRAME_DISPLAY_KEY, locale)})
            for key in ENGLISH_KEYS:
                owner = "frame" if key == SPACE_FRAME_DISPLAY_KEY else "obj"
                self.assertEqual(self.text(stored_key(key, locale), owner), "v:" + key)
        self.assertIn("2", result.message)

    def test_choosing_the_same_language_converts_an_older_file(self):
        self.fill(ZH)
        self.use(EN)
        result = run_language(ask=lambda: "English", session=self.session)
        self.assertEqual(self.text("_03_Type ID"), "v:" + TYPE_ID_KEY)
        self.assertIsNone(CJK_RE.search(result.message))

    def test_cancel_changes_nothing(self):
        self.fill(ZH)
        before = self.keys()
        result = run_language(ask=lambda: None, session=self.session)
        self.assertEqual(result.status, "cancelled")
        self.assertEqual(self.keys(), before)

    def test_conflicting_values_are_kept_reported_and_selected(self):
        self.use(EN)
        self.session.set_object_user_text("obj", REMARKS_KEY, "舊")
        self.session.set_object_user_text("obj", "_08_Remarks*", "new")
        self.session.set_object_user_text("obj", CONSTRUCTION_KEY, "新作")
        self.session.set_object_user_text("obj", "_03_Type ID", "CW-01")
        self.session.set_object_user_text("obj", TYPE_ID_KEY, "CW-01")
        result = run_language(ask=lambda: "English", session=self.session)
        self.assertEqual(result.status, "ok_with_warnings")
        self.assertEqual(result.details["conflicts"], ("obj",))
        self.assertEqual(self.text(REMARKS_KEY), "舊")
        self.assertEqual(self.text("_08_Remarks*"), "new")
        self.assertEqual(self.text("_02_Construction*"), "新作")
        self.assertIsNone(self.text(TYPE_ID_KEY))
        self.assertTrue(self.session.get_view_state("obj").selected)

    def test_unwritable_object_keeps_its_data(self):
        class ReadOnly(MemorySession):
            def set_object_user_text(self, object_id, key, value):
                if object_id != "locked":
                    super().set_object_user_text(object_id, key, value)

        session = ReadOnly()
        session.add_object("locked", user_text={TYPE_ID_KEY: "CW-01"})
        self.use(EN)
        report = relabel_objects(session, ("locked",))
        self.assertEqual(report.failed, ("locked",))
        self.assertEqual(read_text(session, "locked", TYPE_ID_KEY), "CW-01")


class DisplayTests(LocaleCase):
    def test_data_viewer_field_names_follow_language(self):
        self.use(ZH)
        write_text(self.session, "obj", TYPE_ID_KEY, "CW-01")
        self.use(EN)
        report = inspect_object(self.session, "obj")
        text = format_report(report)
        self.assertIn("_03_Type ID", text)
        self.assertIsNone(CJK_RE.search(text), text)
        field = next(item for item in report.fields if item.key == TYPE_ID_KEY)
        self.assertEqual((field.value, field.source), ("CW-01", "canonical"))
        self.use(ZH)
        text = format_report(inspect_object(self.session, "obj"))
        self.assertIn("_03_ID編號", text)
        self.assertNotIn("_03_Type ID", text)
        self.assertIn(SPACE_DISPLAY_KEY + "、", text)

    def test_verify_labels_match_field_names(self):
        """檢核訊息的欄位叫法要和物件欄名一致。"""
        from loopflow.features.model_data.verify import field_labels

        for locale in (ZH, EN):
            self.use(locale)
            for key, label in field_labels().items():
                expected = stored_key(key).split("_", 2)[2].rstrip("*")
                self.assertEqual(label, expected, locale)

    def test_level_id_is_only_expected_on_boundaries(self):
        """樓層 ID 只寫在高程框與空間框，一般 3D 物件不列為缺值。"""
        level = usertext.LEVEL_ID_KEY
        for layer, shown in (
            ("M3D::02_Wall_牆面::Paint.油漆", False),
            ("M3D::_Data::Space_Boundaries", True),
            ("M3D::_Data::Level_Boundaries_FFL", True),
            ("M3D::_Data::Level_Boundaries_FL", True),
        ):
            for locale in (ZH, EN):
                self.use(locale)
                session = MemorySession()
                session.add_object("item", layer=layer)
                report = inspect_object(session, "item")
                self.assertEqual(level in report.missing_keys, shown, layer)
                self.assertEqual(stored_key(level) in format_report(report), shown, layer)

    def test_level_id_left_on_an_object_is_still_shown(self):
        self.use(EN)
        session = MemorySession()
        session.add_object("item", layer="M3D::02_Wall_牆面::Paint.油漆")
        session.set_object_user_text("item", usertext.LEVEL_ID_KEY, "abc")
        self.assertIn("_10_Level ID", format_report(inspect_object(session, "item")))

    def test_punctuation_helpers(self):
        self.use(ZH)
        self.assertEqual(i18n.join_items(("A", "B")), "A、B")
        self.assertEqual(i18n.join_clauses(("A", "B")), "A；B")
        self.assertEqual(i18n.labelled("A", "B"), "A：B")
        self.assertEqual(i18n.with_note("A", 1), "A（1）")
        self.assertEqual(i18n.as_sentence("A"), "A。")
        self.use(EN)
        for text in (
            i18n.join_items(("A", "B")),
            i18n.join_clauses(("A", "B")),
            i18n.join_columns(("A", "B")),
            i18n.labelled("A", "B"),
            i18n.with_note("A", 1),
            i18n.as_sentence("A"),
        ):
            self.assertIsNone(CJK_RE.search(text), text)

    def test_dialog_text_follows_language(self):
        from loopflow.platform.rhino.prompts import winforms_file_filter

        self.use(ZH)
        self.assertEqual((i18n.t("prompts.025"), i18n.t("nexus.028")), ("確定", "取消"))
        self.assertEqual(winforms_file_filter(""), "所有檔案 (*.*)|*.*")
        self.use(EN)
        self.assertEqual((i18n.t("prompts.025"), i18n.t("nexus.028")), ("OK", "Cancel"))
        self.assertEqual(winforms_file_filter(""), "All files (*.*)|*.*")

    def test_no_fullwidth_punctuation_is_hard_coded(self):
        """訊息裡的全形標點只能來自句子表或 i18n 的標點函式。"""
        marks = re.compile(r"[、；。：，（）　]")
        offenders = []
        for path in sorted((SRC / "loopflow").rglob("*.py")):
            if path.name == "i18n.py":
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            skipped = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                    skipped.add(id(node.value))
                # Nexus 清單的 title 是內部對照，畫面用句子表。
                if isinstance(node, ast.Dict):
                    for key, value in zip(node.keys, node.values):
                        if isinstance(key, ast.Constant) and key.value == "title":
                            skipped.add(id(value))
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Constant)
                    and isinstance(node.value, str)
                    and id(node) not in skipped
                    and marks.search(node.value)
                ):
                    offenders.append("%s:%s" % (path.name, node.lineno))
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
