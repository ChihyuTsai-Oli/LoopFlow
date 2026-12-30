# -*- coding: utf-8 -*-
"""D02 Tagger Laser：固定 View transform 射線，只寫 binding。"""
from __future__ import annotations

import copy
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
ENTRY = SRC / "entrypoints" / "LF_Tagger_Laser.py"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loopflow.features.tagger.keys import (
    BINDING_MODE_KEY,
    LOCK_LEGACY_KEY,
    LOCK_LEGACY_HINT,
    LOCK_STATE_KEY,
    SOURCE_BLOCK_NAME_KEY,
    SOURCE_OBJECT_ID_KEY,
    TAG_ID_KEY,
    TEMPLATE_ID_KEY,
)
from loopflow.features.tagger.laser import (
    apply_live_view_origins,
    bind_laser_hit,
    choice_labels,
    choose_view_frame,
    cluster_hits,
    debug_ray_enabled,
    debug_ray_end,
    frame_choice_label,
    hit_choice_label,
    origin_behind_plane,
    run_tagger_laser,
    view_frames_containing,
)
from loopflow.platform.rhino.live import LiveSession
import loopflow.features.tagger.laser as laser_mod

laser_mod.DRAW_DEBUG_RAY = False
from loopflow.features.tagger.templates import load_tag_templates
from loopflow.features.view.keys import (
    CLIPPING_PLANE_ID_KEY,
    SCHEMA_ID_KEY,
    VIEW_NAME_KEY,
    VIEW_SCHEMA_ID,
    VIEW_TRANSFORM_KEY,
)
from loopflow.features.view.transform import build_transform, encode_transform, ray_from_transform
from loopflow.foundation.usertext import OBJECT_ID_KEY
from loopflow.platform.rhino.memory import MemorySession
from loopflow.platform.rhino.state import ObjectViewState

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_fixture import bind_project  # noqa: E402

PROJECT_ID = "大安邸"
OBJECT_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
SOURCE_LAYER = "M3D::02_Wall_牆面::_Partition_Lightweight.輕隔間"


class DrawingBoundsTests(unittest.TestCase):
    def test_cross_frame_geometry_does_not_move_laser_center(self):
        def box(min_x, min_y, max_x, max_y):
            return SimpleNamespace(
                Min=SimpleNamespace(X=min_x, Y=min_y),
                Max=SimpleNamespace(X=max_x, Y=max_y),
            )

        frame = (1933.693, -18.165, 0, 2357.693, 405.835, 0)
        self.assertFalse(
            LiveSession._within_frame(
                None, box(829.697, -414.039, 3580.185, 805.708), frame
            )
        )
        self.assertTrue(
            LiveSession._within_frame(
                None, box(1983.693, 31.835, 2307.693, 355.835), frame
            )
        )


class _Box:
    """只夠 LiveSession 找剖面中心用的 BoundingBox。"""

    def __init__(self, box=None):
        self.box = box

    @property
    def IsValid(self):
        return self.box is not None

    @property
    def Min(self):
        return SimpleNamespace(X=self.box[0], Y=self.box[1], Z=0.0)

    @property
    def Max(self):
        return SimpleNamespace(X=self.box[2], Y=self.box[3], Z=0.0)

    def Union(self, other):
        if self.box is None:
            self.box = other.box
            return
        a, b = self.box, other.box
        self.box = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


class _EmptyBox:
    def __get__(self, _instance, _owner):
        return _Box()


class _BoundingBox:
    Empty = _EmptyBox()


class _Geometry:
    def __init__(self, box):
        self.box = box

    def GetBoundingBox(self, _accurate):
        return _Box(self.box)

    def Duplicate(self):
        return type(self)(self.box)

    def Transform(self, _xform):
        return True


class _Curve(_Geometry):
    pass


class _Hatch(_Geometry):
    pass


class _BlockGeometry(_Geometry):
    pass


class _InstanceObject(SimpleNamespace):
    pass


