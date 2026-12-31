# -*- coding: utf-8 -*-
"""AI 入口：不開視窗；缺答案時零寫入並回傳問題；給齊答案後結果與正式指令相同。"""
from __future__ import annotations

import inspect
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from loopflow import ai
from loopflow.ai.commands import COMMANDS, Spec, find
from loopflow.ai.overview import PARTS, bind_command, overview
from loopflow.command_catalog import CORE_COMMANDS as OFFICIAL
from loopflow.features.catalog.keys import CATALOG_ID_KEY
from loopflow.features.model_data.space import LEVEL_FFL_LAYER
from loopflow.features.tagger.keys import HEALTH_STATE_KEY, SOURCE_OBJECT_ID_KEY, TAG_ID_KEY
from loopflow.features.view.keys import VIEW_ID_KEY, VIEW_NAME_KEY
from loopflow.foundation import locale as locale_store
from loopflow.foundation import results
from loopflow.foundation.usertext import OBJECT_ID_KEY
from loopflow.platform.rhino import prompts
from loopflow.platform.rhino.memory import MemorySession

import test_catalog
import test_nexus_publish as model
import test_tagger_laser as laser
import test_tagger_layout_id as layout


def answers_asked(report):
    return [item["answer"] for item in report.get("questions", ())]


class AiEntryCase(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="loopflow-ai-")
        self.addCleanup(self._temp.cleanup)
        self.root = Path(self._temp.name)
        prefs = str(self.root / "preferences.json")
        patcher = mock.patch.dict(os.environ, {locale_store.PREFS_ENV: prefs})
        patcher.start()
        self.addCleanup(patcher.stop)
        locale_store.write_locale(locale_store.LOCALE_ZH_TW)

    def run_ai(self, command, session, **given):
        report = ai.execute(command, session, **given)
        json.dumps(report, ensure_ascii=False)
        return report

    def model_session(self):
        model._write_dictionary(self.root)
        session = model._session(self.root)
        model._add_space(session)
        model._add_wall(session)
        session.ensure_layer(LEVEL_FFL_LAYER)
        session.add_object("ffl", name="0", layer=LEVEL_FFL_LAYER)
        session.set_curve("ffl", [[-5, -5], [30, -5], [30, 30], [-5, 30]], closed=True)
        session.set_object_user_text("ffl", model.LEVEL_ID_KEY, model.LEVEL_A)
        return session


class CoverageTests(unittest.TestCase):
    def test_every_official_command_has_an_ai_form(self):
        names = [item.name for item in COMMANDS]
        self.assertEqual(len(names), len(set(names)))
        for command_id in OFFICIAL:
            self.assertIsNotNone(find(command_id), command_id)
        self.assertEqual(len(names), len(OFFICIAL))

    def test_every_window_is_routed(self):
        for name, value in vars(prompts).items():
            if not inspect.isfunction(value) or not name.startswith(("ask_", "pick_", "show_")):
                continue
            if name == "show_failure_popup":
                continue
            with prompts.answered_by(lambda prompt, _a, _k: "routed:" + prompt):
                self.assertEqual(value(), "routed:" + name)

    def test_windows_come_back_after_an_error(self):
        with self.assertRaises(ValueError):
            with prompts.answered_by(lambda *_a: None):
                raise ValueError("x")
        self.assertIsNone(prompts._responder)


class DispatchTests(AiEntryCase):
    def test_unknown_command_and_answer(self):
        session = laser._session()
        self.assertFalse(self.run_ai("LFNope", session)["ok"])
        report = self.run_ai("LFTaggerLaser", session, tag="tag", points=(1, 2))
        self.assertEqual(report["blocking"], ["unknown_answer"])
        self.assertIn("points", report["message"])

    def test_error_inside_a_command_is_reported(self):
        def boom(_session, _answers):
            raise RuntimeError("broken")

        with mock.patch.object(ai, "find", return_value=Spec("LFX", boom)):
            report = self.run_ai("LFX", MemorySession())
        self.assertEqual(report["status"], "failed")
        self.assertIn("broken", report["details"]["exception"])

    def test_unforeseen_window_becomes_a_question(self):
        def ask(_session, _answers):
            if prompts.ask_yes_no("繼續嗎？"):
                return results.ok("x", "wrote")
            return results.cancelled("x", "no")

        with mock.patch.object(ai, "find", return_value=Spec("LFX", ask)):
            report = self.run_ai("LFX", MemorySession())
        self.assertEqual(report["status"], "needs_input")
        self.assertEqual(answers_asked(report), ["unsupported:ask_yes_no"])

    def test_first_use_asks_for_the_language(self):
        os.environ[locale_store.PREFS_ENV] = str(self.root / "none.json")
        report = ai._prepare({})
        self.assertEqual(answers_asked(report), ["language"])
        self.assertIsNone(ai._prepare({"language": "en"}))
        self.assertEqual(locale_store.read_locale(), "en")


