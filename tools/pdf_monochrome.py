"""Blocking check of rendered PDF interiors; physical page 1 is the cover.

Render in RGB (never grayscale) so text, vectors, images, and visible annotations
are checked together. A two-level channel difference allows color-management
rounding when MuPDF composites grayscale text/vector transparency groups emitted
by the frozen CI TeX toolchain. For example, DeviceGray artwork can render as
RGB (134, 136, 134). Keep ICC handling enabled and reject any larger difference;
do not allow a percentage of colored pixels. Report pages and locations in points.
"""
from pathlib import Path
import fitz
import numpy as np

# Measured on the CI-toolchain book, including grayscale transparency groups.
_MAX_NEUTRAL_CHANNEL_SPREAD = 2


def inspect_monochrome(path: Path, *, exempt_pages: int = 1) -> list[str]:
    failures = []
    with fitz.open(path) as document:
        for index in range(exempt_pages, len(document)):
            page = document[index]
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csRGB,
                                 alpha=False, annots=True)
            rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
            chromatic = ((rgb.max(axis=2).astype(np.int16) - rgb.min(axis=2))
                         > _MAX_NEUTRAL_CHANNEL_SPREAD)
            count = int(chromatic.sum())
            if count:
                y, x = np.argwhere(chromatic)[0]
                failures.append(f"p{index + 1}: {count} colored pixels; first at "
                                f"({x / 2:.1f}, {y / 2:.1f}) pt, RGB {rgb[y, x].tolist()}")
    return failures


def assert_monochrome(path: Path) -> None:
    failures = inspect_monochrome(path)
    if failures:
        raise RuntimeError("PDF MONOCHROME ASSERT: FAIL — color after physical page 1: "
                           + "; ".join(failures))
    print(f"PDF MONOCHROME ASSERT: PASS — {Path(path).name}: no color after physical page 1.")


if __name__ == '__main__':
    import sys
    try:
        assert_monochrome(Path(sys.argv[1]))
    except RuntimeError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
