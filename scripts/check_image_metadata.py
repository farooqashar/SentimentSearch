#!/usr/bin/env python3
"""Fail when an image under static/ still carries GPS data in its EXIF.

Photos taken on phones often record where they were taken. This walks
static/ (skipping the gitignored upload cache) and prints each image that
still has a GPS block, by path only. An image it can't open is listed
too, so it can't slip past unchecked. Exit status is 1 if any are found.

Uses Pillow, which is already in requirements.txt. If Pillow isn't
installed, the check says so and exits 0 instead of failing.
"""

import os
import sys

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".jpe", ".jfif", ".png", ".gif", ".tif", ".tiff", ".webp", ".heic",
}
SKIP_DIRS = {os.path.join("static", "user_upload_cache")}
GPS_IFD = 0x8825


def images_with_gps(root):
    """Return (with_gps, unreadable): paths, relative to root, of images under
    static/ that carry GPS EXIF, and of images that couldn't be opened to check."""
    from PIL import Image

    found = []
    unreadable = []
    static_dir = os.path.join(root, "static")
    for dirpath, dirnames, filenames in os.walk(static_dir):
        rel_dir = os.path.relpath(dirpath, root)
        dirnames[:] = [d for d in dirnames if os.path.join(rel_dir, d) not in SKIP_DIRS]
        for name in sorted(filenames):
            if os.path.splitext(name)[1].lower() not in IMAGE_EXTENSIONS:
                continue
            path = os.path.join(dirpath, name)
            try:
                with Image.open(path) as im:
                    if im.getexif().get_ifd(GPS_IFD):
                        found.append(os.path.relpath(path, root))
            except Exception:  # noqa: BLE001 - any failure means it went unchecked
                unreadable.append(os.path.relpath(path, root))
    return found, unreadable


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    root = argv[0] if argv else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("Pillow isn't installed, so the image metadata check was skipped.")
        return 0
    found, unreadable = images_with_gps(root)
    for path in found:
        print(f"{path}: has GPS location data in its EXIF")
    for path in unreadable:
        print(f"{path}: could not be opened to check for GPS data")
    return 1 if found or unreadable else 0


if __name__ == "__main__":
    sys.exit(main())