class NexusTests(AiEntryCase):
    def test_step_is_required(self):
        report = self.run_ai("LFNexus", self.model_session())
        self.assertEqual(answers_asked(report), ["step"])
        self.assertEqual(len(report["questions"][0]["options"]), 6)

    def test_write_needs_confirm_then_verify_and_publish(self):
        session = self.model_session()
        report = self.run_ai("LFNexus", session, step="write")
        self.assertEqual(report["status"], "needs_input")
        self.assertIsNone(session.get_object_user_text("wall", OBJECT_ID_KEY))
        report = self.run_ai("LFNexus", session, step="write", confirm=True)
        self.assertTrue(report["ok"], report)
        self.assertTrue(session.get_object_user_text("wall", OBJECT_ID_KEY))
        self.assertTrue(self.run_ai("LFNexus", session, step="verify")["ok"])
        official = model._registry_folder(self.root) / "Project_Registry.json"
        report = self.run_ai("LFPublishExchange", session)
        self.assertEqual(answers_asked(report), ["confirm"])
        self.assertFalse(official.exists())
        report = self.run_ai("LFPublishExchange", session, confirm=False)
        self.assertEqual(report["status"], "cancelled")
        self.assertFalse(official.exists())
        report = self.run_ai("LFPublishExchange", session, confirm=True)
        self.assertTrue(report["ok"], report)
        self.assertTrue(official.exists())
        self.assertEqual(ai._plain(overview(session))["registry_revision"], 1)

    def _files(self):
        found = (path for path in self.root.rglob("*") if path.is_file() and path.name != "preferences.json")
        return {path.relative_to(self.root).as_posix(): path.read_bytes() for path in found}

    def test_steps_ai_may_run_alone_write_nothing(self):
        session = self.model_session()
        self.run_ai("LFNexus", session, step="write", confirm=True)
        self.run_ai("LFPublishExchange", session, confirm=True)
        files, texts = self._files(), repr(session._object_meta)
        overview(session)
        self.assertTrue(self.run_ai("LFNexus", session, step="check")["ok"])
        self.assertTrue(self.run_ai("LFNexus", session, step="verify")["ok"])
        self.assertTrue(self.run_ai("LFDataViewer", session, objects=["wall"])["ok"])
        self.assertEqual((self._files(), repr(session._object_meta)), (files, texts))

    def test_first_check_only_creates_the_project_settings(self):
        path = self.root / "new.3dm"
        path.write_bytes(b"")
        self.run_ai("LFNexus", MemorySession(document_path=str(path)), step="check")
        self.assertEqual(set(self._files()), {"new.3dm", "_LoopFlow_Config/loopflow/LoopFlow_Project.json"})

    def test_old_project_record_asks_reuse_or_new(self):
        from loopflow.features.model_data import identity

        session = self.model_session()
        info = {"old_project_id": "舊案", "revision": 3}
        seen = []

        def apply(_session, choose_registry_action=None, **_kwargs):
            seen.append(choose_registry_action(info))
            return results.cancelled("apply_identity", "stop")

        with mock.patch.object(identity, "apply_identity", apply):
            report = self.run_ai("LFNexus", session, step="write", confirm=True)
            self.assertEqual(answers_asked(report), ["registry"])
            self.run_ai("LFNexus", session, step="write", confirm=True, registry="reuse")
        self.assertEqual(seen, [None, "reuse"])

    def test_object_in_two_spaces_asks_and_accepts_the_answer(self):
        session = self.model_session()
        session.add_object("s2", layer=model.SPACE_BOUNDARY_LAYER)
        session.set_curve("s2", [[10, 0], [20, 0], [20, 8], [10, 8]], closed=True)
        session.set_object_user_text("s2", model.SPACE_ID_KEY, "dddddddd-aaaa-4bbb-8bbb-bbbbbbbbbbbb")
        session.set_object_user_text("s2", model.SPACE_FRAME_DISPLAY_KEY, "臥室")
        session.set_object_user_text("s2", model.LEVEL_ID_KEY, model.LEVEL_A)
        session.set_bbox("wall", (8, 2, 0), (12, 3, 270))
        report = self.run_ai("LFNexus", session, step="write", confirm=True)
        self.assertEqual(answers_asked(report), ["spaces"])
        row = report["questions"][0]["options"][0]
        self.assertEqual((row["value"], sorted(row["spaces"])), ("wall", ["客廳", "臥室"]))
        report = self.run_ai("LFNexus", session, step="write", confirm=True, spaces={"wall": "臥室"})
        self.assertNotIn("questions", report)
        self.assertIn("臥室", [row["space"] for row in overview(session, "objects")["objects"]])

    def test_first_sync_asks_for_the_project_name_even_with_an_old_value(self):
        session = self.model_session()
        report = self.run_ai("LFNexus", session, step="sync")
        self.assertEqual(answers_asked(report), ["prefix", "dictionary"])
        self.assertEqual(report["questions"][0]["options"], [{"value": model.PROJECT_ID}])
        report = self.run_ai(
            "LFNexus", session, step="sync", prefix="新案", dictionary="LoopFlow_Dictionary.xlsx"
        )
        self.assertTrue(report["ok"], report)
        self.assertEqual(overview(session)["project"], "新案")
        self.assertTrue(self.run_ai("LFNexus", session, step="sync")["ok"])

    def test_space_step_lists_free_curves(self):
        session = self.model_session()
        session.add_object("free", layer=model.SPACE_BOUNDARY_LAYER)
        session.set_curve("free", [[0, 0], [5, 0], [5, 5]], closed=True)
        report = self.run_ai("LFNexus", session, step="space")
        self.assertEqual(answers_asked(report), ["objects", "name"])
        self.assertEqual([row["value"] for row in report["questions"][0]["options"]], ["free"])


