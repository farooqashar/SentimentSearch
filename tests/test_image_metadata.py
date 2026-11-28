import io
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

import check_image_metadata  # noqa: E402


@unittest.skipIf(Image is None, "Pillow isn't installed")
class ImageMetadataTest(unittest.TestCase):
    def test_repo_images_have_no_gps(self):
        self.assertEqual(check_image_metadata.images_with_gps(ROOT), [])

    def test_detects_gps_in_a_made_up_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "static"))
            exif = Image.Exif()
            exif.get_ifd(check_image_metadata.GPS_IFD)[1] = "N"  # GPSLatitudeRef only, no real location
            Image.new("RGB", (4, 4)).save(os.path.join(tmp, "static", "with_gps.jpg"), exif=exif)
            Image.new("RGB", (4, 4)).save(os.path.join(tmp, "static", "clean.jpg"))
            self.assertEqual(
                check_image_metadata.images_with_gps(tmp),
                [os.path.join("static", "with_gps.jpg")],
            )


if __name__ == "__main__":
    unittest.main()
