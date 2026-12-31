import tempfile
import unittest
from pathlib import Path

import pbcorethat


class SinglePackageTargetTests(unittest.TestCase):
    def test_object_folder_argument_uses_parent_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            package = parent / "partner_000001"
            package.mkdir()
            (parent / "inventory.csv").write_text(
                "obj_object_identifier,obj_media_type,obj_title\n"
                "partner_000001,Sound,Demo\n",
                encoding="utf-8",
            )

            result = pbcorethat.main([str(package)])

            self.assertEqual(result, 2)  # warning for a descriptive-only package
            self.assertTrue(
                (package / "partner_000001_PBCore.xml").is_file()
            )


if __name__ == "__main__":
    unittest.main()
