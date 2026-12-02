"""Test conversion at the real Blender API boundary without requiring Blender."""

import contextlib
import io
import runpy
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/threejs-model-inspect/scripts/convert_blender.py"


class ConversionTest(unittest.TestCase):
    def run_conversion(self, *args):
        bpy = SimpleNamespace(
            ops=MagicMock(),
            data=SimpleNamespace(objects=[SimpleNamespace(type="MESH")], actions=[]),
        )
        with patch.dict(sys.modules, {"bpy": bpy}), patch.object(sys, "argv", [str(SCRIPT), "--", *args]), contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(SCRIPT), run_name="__main__")
        return bpy

    def test_obj_conversion_preserves_source_and_exports_glb(self):
        bpy = self.run_conversion("source.obj", "target.glb", "--no-animations")
        bpy.ops.wm.read_factory_settings.assert_called_once_with(use_empty=True)
        bpy.ops.wm.obj_import.assert_called_once_with(filepath=str(Path("source.obj").resolve()))
        bpy.ops.export_scene.gltf.assert_called_once_with(
            filepath=str(Path("target.glb").resolve()),
            export_format="GLB", export_yup=True, export_animations=False, export_apply=False,
        )

    def test_blend_opens_existing_scene(self):
        bpy = self.run_conversion("source.blend", "target.glb")
        bpy.ops.wm.open_mainfile.assert_called_once_with(filepath=str(Path("source.blend").resolve()))
        bpy.ops.wm.read_factory_settings.assert_not_called()

    def test_unknown_format_fails(self):
        with self.assertRaises(SystemExit) as result:
            self.run_conversion("source.exe", "target.glb")
        self.assertEqual(result.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
