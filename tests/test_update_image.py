import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "update_image", Path(__file__).resolve().parents[1] / "scripts" / "update_image.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UpdateImageTest(unittest.TestCase):
    def test_updates_only_named_container_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "deployment.yaml"
            file.write_text(
                "      - name: gitops-lab\n        image: old/app:v1\n"
                "      - name: sidecar\n        image: other/app:v1\n",
                encoding="utf-8",
            )
            self.assertTrue(MODULE.update(file, "ghcr.io/example/lab:abc123"))
            self.assertFalse(MODULE.update(file, "ghcr.io/example/lab:abc123"))
            self.assertIn("image: other/app:v1", file.read_text(encoding="utf-8"))

    def test_rejects_missing_container_and_invalid_image(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "deployment.yaml"
            file.write_text("name: other\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                MODULE.update(file, "ghcr.io/example/lab:abc123")
            with self.assertRaises(ValueError):
                MODULE.update(file, "invalid image")

    def test_rejects_duplicate_containers(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "deployment.yaml"
            block = "      - name: gitops-lab\n        image: old/app:v1\n"
            file.write_text(block + block, encoding="utf-8")
            with self.assertRaises(ValueError):
                MODULE.update(file, "ghcr.io/example/lab:abc123")


if __name__ == "__main__":
    unittest.main()