class PaperSpaceCenterTests(unittest.TestCase):
    """平面圖靠近原點時，Layout 紙面座標會落進框內，不可拉動剖面中心。"""

    FRAME = (0.0, 0.0, 0.0, 400.0, 400.0, 0.0)
    SECTION = (62, 34, 386, 362)
    CENTER_BOX = (62, 34, 0, 386, 362, 0)

    def _session(self, objects):
        geometry = SimpleNamespace(
            BoundingBox=_BoundingBox,
            Hatch=_Hatch,
            Curve=_Curve,
            TextEntity=type("TextEntity", (), {}),
            TextDot=type("TextDot", (), {}),
            InstanceReferenceGeometry=_BlockGeometry,
        )
        session = LiveSession.__new__(LiveSession)
        session._rhino = SimpleNamespace(
            Geometry=geometry,
            DocObjects=SimpleNamespace(
                InstanceObject=_InstanceObject,
                ActiveSpace=SimpleNamespace(ModelSpace="model", PageSpace="page"),
            ),
        )
        session._iter_rhino_objects = lambda include_linked=True: tuple(objects)
        session._object_layer_path = lambda item: item.Layer
        session.object_bbox = lambda _object_id: self.FRAME
        return session

    @staticmethod
    def _item(object_id, box, *, space, layer, geometry=_Curve, kind=SimpleNamespace, **extra):
        return kind(
            Id=object_id,
            Geometry=geometry(box),
            Attributes=SimpleNamespace(Space=space),
            Layer=layer,
            IsReference=False,
            **extra
        )

    def _block(self, object_id, box, *, space):
        member = self._item("m-" + object_id, box, space="model", layer="SEC_Plan::Curve")
        return self._item(
            object_id,
            box,
            space=space,
            layer="SEC_Plan",
            geometry=_BlockGeometry,
            kind=_InstanceObject,
            InstanceDefinition=SimpleNamespace(GetObjects=lambda: (member,)),
            InstanceXform=None,
        )

    def test_layout_curve_does_not_replace_block_section_center(self):
        tag = self._item("tag", (58, 79, 68, 88), space="page", layer="Layout::L_TAG")
        session = self._session((tag, self._block("section", self.SECTION, space="model")))
        self.assertEqual(session.drawing_content_bbox("frame"), self.CENTER_BOX)

    def test_layout_curve_does_not_join_loose_section(self):
        tag = self._item("tag", (1, 1, 5, 5), space="page", layer="SEC_Plan::Hatch", geometry=_Hatch)
        cut = self._item("cut", self.SECTION, space="model", layer="SEC_Plan::Hatch", geometry=_Hatch)
        session = self._session((tag, cut))
        self.assertEqual(session.drawing_content_bbox("frame"), self.CENTER_BOX)

    def test_layout_block_does_not_move_section_center(self):
        title = self._block("title", (0, 0, 40, 30), space="page")
        session = self._session((title, self._block("section", self.SECTION, space="model")))
        self.assertEqual(session.drawing_content_bbox("frame"), self.CENTER_BOX)


class _Vec:
    def __init__(self, x, y, z):
        self.X, self.Y, self.Z = float(x), float(y), float(z)

    def DistanceTo(self, other):
        return ((self.X - other.X) ** 2 + (self.Y - other.Y) ** 2 + (self.Z - other.Z) ** 2) ** 0.5


class OpeningRayTests(unittest.TestCase):
    """射線穿過門窗開口時，不可把開口當成牆面。"""

    def _hits(self, *objects):
        def curve_brep(line, brep, _tolerance):
            points = [_Vec(x, 0, 0) for x in brep.points if x <= line.end.X]
            overlaps = [SimpleNamespace(PointAtStart=_Vec(a, 0, 0), PointAtEnd=_Vec(b, 0, 0))
                        for a, b in brep.overlaps]
            return bool(points or overlaps), overlaps, points

        # RayShoot 會回報開口所在的平面，實際沒有碰到物件。
        ray_shoot = lambda _ray, breps, _count: [_Vec(breps[0].plane, 0, 0)]
        session = LiveSession.__new__(LiveSession)
        session._rhino = SimpleNamespace(Geometry=SimpleNamespace(
            Point3d=_Vec,
            Vector3d=_Vec,
            Ray3d=lambda point, direction: SimpleNamespace(Position=point, Direction=direction),
            LineCurve=lambda start, end: SimpleNamespace(start=start, end=end),
            Intersect=SimpleNamespace(Intersection=SimpleNamespace(
                CurveBrep=curve_brep, RayShoot=ray_shoot)),
        ))
        session._sc = SimpleNamespace(doc=SimpleNamespace(
            ModelAbsoluteTolerance=0.1,
            Layers=[SimpleNamespace(IsVisible=True, FullPath="M3D::Tiles", Name="Tiles")]))
        session._iter_rhino_objects = lambda include_linked=True: objects
        session._object_uuid_text = lambda item: item.Id
        session._breps_from_obj = lambda item: item.breps
        session._meshes_from_obj = lambda _item: ()
        session._hit_normal = lambda _breps, _point: None
        session._hit_type_from_normal = lambda _ray, _normal: "FRONTAL"
        return {hit["object_id"]: hit["dist"] for hit in session.shoot_ray_hits((0, 0, 0), (1, 0, 0))}

    @staticmethod
    def _object(object_id, *points, plane=90.0, overlaps=()):
        far = max(points + (plane,))
        brep = SimpleNamespace(
            points=points, overlaps=overlaps, plane=plane,
            GetBoundingBox=lambda _accurate: SimpleNamespace(
                GetCorners=lambda: (_Vec(0, 0, 0), _Vec(far, 0, 0))))
        return SimpleNamespace(
            Id=object_id, IsHidden=False, breps=[brep],
            Attributes=SimpleNamespace(LayerIndex=0, Name=""))

    def test_ray_through_opening_skips_the_wall(self):
        wall = self._object("wall")
        toilet = self._object("toilet", 160.0, 140.0, plane=140.0)
        self.assertEqual(self._hits(wall, toilet), {"toilet": 140.0})

    def test_ray_along_a_face_hits_its_near_end(self):
        floor = self._object("floor", overlaps=((80.0, 30.0),))
        self.assertEqual(self._hits(floor), {"floor": 30.0})


