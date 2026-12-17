"""Phase 0 check 5: Japanese + English OCR on the captured screenshots.

Usage: python check_5_ocr.py captures\\<scan folder>
Writes one .txt per screenshot into output/ocr/. Tall images are cut into
tiles (with overlap) that fit OcrEngine.max_image_dimension, optionally 2x upscaled.
"""
import asyncio
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image
from winrt.windows.globalization import Language
from winrt.windows.graphics.imaging import BitmapDecoder
from winrt.windows.media.ocr import OcrEngine
from winrt.windows.storage import FileAccessMode, StorageFile

HERE = Path(__file__).parent
OVERLAP = 60


async def ocr_file(engine, path):
    f = await StorageFile.get_file_from_path_async(str(path))
    stream = await f.open_async(FileAccessMode.READ)
    decoder = await BitmapDecoder.create_async(stream)
    bitmap = await decoder.get_software_bitmap_async()
    result = await engine.recognize_async(bitmap)
    return [line.text for line in result.lines]


def tiles(img, max_dim, upscale):
    if upscale:
        img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
    if img.width > max_dim:
        img = img.resize((max_dim, int(img.height * max_dim / img.width)), Image.LANCZOS)
    step = max_dim - OVERLAP
    y = 0
    while y < img.height:
        yield img.crop((0, y, img.width, min(y + max_dim, img.height)))
        y += step


async def main(folder, upscale):
    engine = OcrEngine.try_create_from_language(Language("ja"))
    if engine is None:
        print("FAIL: Japanese OCR not installed (Settings > Time & language > Language > Japanese > Optical character recognition).")
        return
    max_dim = OcrEngine.max_image_dimension
    out = HERE / "output" / "ocr"
    out.mkdir(parents=True, exist_ok=True)
    for png in sorted(Path(folder).glob("*.png")):
        t0 = time.monotonic()
        lines = []
        with tempfile.TemporaryDirectory() as tmp:
            for i, tile in enumerate(tiles(Image.open(png).convert("RGB"), max_dim, upscale)):
                tp = Path(tmp) / f"tile_{i}.png"
                tile.save(tp)
                lines += await ocr_file(engine, tp)
        (out / f"{png.stem}.txt").write_text("\n".join(lines), encoding="utf-8")
        print(f"{png.name}: {len(lines)} lines in {time.monotonic() - t0:.1f}s -> output/ocr/{png.stem}.txt")
    print("Now open the .txt files and compare sender, chat name and time with the screenshots.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    asyncio.run(main(sys.argv[1], "--upscale" in sys.argv))
