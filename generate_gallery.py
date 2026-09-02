from pathlib import Path
from PIL import Image, ImageOps
import json
import re

# Put this script in the root of the website.
# Put the web-sized photographs in a folder named "photos".
PHOTO_FOLDER = Path("photos")
OUTPUT_FILE = Path("photos.json")

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp"}

def natural_key(path: Path):
    """Sort IMG_2 before IMG_10."""
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", path.name)
    ]

def main():
    if not PHOTO_FOLDER.exists():
        raise SystemExit(
            f'Folder "{PHOTO_FOLDER}" was not found. '
            'Create it and put your resized wedding photos inside it.'
        )

    files = sorted(
        (
            p for p in PHOTO_FOLDER.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED
        ),
        key=natural_key
    )

    photos = []

    for index, path in enumerate(files, 1):
        try:
            with Image.open(path) as img:
                # exif_transpose ensures the dimensions match the way the image
                # will actually be displayed after camera rotation metadata.
                corrected = ImageOps.exif_transpose(img)
                width, height = corrected.size

            photos.append({
                "src": path.as_posix(),
                "width": width,
                "height": height,
                "alt": f"Wedding photograph {index}"
            })

            print(f"[{index}/{len(files)}] {path.name} ({width}x{height})")

        except Exception as exc:
            print(f"SKIPPED {path.name}: {exc}")

    OUTPUT_FILE.write_text(
        json.dumps(photos, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print()
    print(f"Wrote {len(photos)} photographs to {OUTPUT_FILE}")
    print("Upload index.html, gallery.html, photos.json, and the photos folder to GitHub Pages.")

if __name__ == "__main__":
    main()