STRUCTURE_LAYER = "M3D::00_STR_結構::Beam.樑"
STRUCTURE_ID = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"
POINT_2D = (10.0, 5.0, 0.0)


def _transform():
    return build_transform(
        origin_2d=(10, 5, 0),
        origin_3d_local=(10, 5),
        scale_x=1,
        scale_y=-1,
        plane={
            "origin": (0, 0, 0),
            "x_axis": (1, 0, 0),
            "y_axis": (0, 1, 0),
            "z_axis": (0, 0, 1),
        },
    )


def _session() -> MemorySession:
    session = MemorySession()
    bind_project(session, project_id=PROJECT_ID)
    session.add_object(
        "wall",
        selected=True,
        name="Wall",
        layer=SOURCE_LAYER,
        user_text={OBJECT_ID_KEY: OBJECT_ID},
    )
    session.add_object("tag", selected=False, name="HeightLaser", layer="M2D::Tags")
    session.set_block("tag", (0, 0, 0), name="TAG_HEIGHT_LASER")
    session.add_object("frame", name="ViewFrame", layer="LoopFlow::Anchor_Frame")
    session.set_bbox("frame", (0, 0, 0), (20, 10, 0))
    session.set_object_user_text("frame", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
    session.set_object_user_text("frame", VIEW_TRANSFORM_KEY, encode_transform(_transform()))
    session.set_ray_hits(
        [
            {
                "object_id": "wall",
                "dist": 100.0,
                "hit_type": "FRONTAL",
                "layer": SOURCE_LAYER,
                "name": "Wall",
            }
        ]
    )
    session.set_document_modified(False)
    return session


def _catalog():
    loaded = load_tag_templates()
    if not loaded.ok:
        raise AssertionError(loaded.message)
    return loaded.details["catalog"]


def _snapshot(session: MemorySession) -> dict:
    return {
        "document": dict(session._document_text),
        "modified": session.document_modified(),
        "objects": copy.deepcopy(session._object_meta),
        "selected": session.get_view_state("wall").selected,
    }


def _run(session, **kwargs):
    params = {
        "pick_tag": lambda _s: "tag",
        "pick_point": lambda _s: POINT_2D,
        "catalog": _catalog(),
    }
    params.update(kwargs)
    return run_tagger_laser(session, **params)


class ClusterTests(unittest.TestCase):
    def test_keeps_nearest_two_objects(self):
        hits = cluster_hits(
            (
                {"object_id": "far_front", "dist": 400.0, "hit_type": "FRONTAL"},
                {"object_id": "near_back", "dist": 10.0, "hit_type": "BACKFACE"},
                {"object_id": "near_front", "dist": 80.0, "hit_type": "FRONTAL"},
            )
        )
        ids = [item["object_id"] for item in hits]
        self.assertEqual(ids, ["near_back", "near_front"])

    def test_drops_third_object(self):
        hits = cluster_hits(
            (
                {"object_id": "a", "dist": 100.0, "hit_type": "FRONTAL"},
                {"object_id": "b", "dist": 280.0, "hit_type": "FRONTAL"},
                {"object_id": "c", "dist": 310.0, "hit_type": "FRONTAL"},
            )
        )
        ids = [item["object_id"] for item in hits]
        self.assertEqual(ids, ["a", "b"])

    def test_same_object_counts_once(self):
        hits = cluster_hits(
            (
                {"object_id": "wall", "dist": 10.0, "hit_type": "FRONTAL"},
                {"object_id": "wall", "dist": 40.0, "hit_type": "BACKFACE"},
                {"object_id": "tile", "dist": 50.0, "hit_type": "FRONTAL"},
                {"object_id": "toilet", "dist": 60.0, "hit_type": "FRONTAL"},
            )
        )
        ids = [item["object_id"] for item in hits]
        self.assertEqual(ids, ["wall", "tile"])


class DebugRayTests(unittest.TestCase):
    def test_debug_ray_end_is_length_along_direction(self):
        self.assertEqual(debug_ray_end((0, 0, 0), (0, 0, 1), 2000), (0.0, 0.0, 2000.0))

    def test_debug_ray_defaults_off(self):
        self.assertFalse(laser_mod.DRAW_DEBUG_RAY)
        self.assertFalse(debug_ray_enabled())

    def test_debug_no_hit_reports_drawn_ray(self):
        laser_mod.DRAW_DEBUG_RAY = True
        try:
            session = _session()
            result = _run(session, probe=lambda *_a: ())
            self.assertTrue(result.ok, result.message)
            self.assertIn("已畫出射線", result.message)
            self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))
        finally:
            laser_mod.DRAW_DEBUG_RAY = False