class LayoutTests(AiEntryCase):
    def test_laser_lists_tags_and_binds(self):
        session = laser._session()
        session.set_layout_pages(["P1"])
        session.add_object_to_layout_page("P1", "tag")
        report = self.run_ai("LFTaggerLaser", session)
        self.assertIn("tag", answers_asked(report))
        report = self.run_ai("LFTaggerLaser", session, tag="tag")
        self.assertEqual(answers_asked(report), ["point"])
        self.assertIsNone(session.get_object_user_text("tag", TAG_ID_KEY))
        report = self.run_ai("LFTaggerLaser", session, tag="tag", point=(10, 5))
        self.assertTrue(report["ok"], report)
        self.assertEqual(
            session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), laser.OBJECT_ID
        )
        row = overview(session, "tags")["tags"][0]
        self.assertTrue(row["bound"])
        self.assertEqual(row["bind"], "LFTaggerLaser")
        self.assertEqual(row["source"], laser.OBJECT_ID)

    def test_tag_without_a_source_is_called_unbound(self):
        """TAG-O 會把沒綁定的 Tag 也記成 broken，直接轉述會讓人以為綁定壞了。"""
        session = laser._session()
        session.set_layout_pages(["P1"])
        session.add_object_to_layout_page("P1", "tag")
        session.set_object_user_text("tag", HEALTH_STATE_KEY, "broken")
        row = overview(session, "tags")["tags"][0]
        self.assertEqual((row["bound"], row["health"], row["source"]), (False, "unbound", ""))

    def test_every_tag_template_says_which_command_binds_it(self):
        expected = {
            "TAG_HEIGHT_LASER": "LFTaggerLaser", "TAG_FINISH_LASER": "LFTaggerLaser",
            "TAG_HEIGHT_GRAB": "LFTaggerGrab", "TAG_FINISH_GRAB": "LFTaggerGrab", "TAG_ITEM": "LFTaggerGrab",
            "TAG_SECTION_DETAIL": "LFTaggerIndex", "TAG_ELEV": "LFTaggerIndex",
            "TAG_DW": "", "TAG_ELEV_0": "",
        }
        self.assertEqual({name: bind_command(name) for name in expected}, expected)

    def test_running_watch_reports_the_latest_refresh(self):
        from loopflow.features.worksession.sync import STICKY_KEY
        from loopflow.platform.rhino import worksession

        monitor = types.SimpleNamespace(active=True, last_note="已更新 Worksession 參照。", directory="x", stop=lambda: None)
        with mock.patch.object(worksession, "sticky_store", lambda: {STICKY_KEY: monitor}):
            report = self.run_ai("LFSyncWorksession", laser._session(), watch=True)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["details"]["last"], "已更新 Worksession 參照。")

    def test_missing_objects_are_asked_again(self):
        session = laser._session()
        for command, given in (
            ("LFTaggerGrab", {"tag": "nope", "source": "wall"}),
            ("LFDataViewer", {"objects": ["wall", "nope"]}),
            ("LFAnchorFrame", {"objects": "nope"}),
        ):
            report = self.run_ai(command, session, **given)
            self.assertEqual(report["status"], "needs_input", report)
            self.assertIn("nope", report["questions"][0]["message"])

    def test_laser_overlap_returns_both_sources(self):
        session = laser._session()
        session.add_object("beam", layer="M3D::FF", user_text={OBJECT_ID_KEY: laser.STRUCTURE_ID})
        session.set_ray_hits([
            {"object_id": oid, "dist": dist, "hit_type": "FRONTAL", "layer": name, "name": ""}
            for oid, dist, name in (("wall", 100.0, laser.SOURCE_LAYER), ("beam", 120.0, "M3D::FF"))
        ])
        report = self.run_ai("LFTaggerLaser", session, tag="tag", point=(10, 5))
        self.assertEqual(answers_asked(report), ["source"])
        report = self.run_ai("LFTaggerLaser", session, tag="tag", point=(10, 5), source="beam")
        self.assertTrue(report["ok"], report)

    def test_pages_tell_which_section_a_detail_shows(self):
        session = laser._session()
        session.set_layout_pages(["P1"])
        session.set_object_user_text("frame", VIEW_NAME_KEY, "SEC_Plan")
        session.set_object_user_text("frame", VIEW_ID_KEY, laser.STRUCTURE_ID)
        session.add_object("d1")
        session.set_bbox("d1", (10, 20, 0), (110, 90, 0))
        session.set_layout_details([{"layout": "P1", "page_number": 1, "detail_id": "d1", "dv_name": ""}])
        session.set_detail_model_point("d1", (10, 5, 0))
        detail = overview(session, "pages")["pages"][0]["details"][0]
        self.assertEqual((detail["section"], detail["box"]), ("SEC_Plan", [10, 20, 110, 90]))

    def test_layout_id_returns_the_table_first(self):
        session = layout._session([layout.START_IN, "天花詳圖"])
        layout._add_block(session, "frame-1", layout.START_IN, "Sample_Frame")
        layout._add_block(session, "frame-2", "天花詳圖", "Sample_Frame")
        pages = [page["name"] for page in session.listed_layout_pages()]
        report = self.run_ai("LFTaggerLayoutID", session)
        self.assertEqual(report["status"], "needs_input", report)
        question = report["questions"][-1]
        self.assertEqual(question["answer"], "confirm")
        self.assertTrue(question["rows"])
        self.assertEqual([page["name"] for page in session.listed_layout_pages()], pages)
        self.assertTrue(self.run_ai("LFTaggerLayoutID", session, confirm=True)["ok"])

    def test_infuser_part_asks_for_a_page_and_keeps_the_view(self):
        session = laser._session()
        session.set_layout_pages(["P1", "P2"])
        session.set_layout_active(False)
        report = self.run_ai("LFInfuserPart", session)
        self.assertEqual(answers_asked(report), ["page"])
        self.run_ai("LFInfuserPart", session, page="P2")
        self.assertFalse(session.is_layout_active())

    def test_anchor_frame_answers(self):
        report = self.run_ai("LFAnchorFrame", laser._session())
        self.assertEqual(report["status"], "needs_input")
        self.assertIn("objects", answers_asked(report))

    def test_unanswered_command_leaves_the_file_unmodified(self):
        session = laser._session()
        session.set_current_layout_page("P1")
        session.set_document_modified(False)
        self.run_ai("LFAnchorFrame", session)
        self.assertTrue(session.is_layout_active())
        self.assertFalse(session.document_modified())

    def test_viewer_reads_given_objects(self):
        session = self.model_session()
        report = self.run_ai("LFDataViewer", session, objects="wall")
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["details"]["reports"])


