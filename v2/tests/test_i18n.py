# -*- coding: utf-8 -*-
"""畫面句子表：與定稿一致；未記住語系時用英文。"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
TOOLS = WIP / "tools"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import build_i18n_catalog  # noqa: E402
from loopflow.foundation import i18n  # noqa: E402
from loopflow.foundation import locale as locale_store  # noqa: E402


class I18nCatalogTests(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.get(locale_store.PREFS_ENV)
        self._dir = tempfile.TemporaryDirectory()
        self._path = Path(self._dir.name) / "preferences.json"
        os.environ[locale_store.PREFS_ENV] = str(self._path)

    def tearDown(self):
        if self._old is None:
            os.environ.pop(locale_store.PREFS_ENV, None)
        else:
            os.environ[locale_store.PREFS_ENV] = self._old
        self._dir.cleanup()

    def test_stop_messages_give_an_action_in_both_languages(self):
        catalog = i18n.load_catalog()
        for key, zh, en in (
            ("anchor_frame.005", "輸入", "enter"),
            ("data_viewer.018", "版本", "version"),
            ("dictionary.002", "範本", "template"),
            ("duplicate_layout.010", "選", "select"),
            ("extract_cp.018", "建立", "create"),
            ("grab.001", "選", "select"),
            ("index.003", "選", "select"),
            ("laser.015", "重疊", "overlap"),
            ("infuser.012", "Grab", "grab"),
            ("layout_id.009", "圖框", "frame"),
            ("nexus_metadata.025", "輸入", "enter"),
            ("registry.082", "回報", "report"),
            ("rhino.011", "回報", "report"),
            ("tag_o.015", "建立", "create"),
        ):
            with self.subTest(key=key):
                self.assertIn("請", catalog[key]["zh-TW"])
                self.assertIn(zh, catalog[key]["zh-TW"].split("請")[-1])
                self.assertIn(en, catalog[key]["en"].lower().split(". ")[-1])

    def test_catalog_matches_final_markdown(self):
        i18n._CACHE = None
        rows = build_i18n_catalog.build()
        existing = i18n.load_catalog()
        self.assertEqual(existing, rows)
        self.assertGreaterEqual(len(rows), 600)
        self.assertIn("nexus.033", rows)

    def test_unset_locale_defaults_to_english(self):
        self.assertIsNone(locale_store.read_locale())
        self.assertEqual(i18n.current_locale(), locale_store.LOCALE_EN)
        self.assertEqual(
            i18n.t("nexus.022"),
            i18n.load_catalog()["nexus.022"]["en"],
        )

    def test_traditional_chinese_locale_uses_catalog_zh(self):
        locale_store.write_locale(locale_store.LOCALE_ZH_TW)
        self.assertEqual(
            i18n.t("nexus.022"),
            i18n.load_catalog()["nexus.022"]["zh-TW"],
        )

    def test_english_locale_uses_catalog_en(self):
        locale_store.write_locale(locale_store.LOCALE_EN)
        self.assertEqual(
            i18n.t("nexus.022"),
            "2  Sync Type Layers from Dictionary",
        )

    def test_apply_message_english_has_no_chinese_leftover(self):
        from loopflow.features.project.console import compose_scan_apply_message
        from loopflow.foundation import results

        locale_store.write_locale(locale_store.LOCALE_EN)
        identity = results.ok(
            "apply",
            "",
            details={"applied": list(range(46)), "count": 46},
        )
        placement = results.ok(
            "apply",
            "",
            details={"applied": ["a"], "ext": []},
        )
        message = compose_scan_apply_message("apply", identity, placement)
        self.assertEqual(
            message,
            "Updated 46 objects with ID/Type, Space/elevation. Run Nexus 6 to verify before publishing.",
        )
        self.assertNotIn("不可發布", message)
        self.assertNotIn("、", message)

    def test_english_identity_path_and_recovery_errors(self):
        from loopflow.features.model_data.identity_map import IdentityMapError, validate_map
        from loopflow.foundation.paths import normalize_dictionary_filename
        from loopflow.platform.rhino.memory import MemorySession
        from loopflow.platform.rhino.session import run_guarded

        locale_store.write_locale(locale_store.LOCALE_EN)
        with self.assertRaises(IdentityMapError) as caught:
            validate_map({"version": 99})
        path = normalize_dictionary_filename("bad?.xlsx")
        def fail(_):
            raise RuntimeError("test")

        restored = run_guarded(MemorySession(), fail)
        for message in (str(caught.exception), path.message, restored.message):
            with self.subTest(message=message):
                self.assertNotRegex(message, "[一-鿿]")
                self.assertRegex(message, "[A-Za-z]")
        self.assertIn("report", restored.message.lower())

    def test_open_check_message_english(self):
        locale_store.write_locale(locale_store.LOCALE_EN)
        self.assertEqual(
            i18n.t("nexus.001"),
            i18n.load_catalog()["nexus.001"]["en"],
        )
        self.assertEqual(
            i18n.t("catalog.001"),
            i18n.load_catalog()["catalog.001"]["en"],
        )
        self.assertEqual(
            i18n.t("prompts.014"),
            i18n.load_catalog()["prompts.014"]["en"],
        )


if __name__ == "__main__":
    unittest.main()
