# -*- coding: utf-8 -*-
"""確認 2.0 套件可載入，且 Nexus 入口不假裝功能完成。"""
from __future__ import annotations

import ast
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
ENTRY = SRC / "entrypoints" / "LF_Nexus.py"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


class ImportSmokeTests(unittest.TestCase):
    def test_package_imports(self):
        import loopflow
        from loopflow import bootstrap, command_catalog

        self.assertEqual(loopflow.__version__, "2.6.0")
        self.assertTrue(callable(bootstrap.run_command))
        self.assertGreaterEqual(len(command_catalog.CORE_COMMANDS), 1)

    def test_catalog_lists_nexus_console(self):
        from loopflow.command_catalog import CORE_COMMANDS, get_command

        self.assertIn("LF_Nexus", CORE_COMMANDS)
        spec = get_command("LF_Nexus")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["entrypoint"], "LF_Nexus.py")
        self.assertEqual(spec["task"], "C02/menu")

    def test_catalog_lists_catalog(self):
        from loopflow.command_catalog import get_command

        spec = get_command("LF_Catalog")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["entrypoint"], "LF_Catalog.py")
        self.assertEqual(spec["task"], "E05")

    def test_catalog_lists_duplicate_layout(self):
        from loopflow.command_catalog import get_command

        spec = get_command("LF_Duplicate_Layout")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["entrypoint"], "LF_Duplicate_Layout.py")
        self.assertEqual(spec["task"], "E03")

    def test_catalog_lists_sync_worksession(self):
        from loopflow.command_catalog import get_command

        spec = get_command("LF_Sync_Worksession")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["entrypoint"], "LF_Sync_Worksession.py")
        self.assertEqual(spec["task"], "E04")

    def test_catalog_lists_document(self):
        from loopflow.command_catalog import get_command

        spec = get_command("LF_Document")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["entrypoint"], "LF_Document.py")
        self.assertEqual(spec["task"], "E06")

    def test_catalog_lists_language(self):
        from loopflow.command_catalog import get_command

        spec = get_command("LF_Language")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["entrypoint"], "LF_Language.py")
        self.assertEqual(spec["task"], "G02/locale")

    def test_catalog_lists_data_viewer(self):
        from loopflow.command_catalog import get_command

        spec = get_command("LF_Data_Viewer")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["entrypoint"], "LF_Data_Viewer.py")
        self.assertEqual(spec["task"], "C04")

    def test_catalog_replaces_retired_command_ids(self):
        from loopflow.command_catalog import CORE_COMMANDS, get_command

        for retired in ("LF_Push_3D_to_JSON", "LF_Dictionary_Editor"):
            self.assertNotIn(retired, CORE_COMMANDS)
            self.assertIsNone(get_command(retired))
        for current in (
            "LF_Open_Dictionary",
            "LF_Open_Dictionary_Export",
            "LF_Export_Type_Layers",
            "LF_Publish_Exchange",
        ):
            self.assertIn(current, CORE_COMMANDS)
            self.assertEqual(get_command(current)["status"], "ready")

    def test_every_ready_command_has_runner_and_entrypoint(self):
        from loopflow.command_catalog import ready_command_ids
        from loopflow.runners import RUNNERS

        ready = ready_command_ids()
        self.assertEqual(sorted(ready), sorted(RUNNERS))
        for command_id in ready:
            self.assertTrue((SRC / "entrypoints" / ("%s.py" % command_id)).is_file(), command_id)

    def test_unimplemented_command_reports_not_implemented(self):
        from loopflow.bootstrap import run_command
        from loopflow.command_catalog import CORE_COMMANDS, get_command

        self.assertIn("LF_Document", CORE_COMMANDS)
        self.assertEqual(get_command("LF_Document")["status"], "ready")

        with redirect_stdout(io.StringIO()):
            result = run_command("LF_Document")
        self.assertFalse(result.ok)
        self.assertNotEqual(result.status, "not_implemented")
        with redirect_stdout(io.StringIO()):
            result = run_command("LF_Sync_Worksession")
        self.assertFalse(result.ok)
        self.assertNotEqual(result.status, "not_implemented")
        with redirect_stdout(io.StringIO()):
            result = run_command("LF_Duplicate_Layout")
        self.assertFalse(result.ok)
        self.assertNotEqual(result.status, "not_implemented")
        with redirect_stdout(io.StringIO()):
            result = run_command("LF_Extract_CP")
        self.assertFalse(result.ok)
        self.assertNotEqual(result.status, "not_implemented")

    def test_run_command_does_not_claim_scan_success(self):
        from loopflow.bootstrap import run_command

        with redirect_stdout(io.StringIO()):
            result = run_command("LF_Nexus")
        self.assertFalse(result.ok)
        self.assertNotEqual(result.status, "ok")
        self.assertNotIn("套用完成", result.message)
        self.assertNotIn("已發布", result.message)

    def test_unknown_command_is_rejected(self):
        from loopflow.bootstrap import run_command

        with redirect_stdout(io.StringIO()):
            result = run_command("LF_Cabinet_Suite")
        self.assertFalse(result.ok)
        self.assertEqual(result.status, "unknown_command")

    def test_nexus_entrypoint_has_no_rhino_or_feature_code(self):
        source = ENTRY.read_text(encoding="utf-8")
        tree = ast.parse(source)
        self.assertIsInstance(tree, ast.Module)
        for forbidden in ("rhinoscriptsyntax", "Rhino", "scriptcontext", "Scan", "Apply"):
            self.assertNotIn(forbidden, source)

    def test_entrypoint_script_loads(self):
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        env["LOOPFLOW_PREFS_PATH"] = str(WIP / "tests" / "_absent_preferences.json")
        with tempfile.TemporaryDirectory(prefix="loopflow-smoke-") as raw:
            env["LOOPFLOW_TEMPLATES_DEST"] = raw  # 不寫進使用者的「文件\\LoopFlow」
            completed = subprocess.run(
                [sys.executable, str(ENTRY)],
                cwd=str(WIP.parent),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertNotIn("套用完成", completed.stdout)
        self.assertTrue(
            any(
                token in completed.stdout
                for token in (
                    "不在 Rhino",
                    "請先把這份檔案存成",
                    "Rhino is not available",
                    "Save this file as a .3dm",
                )
            ),
            completed.stdout,
        )


if __name__ == "__main__":
    unittest.main()
