import json
from pathlib import Path
import tempfile
import unittest
from PIL import Image

from src.grid_generator import make_contact_sheet
from src.manifest_builder import build_manifest, update_stage_status
from src.sdf_carver import carved_monolith_sdf, export_carving_mesh


class TestPipeline(unittest.TestCase):
    def test_sdf_shape_and_bounds(self) -> None:
        field = carved_monolith_sdf(grid_size=24)
        self.assertEqual(field.shape, (24, 24, 24))
        self.assertTrue((field[[0, -1], :, :] == 1.0).all())

    def test_export_stl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "carve.stl"
            path = export_carving_mesh(output_path=out, grid_size=24)
            self.assertTrue(path.exists())
            self.assertGreater(path.stat().st_size, 0)

    def test_manifest_create_and_update(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest_path = Path(tmp) / "manifest.json"
            build_manifest(project_name="test_proj", output_path=manifest_path)
            update_stage_status(manifest_path, "01_scan", "completed")
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(data["stages"][0]["status"], "completed")

    def test_contact_sheet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            imgs = []
            for i in range(2):
                p = tmp_path / f"img_{i}.png"
                Image.new("RGB", (64, 64), (i * 100, 120, 180)).save(p)
                imgs.append(p)
            sheet = make_contact_sheet(imgs, output_path=tmp_path / "sheet.jpg", tile_size=(32, 32))
            self.assertTrue(sheet.exists())
            with Image.open(sheet) as im:
                self.assertEqual(im.size, (128, 128))


if __name__ == "__main__":
    unittest.main()
