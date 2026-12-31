"""OCR scanned pages in memory. Identify ruled tables before reading the cells."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pymupdf


def tessdata(lang: str) -> str:
    options = [
        os.environ.get("TESSDATA_PREFIX"),
        Path(__file__).resolve().parents[1] / ".vault" / "tessdata",
        r"C:\Program Files\Tesseract-OCR\tessdata",
        "/usr/share/tesseract-ocr/5/tessdata",
        "/usr/share/tesseract-ocr/4.00/tessdata",
    ]
    if shutil.which("tesseract"):
        options.append(str(Path(shutil.which("tesseract")).parent / "tessdata"))
    for folder in options:
        if folder and all(
            (Path(folder) / (s + ".traineddata")).is_file() for s in lang.split("+")
        ):
            return folder
    raise RuntimeError(f"Install Tesseract languages {lang} and set TESSDATA_PREFIX")


def executable():
    # An explicitly configured in-process OCR run needs no external binary.
    if os.environ.get("VAULT_OCR_ENGINE") == "pymupdf":
        return None
    binary = shutil.which("tesseract")
    if binary:
        return binary
    path = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    return str(path) if path.is_file() else None


def run_ocr(png: bytes, lang: str, mode: int = 3) -> str:
    args = [
        executable(),
        "stdin",
        "stdout",
        "-l",
        lang,
        "--tessdata-dir",
        tessdata(lang),
        "--dpi",
        "300",
        "--psm",
        str(mode),
    ]
    output = subprocess.run(
        args,
        input=png,
        capture_output=True,
        timeout=120,
        check=True,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    )
    text = output.stdout.decode("utf-8").replace("\r", "").replace("\x0c", "")
    return unicodedata.normalize("NFC", text.strip())


def read_grid(pm: pymupdf.Pixmap, lang: str) -> tuple[str, list[list[str]]] | None:
    """Recognize cell boundaries on a page dominated by one printed table."""
    try:
        import cv2 as cv
        import numpy as np
    except ImportError:
        return None
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape((pm.height, pm.width))
    binary = cv.threshold(a, 195, 255, cv.THRESH_BINARY_INV)[1]
    line = cv.getStructuringElement(cv.MORPH_RECT, (52, 1))
    vertical = cv.morphologyEx(binary, cv.MORPH_OPEN, line.T)
    horizontal = cv.morphologyEx(binary, cv.MORPH_OPEN, line)
    grid = cv.morphologyEx(
        vertical | horizontal, cv.MORPH_CLOSE, np.ones((13, 13), np.uint8)
    )
    grid = cv.dilate(grid, np.ones((6, 6), np.uint8))
    contours, tree = cv.findContours(grid, cv.RETR_TREE, cv.CHAIN_APPROX_SIMPLE)
    cells = []
    for j, contour in enumerate(contours):
        if tree[0, j, 3] == -1:
            continue
        x, y, w, h = cv.boundingRect(contour)
        if w > 100 and h > 42 and cv.contourArea(contour) > w * h * 0.75:
            cells.append((x, y, w, h, contour))
    if (
        len(cells) < 8
        or len(cells) > 350
        or sum(c[2] * c[3] for c in cells) < a.size * 0.18
    ):
        return None
    rows = []
    for item in sorted(cells, key=lambda c: c[1]):
        if not rows or abs(rows[-1][0][1] - item[1]) > 35:
            rows.append([])
        rows[-1].append(item)
    if len(rows) < 2 or max(len(r) for r in rows) < 3:
        return None

    def read_image(img, mode, language=lang):
        if img.size == 0 or np.count_nonzero(img < 150) < 70:
            return ""
        padded = cv.copyMakeBorder(img, 15, 15, 15, 15, cv.BORDER_CONSTANT, value=255)
        return run_ocr(cv.imencode(".png", padded)[1].tobytes(), language, mode)

    def read_cell(entry):
        column, cell = entry
        x, y, w, h, contour = cell
        mask = np.zeros((h, w), np.uint8)
        cv.drawContours(mask, [contour], -1, 255, -1, offset=(-x, -y))
        mask = cv.erode(mask, np.ones((3, 3), np.uint8))
        piece = np.where(mask != 0, a[y : y + h, x : x + w], 255).astype(np.uint8)
        language = lang
        if column == 0 and w < pm.width * 0.09 and lang != "eng":
            try:
                tessdata("eng")
                language = "eng"
            except RuntimeError:
                pass
        return " ".join(read_image(piece, 6, language).split())

    top, bottom = min(c[1] for c in cells), max(c[1] + c[3] for c in cells)
    caption = read_image(a[: max(0, top - 8)], 6) if top > 100 else ""
    tail = read_image(a[bottom + 8 :], 6) if pm.height - bottom > 100 else ""
    with ThreadPoolExecutor(max_workers=2) as pool:
        table = [
            list(pool.map(read_cell, enumerate(sorted(r, key=lambda c: c[0]))))
            for r in rows
        ]
    if not any(any(r) for r in table):
        return None
    outside = "\n\n".join(t for t in (caption, tail) if t)
    return re.sub(r"\n{3,}", "\n\n", outside), table


def read_scan(page, lang: str) -> tuple[str, list[list[str]]]:
    if not executable():
        tp = page.get_textpage_ocr(
            language=lang, dpi=300, full=True, tessdata=tessdata(lang)
        )
        return page.get_text("text", textpage=tp, sort=True).strip(), []
    pm = page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False)
    result = read_grid(pm, lang)
    if result:
        return result
    return run_ocr(pm.tobytes("png"), lang), []