class CatalogTests(AiEntryCase):
    def session(self):
        session = test_catalog._session()
        session.set_layout_pages(["P1"])
        test_catalog._add_sheet(session, "P1", test_catalog.SHEET_A, "IN 101", "一樓", 1)
        for oid, x in (("n1", 100), ("m1", 180)):
            session.add_point(oid, (x, 200, 0), layer="0")
            session.add_object_to_layout_page("P1", oid)
        return session

    def test_whole_catalog_flow(self):
        session = self.session()
        self.assertEqual(answers_asked(self.run_ai("LFCatalog", session)), ["action"])
        first = self.run_ai("LFCatalog", session, action="number_points", points=["n1"])
        self.assertTrue(first["ok"], first)
        self.assertTrue(self.run_ai("LFCatalog", session, action="name_points", points=["m1"])["ok"])
        self.assertEqual(
            session.get_object_user_text("n1", CATALOG_ID_KEY),
            session.get_object_user_text("m1", CATALOG_ID_KEY),
        )
        report = self.run_ai("LFCatalog", session, action="build")
        self.assertEqual(answers_asked(report), ["sheets"])
        self.assertEqual(report["questions"][0]["options"][0]["label"], "P1")
        report = self.run_ai("LFCatalog", session, action="build", sheets=["P1"])
        self.assertEqual(answers_asked(report), ["confirm"])
        report = self.run_ai("LFCatalog", session, action="build", sheets=["P1"], confirm=True)
        self.assertTrue(report["ok"], report)
        target = self.root / "index.txt"
        report = self.run_ai("LFCatalog", session, action="export", path=str(target))
        self.assertTrue(report["ok"], report)
        self.assertIn("IN 101", target.read_text(encoding="utf-8-sig"))
        self.assertEqual(answers_asked(self.run_ai("LFCatalog", session, action="reset")), ["confirm"])
        self.assertTrue(self.run_ai("LFCatalog", session, action="reset", confirm=True)["ok"])


