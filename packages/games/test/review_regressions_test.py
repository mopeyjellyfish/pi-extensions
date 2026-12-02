"""Offline regression checks at the download and trace-audit boundaries."""
import hashlib
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / "skills" / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


assets = load("polyhaven", "blender-game-asset-pipeline/scripts/fetch_polyhaven_cc0.py")
audit = load("audit", "sim-feel-and-continuity-lab/scripts/audit_sim_trace.py")


class Interrupted(io.BytesIO):
    def read(self, size=-1):
        if self.tell():
            raise OSError("controlled interrupted response")
        return super().read(size)


class ReviewRegressions(unittest.TestCase):
    def test_download_replaces_only_after_success_and_cleans_partial_files(self):
        content = b"ordinary image bytes"
        cases = [
            (io.BytesIO, hashlib.md5(content).hexdigest(), None),
            (io.BytesIO, "0" * 32, ValueError),
            (Interrupted, None, OSError),
        ]
        for response_type, checksum, failure in cases:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
                dest = Path(directory) / "texture.png"
                dest.write_bytes(b"prior texture")
                with patch.object(assets.urllib.request, "urlopen", return_value=response_type(content)):
                    if failure:
                        with self.assertRaises(failure):
                            assets.download_verified("https://example.invalid/texture.png", dest, checksum)
                    else:
                        assets.download_verified("https://example.invalid/texture.png", dest, checksum)
                self.assertEqual(dest.read_bytes(), b"prior texture" if failure else content)
                self.assertEqual(list(Path(directory).iterdir()), [dest])

    def test_empty_traces_fail_the_api_and_cli_without_pass(self):
        self.assertFalse(audit.audit_frames([], 1 / 60)["passed"])
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            for suffix, content in [("json", "[]"), ("json", '{"dt":0.02,"frames":[]}'), ("csv", "tick,id,x,y,z\n"), ("jsonl", "\n")]:
                with self.subTest(suffix=suffix, content=content):
                    path = Path(directory) / f"trace.{suffix}"
                    path.write_text(content)
                    result = subprocess.run([sys.executable, str(Path(audit.__file__)), str(path)], capture_output=True, text=True, timeout=5)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertNotIn("PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