class ChoiceLabelTests(unittest.TestCase):
    def test_shows_layer_terminal_not_object_id(self):
        label = hit_choice_label(
            {
                "object_id": OBJECT_ID,
                "layer": "M3D::00_STR_結構::Beam.樑",
                "name": "",
                "dist": 123.4,
            }
        )
        self.assertEqual(label, "Beam.樑")
        self.assertNotIn(OBJECT_ID, label)

    def test_appends_object_name_when_present(self):
        label = hit_choice_label(
            {
                "object_id": OBJECT_ID,
                "layer": "M3D::FF",
                "name": "Chair",
            }
        )
        self.assertEqual(label, "FF  Chair")
        self.assertNotIn(OBJECT_ID, label)

    def test_duplicate_labels_get_index_suffix(self):
        labels = choice_labels(
            (
                {"layer": "M3D::Beam.樑", "name": "", "object_id": "one"},
                {"layer": "M3D::Beam.樑", "name": "", "object_id": "two"},
                {"layer": "M3D::Wall.牆", "name": "", "object_id": "three"},
            )
        )
        self.assertEqual(labels, ("Beam.樑（1）", "Beam.樑（2）", "Wall.牆"))
        self.assertNotIn("one", "".join(labels))
        self.assertNotIn("two", "".join(labels))


class BindTests(unittest.TestCase):
    def test_height_laser_writes_source_object_id(self):
        session = _session()
        before_wall = dict(session._object_meta["wall"]["user_text"])
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)
        self.assertEqual(session.get_object_user_text("tag", BINDING_MODE_KEY), "object")
        self.assertEqual(session.get_object_user_text("tag", TEMPLATE_ID_KEY), "TAG_HEIGHT_LASER")
        self.assertTrue(session.get_object_user_text("tag", TAG_ID_KEY))
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_BLOCK_NAME_KEY))
        self.assertEqual(session._object_meta["wall"]["user_text"], before_wall)

    def test_title_case_block_name_binds_and_keeps_actual_name(self):
        session = _session()
        session.set_block("tag", (0, 0, 0), name="Tag_Height_Laser")
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)
        self.assertEqual(session.get_object_user_text("tag", TEMPLATE_ID_KEY), "Tag_Height_Laser")

    def test_finish_laser_binds(self):
        session = _session()
        session.set_block("tag", (0, 0, 0), name="TAG_FINISH_LASER")
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)

    def test_grab_item_dw_index_zero_write(self):
        session = _session()
        session.add_object("grab", name="GrabTag", layer="M2D::Tags")
        session.set_block("grab", (0, 0, 0), name="TAG_HEIGHT_GRAB")
        session.add_object("item", name="ItemTag", layer="M2D::Tags")
        session.set_block("item", (0, 0, 0), name="TAG_ITEM")
        session.add_object("dw", name="DoorTag", layer="M2D::Tags")
        session.set_block("dw", (0, 0, 0), name="TAG_DW")
        session.add_object("idx", name="IndexTag", layer="M2D::Tags")
        session.set_block("idx", (0, 0, 0), name="TAG_ELEV_1")
        for object_id in ("grab", "item", "dw", "idx"):
            result = bind_laser_hit(session, object_id, "wall", _catalog())
            self.assertFalse(result.ok, object_id)
            self.assertEqual(result.blocking, ("unsupported_template",))
            self.assertIsNone(session.get_object_user_text(object_id, SOURCE_OBJECT_ID_KEY))
            self.assertIsNone(session.get_object_user_text(object_id, TAG_ID_KEY))

    def test_locked_tag_zero_write(self):
        session = _session()
        session.set_object_user_text("tag", LOCK_STATE_KEY, "true")
        session.set_document_modified(False)
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertEqual(result.blocking, ("tag_locked",))
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_legacy_x_lock_zero_write(self):
        session = _session()
        session.set_object_user_text("tag", LOCK_LEGACY_KEY, "x")
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertEqual(result.blocking, ("tag_locked",))
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))
        self.assertIsNone(session.get_object_user_text("tag", LOCK_STATE_KEY))

    def test_legacy_X_lock_zero_write(self):
        session = _session()
        session.set_object_user_text("tag", LOCK_LEGACY_KEY, "X")
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertEqual(result.blocking, ("tag_locked",))
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_legacy_lock_hint_still_binds(self):
        session = _session()
        session.set_object_user_text("tag", LOCK_LEGACY_KEY, LOCK_LEGACY_HINT)
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)
        self.assertEqual(session.get_object_user_text("tag", LOCK_LEGACY_KEY), LOCK_LEGACY_HINT)

    def test_legacy_lock_empty_still_binds(self):
        session = _session()
        session._meta("tag")["user_text"][LOCK_LEGACY_KEY] = ""
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)

    def test_missing_source_uuid_zero_write(self):
        session = _session()
        session.set_object_user_text("wall", OBJECT_ID_KEY, "")
        result = bind_laser_hit(session, "tag", "wall", _catalog())
        self.assertEqual(result.blocking, ("missing_object_id",))
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_structure_source_zero_write(self):
        session = _session()
        session.add_object(
            "beam",
            name="Beam",
            layer=STRUCTURE_LAYER,
            user_text={OBJECT_ID_KEY: STRUCTURE_ID},
        )
        before = dict(session._object_meta["tag"]["user_text"])
        result = bind_laser_hit(session, "tag", "beam", _catalog())
        self.assertFalse(result.ok)
        self.assertEqual(result.blocking, ("structure_layer",))
        self.assertEqual(session._object_meta["tag"]["user_text"], before)
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))