class OverviewTests(AiEntryCase):
    def test_overview_is_read_only_and_every_part_works(self):
        session = self.model_session()
        session.set_document_modified(False)
        report = ai._plain(overview(session))
        self.assertEqual(report["counts"]["objects"], 1)
        for part in PARTS:
            self.assertTrue(ai._plain(overview(session, part))["ok"], part)
        self.assertFalse(overview(session, "nope")["ok"])
        self.assertFalse(session.document_modified())
        json.dumps(report, ensure_ascii=False)

    def test_overview_counts_empty_sections(self):
        session = laser._session()
        session.add_object("section", name="A-A", layer="A-A")
        session.set_block("section", (0.0, 0.0, 0.0), name="A-A")
        session.add_clipping_plane("cp-empty", name="A-A", section_bbox_local=(0.0, 0.0, 1.0, 1.0))
        self.assertEqual(overview(session)["counts"]["empty_sections"], 0)
        session.set_block_empty("section")
        self.assertEqual(overview(session)["counts"]["empty_sections"], 1)

    def test_long_messages_are_shortened(self):
        self.assertLess(len(ai._shorten("字" * 9000)), 3010)

    def test_long_lists_report_their_total(self):
        self.assertEqual(ai._plain(list(range(500)))[-1], "... 500 total")


class CommandLineTests(unittest.TestCase):
    """AI 經 MCP 的命令列執行 LF 指令時，不開視窗，改回傳怎麼取得說明。"""

    def _run(self, capturing):
        import io
        from contextlib import redirect_stdout

        import loopflow.runners  # noqa: F401  先載入，免得還原 sys.modules 時被移除
        from loopflow.bootstrap import run_command

        rhino = types.SimpleNamespace(RhinoApp=types.SimpleNamespace(CommandWindowCaptureEnabled=capturing))
        printed = io.StringIO()
        with mock.patch.dict(sys.modules, {"Rhino": rhino}), mock.patch(
            "loopflow.foundation.templates.seed_official_templates"
        ), mock.patch("loopflow.features.document.language.ensure_locale", return_value=None), mock.patch(
            "loopflow.runners.dispatch", return_value=results.ok("x", "ran")
        ) as dispatch, redirect_stdout(printed):
            result = run_command("LF_Data_Viewer")
        return result, dispatch, printed.getvalue()

    def test_command_run_by_ai_returns_how_to_read_the_guide(self):
        result, dispatch, printed = self._run(True)
        dispatch.assert_not_called()
        self.assertEqual(result.status, "blocked")
        self.assertIn("ai.guide()", printed)
        self.assertIn(repr(str(SRC)), printed)

    def test_the_printed_code_really_prints_the_guide(self):
        import subprocess

        from loopflow.ai.entry import guide_code

        done = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", "-c", guide_code(SRC)], capture_output=True, timeout=60
        )
        self.assertIn("LFNexus", done.stdout.decode("utf-8"), done.stderr)

    def test_command_run_by_a_person_is_unchanged(self):
        for capturing in (False, None):
            result, dispatch, printed = self._run(capturing)
            dispatch.assert_called_once_with("LF_Data_Viewer")
            self.assertNotIn("ai.guide()", printed)


class GuideTests(unittest.TestCase):
    """說明與程式必須一致：AI 只靠說明操作。"""

    def setUp(self):
        docs = WIP / "docs" / "AI操作說明"
        self.guides = [(docs / name).read_text(encoding="utf-8") for name in ("AI_GUIDE_TW.md", "AI_GUIDE.md")]

    def test_guides_name_every_command_and_answer(self):
        for guide in self.guides:
            for spec in COMMANDS:
                for word in (spec.name,) + tuple(spec.answers):
                    self.assertIn("`%s`" % word, guide.replace('step="', "`").replace('"`', "`"), word)
            for part in PARTS:
                self.assertIn("`%s`" % part, guide)

    def test_guides_have_the_same_shape(self):
        shape = lambda text: [line.split()[0] for line in text.splitlines() if line.startswith(("#", "|", "- ", "```"))]
        self.assertEqual(shape(self.guides[0]), shape(self.guides[1]))

    def test_guides_do_not_trust_the_registered_plugin_path(self):
        for guide in self.guides:
            self.assertNotIn("PathFromId", guide)
            self.assertIn("GetAssemblies", guide)
            self.assertIn("empty_sections", guide)

    def test_guide_is_part_of_the_package(self):
        self.assertIn("LFNexus", ai.guide())

    def test_user_manuals_can_be_read_by_topic(self):
        from loopflow.foundation.templates import HELP_TOPICS

        words = {"overview": "LFTagO", "commands": "LFAnchorFrame", "dictionary": "Q_05", "tags": "TAG_ELEV_0"}
        self.assertEqual(set(HELP_TOPICS), set(words))
        for english in (False, True):
            with mock.patch("loopflow.foundation.i18n.is_english", return_value=english):
                for topic, word in words.items():
                    self.assertIn(word, ai.guide(topic))
        for guide in self.guides:
            for topic in words:
                self.assertIn('`ai.guide("%s")`' % topic, guide)
        self.assertIn("overview", ai.guide("nothing"))

    def test_guides_give_the_website_as_a_supplement(self):
        for guide in self.guides:
            last = guide[guide.index("\n## 10."):]
            for page in ("", "/discussions", "/issues"):
                self.assertIn("https://github.com/ChihyuTsai-Oli/LoopFlow%s" % page, last)

    def test_guides_say_document_opens_windows_for_the_user(self):
        """使用者說「執行 LFDocument 取得說明」時，已讀到說明的 AI 不必再開網頁與資料夾。"""
        for guide in self.guides:
            row = next(line for line in guide.splitlines() if line.startswith("| `LFDocument`"))
            self.assertIn("`ai.guide()`", row)

    def test_user_manuals_are_packed(self):
        from loopflow.foundation.templates import HELP_FILES

        script = (WIP / "packaging" / "g02-spike" / "build.ps1").read_text(encoding="utf-8")
        for name in HELP_FILES:
            self.assertIn('"%s"' % name, script)


if __name__ == "__main__":
    unittest.main()