class CommandTests(unittest.TestCase):
    def test_command_binds_via_fixed_transform_and_restores_selection(self):
        session = _session()
        captured = []

        def probe(_session, origin, direction):
            captured.append((origin, direction))
            return (
                {
                    "object_id": "wall",
                    "dist": 100.0,
                    "hit_type": "FRONTAL",
                    "layer": "M3D",
                    "name": "Wall",
                },
            )

        result = _run(session, probe=probe)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)
        self.assertTrue(session.get_view_state("wall").selected)
        expected_origin, expected_dir = ray_from_transform(_transform(), POINT_2D)
        self.assertEqual(captured[0][0], origin_behind_plane(expected_origin, expected_dir))
        self.assertEqual(captured[0][1], expected_dir)

    def test_minus_y_elevation_uses_clipping_plane_normal(self):
        session = _session()
        payload = build_transform(
            origin_2d=(10, 5, 0),
            origin_3d_local=(10, 5),
            scale_x=1,
            scale_y=-1,
            plane={
                "origin": (0, 0, 0),
                "x_axis": (1, 0, 0),
                "y_axis": (0, 0, 1),
                "z_axis": (0, -1, 0),
            },
        )
        session.set_object_user_text("frame", VIEW_TRANSFORM_KEY, encode_transform(payload))
        session.set_bbox("wall", (0, 80, 0), (10, 100, 10))
        captured = []

        def probe(_session, origin, direction):
            captured.append((origin, direction))
            return (
                {
                    "object_id": "wall",
                    "dist": 90.0,
                    "hit_type": "FRONTAL",
                    "layer": "M3D",
                    "name": "Wall",
                },
            )

        result = _run(session, probe=probe)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(captured[0][1], (0.0, -1.0, 0.0))
        plane_origin, _stored = ray_from_transform(payload, POINT_2D)
        self.assertEqual(captured[0][0], origin_behind_plane(plane_origin, (0.0, -1.0, 0.0)))

    def test_maps_from_drawing_content_center_not_frame(self):
        session = _session()
        session.set_drawing_content_bbox("frame", (0, 0, 0, 100, 10, 0))
        captured = []

        def probe(_session, origin, direction):
            captured.append((origin, direction))
            return (
                {
                    "object_id": "wall",
                    "dist": 100.0,
                    "hit_type": "FRONTAL",
                    "layer": "M3D",
                    "name": "Wall",
                },
            )

        result = _run(session, probe=probe)
        self.assertTrue(result.ok, result.message)
        updated = _transform()
        updated["origin_2d"] = [50.0, 5.0, 0.0]
        expected_origin, expected_dir = ray_from_transform(updated, POINT_2D)
        self.assertEqual(captured[0][0], origin_behind_plane(expected_origin, expected_dir))
        self.assertEqual(captured[0][1], expected_dir)

    def test_keeps_registered_3d_origin_when_live_section_bbox_moves(self):
        session = _session()
        session.set_object_user_text("frame", CLIPPING_PLANE_ID_KEY, "cp")
        session.add_clipping_plane(
            "cp",
            name="View",
            section_bbox_local=(100.0, 200.0, 300.0, 400.0),
        )
        payload = apply_live_view_origins(session, "frame", _transform())
        self.assertEqual(payload["origin_3d_local"], [10.0, 5.0])
        captured = []

        def probe(_session, origin, direction):
            captured.append((origin, direction))
            return (
                {
                    "object_id": "wall",
                    "dist": 100.0,
                    "hit_type": "FRONTAL",
                    "layer": "M3D",
                    "name": "Wall",
                },
            )

        result = _run(session, probe=probe)
        self.assertTrue(result.ok, result.message)
        expected_origin, expected_dir = ray_from_transform(_transform(), POINT_2D)
        self.assertEqual(captured[0][0], origin_behind_plane(expected_origin, expected_dir))
        self.assertEqual(captured[0][1], expected_dir)

    def test_default_probe_uses_injected_ray_hits(self):
        session = _session()
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)

    def test_title_case_command_keeps_actual_block_name(self):
        session = _session()
        session.set_block("tag", (0, 0, 0), name="Tag_Height_Laser")
        result = _run(session)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", TEMPLATE_ID_KEY), "Tag_Height_Laser")

    def test_cancel_first_pick_does_not_write(self):
        session = _session()
        before = _snapshot(session)
        result = _run(session, pick_tag=lambda _s: None)
        self.assertEqual(result.status, "cancelled")
        self.assertEqual(_snapshot(session)["objects"], before["objects"])
        self.assertTrue(session.get_view_state("wall").selected)

    def test_cancel_point_pick_does_not_write(self):
        session = _session()

        def pick_point(current):
            current.set_view_state(ObjectViewState("wall", False, False, False, (0, 0, 0), True))
            return None

        result = _run(session, pick_point=pick_point)
        self.assertEqual(result.status, "cancelled")
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))
        self.assertTrue(session.get_view_state("wall").selected)

    def test_point_outside_view_zero_write(self):
        session = _session()
        result = _run(session, pick_point=lambda _s: (100.0, 100.0, 0.0))
        self.assertEqual(result.blocking, ("missing_view",))
        self.assertIn("Anchor Frame", result.message)
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))
        self.assertEqual(view_frames_containing(session, (100.0, 100.0, 0.0)), ())

    def test_overlapping_views_cancel_zero_write(self):
        session = _session()
        session.add_object("frame2", name="ViewFrame2", layer="M2D::Anchor_Frame")
        session.set_bbox("frame2", (0, 0, 0), (20, 10, 0))
        session.set_object_user_text("frame2", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("frame2", VIEW_TRANSFORM_KEY, encode_transform(_transform()))
        result = _run(session, choose_frame=lambda _s, _frames: None)
        self.assertEqual(result.status, "cancelled")
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_overlapping_views_chosen_frame_writes(self):
        session = _session()
        session.set_object_user_text("frame", VIEW_NAME_KEY, "LF_天花")
        session.add_object("frame2", name="LF_平面", layer="LoopFlow::Anchor_Frame")
        session.set_bbox("frame2", (0, 0, 0), (20, 10, 0))
        session.set_object_user_text("frame2", SCHEMA_ID_KEY, VIEW_SCHEMA_ID)
        session.set_object_user_text("frame2", VIEW_TRANSFORM_KEY, encode_transform(_transform()))
        result = _run(session, choose_frame=lambda _s, frames: frames[-1])
        self.assertTrue(result.ok, result.message)
        self.assertEqual(result.details["frame_id"], "frame2")
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)

    def test_frame_choice_label_prefers_dot_name(self):
        session = _session()
        session.set_object_name("frame", "舊名稱")
        session.set_object_user_text("frame", VIEW_NAME_KEY, "LF_天花")
        self.assertEqual(frame_choice_label(session, "frame"), "LF_天花")
        session.set_object_user_text("frame", VIEW_NAME_KEY, "")
        self.assertEqual(frame_choice_label(session, "frame"), "舊名稱")

    def test_choose_view_frame_pops_named_list(self):
        session = _session()
        session.set_object_user_text("frame", VIEW_NAME_KEY, "LF_天花")
        session.add_object("frame2", name="LF_天花", layer="LoopFlow::Anchor_Frame")
        session.set_object_user_text("frame2", VIEW_NAME_KEY, "LF_天花")
        captured = {}

        def fake_popup(message, items, title="LoopFlow"):
            captured["message"] = message
            captured["items"] = list(items)
            return items[1]

        import loopflow.platform.rhino.prompts as prompts

        original = prompts.ask_popup_choice
        prompts.ask_popup_choice = fake_popup
        try:
            chosen = choose_view_frame(session, ("frame", "frame2"))
        finally:
            prompts.ask_popup_choice = original
        self.assertEqual(chosen, "frame2")
        self.assertIn("Anchor Frame", captured["message"])
        self.assertEqual(captured["items"], ["LF_天花（1）", "LF_天花（2）"])

    def test_no_hit_zero_write(self):
        session = _session()
        result = _run(session, probe=lambda *_a: ())
        self.assertEqual(result.blocking, ("no_hit",))
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_choose_cancel_zero_write(self):
        session = _session()
        hits = (
            {"object_id": "wall", "dist": 100.0, "hit_type": "FRONTAL", "layer": "A", "name": "One"},
            {"object_id": "wall", "dist": 120.0, "hit_type": "FRONTAL", "layer": "B", "name": "Two"},
        )
        result = _run(session, probe=lambda *_a: hits, choose_hit=lambda _hits: None)
        self.assertEqual(result.status, "cancelled")
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_multiple_hits_user_choice(self):
        session = _session()
        session.add_object(
            "other",
            name="Other",
            layer="M3D::FF",
            user_text={OBJECT_ID_KEY: "cccccccc-cccc-4ccc-8ccc-cccccccccccc"},
        )
        hits = (
            {"object_id": "wall", "dist": 100.0, "hit_type": "FRONTAL", "layer": "A", "name": "One"},
            {"object_id": "other", "dist": 120.0, "hit_type": "FRONTAL", "layer": "B", "name": "Two"},
        )
        result = _run(session, probe=lambda *_a: hits, choose_hit=lambda items: items[1])
        self.assertTrue(result.ok, result.message)
        self.assertEqual(
            session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY),
            "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
        )

    def test_grab_tag_refused_before_point(self):
        session = _session()
        session.set_block("tag", (0, 0, 0), name="TAG_HEIGHT_GRAB")
        picked_point = []
        result = _run(session, pick_point=lambda _s: picked_point.append(True) or POINT_2D)
        self.assertEqual(result.blocking, ("unsupported_template",))
        self.assertEqual(picked_point, [])
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_missing_schema_stops_without_picking(self):
        session = MemorySession()
        bind_project(session, write_config=False)
        session.add_object("tag", name="Tag")
        session.set_block("tag", (0, 0, 0), name="TAG_HEIGHT_LASER")
        picked = []
        result = run_tagger_laser(
            session,
            pick_tag=lambda _s: picked.append("tag") or "tag",
            pick_point=lambda _s: POINT_2D,
            catalog=_catalog(),
        )
        self.assertFalse(result.ok)
        self.assertEqual(picked, [])
        self.assertIn("schema", result.message)

    def test_prompt_uses_layout_getpoint_not_active_detail(self):
        text = (WIP / "src" / "loopflow" / "platform" / "rhino" / "prompts.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("def pick_layout_detail_model_point", text)
        self.assertIn("GetPoint()", text)
        self.assertIn("PageToWorldTransform", text)
        laser = (WIP / "src" / "loopflow" / "features" / "tagger" / "laser.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("pick_layout_detail_model_point", laser)
        self.assertIn("debug_ray_option=True", laser)
        self.assertIn("pick_block_instance", laser)
        self.assertIn("ObjectType.InstanceReference", text)
        self.assertNotIn("pick_source_through_detail", laser)
        self.assertIn("AddOptionToggle", text)
        self.assertIn("DebugRay", text)
        self.assertIn("def ask_popup_real", text)

    def test_moved_frame_uses_live_origin(self):
        session = _session()
        session.set_bbox("frame", (0, 1000, 0), (20, 1010, 0))
        captured = []

        def probe(_session, origin, direction):
            captured.append((origin, direction))
            return (
                {
                    "object_id": "wall",
                    "dist": 100.0,
                    "hit_type": "FRONTAL",
                    "layer": "M3D",
                    "name": "Wall",
                },
            )

        result = _run(session, pick_point=lambda _s: (10.0, 1005.0, 0.0), probe=probe)
        self.assertTrue(result.ok, result.message)
        expected_origin, expected_dir = ray_from_transform(_transform(), POINT_2D)
        self.assertEqual(captured[0][0], origin_behind_plane(expected_origin, expected_dir))
        self.assertEqual(captured[0][1], expected_dir)

    def test_ceiling_scale_survives_frame_translate(self):
        session = _session()
        payload = _transform()
        payload["scale_x"] = -1.0
        session.set_object_user_text("frame", VIEW_TRANSFORM_KEY, encode_transform(payload))
        session.set_bbox("frame", (0, 1000, 0), (20, 1010, 0))
        captured = []

        def probe(_session, origin, direction):
            captured.append((origin, direction))
            return (
                {
                    "object_id": "wall",
                    "dist": 100.0,
                    "hit_type": "FRONTAL",
                    "layer": "M3D",
                    "name": "Wall",
                },
            )

        point = (15.0, 1005.0, 0.0)
        result = _run(session, pick_point=lambda _s: point, probe=probe)
        self.assertTrue(result.ok, result.message)
        unmoved = dict(payload)
        unmoved["origin_2d"] = [10.0, 5.0, 0.0]
        expected_origin, expected_dir = ray_from_transform(unmoved, (15.0, 5.0, 0.0))
        self.assertEqual(captured[0][0], origin_behind_plane(expected_origin, expected_dir))
        self.assertEqual(captured[0][1], expected_dir)

    def _ceiling_ray(self, view_name, scale_x, *, object_name="ViewFrame"):
        """天花框的射線。剖切面法線朝 +Z，回傳 (原點, 方向)。"""
        session = _session()
        payload = _transform()
        payload["scale_x"] = scale_x
        session.set_object_user_text("frame", VIEW_TRANSFORM_KEY, encode_transform(payload))
        if view_name:
            session.set_object_user_text("frame", VIEW_NAME_KEY, view_name)
        session.set_object_name("frame", object_name)
        captured = []

        def probe(_session, origin, direction):
            captured.append((origin, direction))
            return ({"object_id": "wall", "dist": 9.0, "hit_type": "FRONTAL", "layer": "M3D"},)

        result = _run(session, probe=probe)
        self.assertTrue(result.ok, result.message)
        return captured[0]

    def test_reflected_ceiling_shoots_against_plane_normal(self):
        for name in ("天花平面圖", "1F_Ceiling", "RCP-01"):
            origin, direction = self._ceiling_ray(name, 1.0)
            self.assertEqual(direction, (0.0, 0.0, -1.0), name)
            self.assertEqual(origin, (10.0, 5.0, 5.0), name)

    def test_reflected_ceiling_uses_object_name_when_view_name_missing(self):
        _origin, direction = self._ceiling_ray(None, 1.0, object_name="1F_CEILING")
        self.assertEqual(direction, (0.0, 0.0, -1.0))

    def test_manually_mirrored_ceiling_keeps_plane_normal(self):
        origin, direction = self._ceiling_ray("天花平面圖", -1.0)
        self.assertEqual(direction, (0.0, 0.0, 1.0))
        self.assertEqual(origin, (10.0, 5.0, -5.0))

    def test_other_views_keep_plane_normal(self):
        _origin, direction = self._ceiling_ray("平面圖", 1.0)
        self.assertEqual(direction, (0.0, 0.0, 1.0))

    def test_structure_only_hit_is_no_hit_and_zero_write(self):
        session = _session()
        session.add_object(
            "beam",
            name="Beam",
            layer=STRUCTURE_LAYER,
            user_text={OBJECT_ID_KEY: STRUCTURE_ID},
        )
        before = dict(session._object_meta["tag"]["user_text"])

        def probe(_session, _origin, _direction):
            return (
                {
                    "object_id": "beam",
                    "dist": 10.0,
                    "hit_type": "FRONTAL",
                    "layer": STRUCTURE_LAYER,
                    "name": "Beam",
                },
            )

        result = _run(session, probe=probe)
        self.assertFalse(result.ok)
        self.assertEqual(result.blocking, ("no_hit",))
        self.assertEqual(session._object_meta["tag"]["user_text"], before)
        self.assertIsNone(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY))

    def test_structure_hit_is_filtered_and_wall_still_binds(self):
        session = _session()
        session.add_object(
            "beam",
            name="Beam",
            layer=STRUCTURE_LAYER,
            user_text={OBJECT_ID_KEY: STRUCTURE_ID},
        )

        def probe(_session, _origin, _direction):
            return (
                {
                    "object_id": "beam",
                    "dist": 5.0,
                    "hit_type": "FRONTAL",
                    "layer": STRUCTURE_LAYER,
                    "name": "Beam",
                },
                {
                    "object_id": "wall",
                    "dist": 80.0,
                    "hit_type": "FRONTAL",
                    "layer": SOURCE_LAYER,
                    "name": "Wall",
                },
            )

        result = _run(session, probe=probe)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(session.get_object_user_text("tag", SOURCE_OBJECT_ID_KEY), OBJECT_ID)
        self.assertEqual(result.details["hit_count"], 1)

    def test_catalog_and_entrypoint(self):
        from loopflow.command_catalog import get_command

        spec = get_command("LF_Tagger_Laser")
        self.assertEqual(spec["status"], "ready")
        self.assertEqual(spec["task"], "D02")
        self.assertTrue(ENTRY.is_file())

    def test_run_command_without_rhino_does_not_claim_success(self):
        from loopflow.bootstrap import run_command

        with redirect_stdout(io.StringIO()) as buffer:
            result = run_command("LF_Tagger_Laser")
        self.assertFalse(result.ok)
        self.assertEqual(result.stage, "rhino_session")
        self.assertNotIn("已綁定", result.message)
        self.assertIn("Rhino", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
