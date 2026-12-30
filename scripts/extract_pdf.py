"""Extract every text page, OCR scanned pages, then persist metadata and release the PDF."""

from __future__ import annotations

import html
import os
import re
import shutil
import unicodedata
from pathlib import Path

import pymupdf

from common import (
    FIELDS,
    INDEX,
    SUMMARY,
    atomic,
    data_base,
    dump,
    require,
    validate_summary,
)


def compact(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text.casefold().replace("đ", "d"))
    return "".join(c for c in plain if c.isalnum())


def tessdata(lang: str) -> str:
    options = [
        os.environ.get("TESSDATA_PREFIX"),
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


def text_blocks(page, textpage=None) -> str:
    blocks = page.get_text("blocks", sort=True, textpage=textpage)
    paragraphs = []
    for block in blocks:
        if block[6] != 0:
            continue
        clean = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", block[4]).strip()
        if clean:
            paragraphs.append(unicodedata.normalize("NFC", clean))
    return "\n\n".join(paragraphs)


def extract(pdf: Path, doc: dict) -> list[dict]:
    sections = []
    lang = {"vi": "vie+eng", "en": "eng", "fr": "fra", "de": "deu"}.get(
        doc["language"], "eng"
    )
    with pymupdf.open(pdf) as parsed:
        for idx, page in enumerate(parsed, 1):
            text = text_blocks(page)
            method = "text"
            if len(compact(text)) < 60 or text.count("\ufffd") > max(
                2, len(text) // 80
            ):
                images = page.get_image_info()
                scanned = any(
                    pymupdf.Rect(i["bbox"]).get_area() > page.rect.get_area() * 0.18
                    for i in images
                )
                if scanned or text.count("\ufffd") > 2:
                    print(f"  OCR {idx}/{len(parsed)} ({lang})", flush=True)
                    tp = page.get_textpage_ocr(
                        language=lang, dpi=300, full=True, tessdata=tessdata(lang)
                    )
                    ocr_text = text_blocks(page, tp)
                    if (
                        len(compact(ocr_text)) > len(compact(text))
                        or text.count("\ufffd") > 2
                    ):
                        text, method = ocr_text, "ocr"
            sections.append(
                {"page": idx, "heading": f"Trang {idx}", "method": method, "text": text}
            )
    joined = compact("\n".join(s["text"] for s in sections))
    require(len(joined) >= 300, "No usable text in document")
    require(
        sum(len(compact(s["text"])) < 30 for s in sections)
        <= max(2, len(sections) // 4),
        "Too many unreadable pages",
    )
    for term in doc["verify_terms"]:
        require(compact(term) in joined, f"Expected text not found: {term}")
    return sections


def md_safe(text: str) -> str:
    value = html.escape(text, quote=False).replace("|", "&#124;")
    value = re.sub(r"([\\\[\]`*_~])", r"\\\1", value)
    return re.sub(r"^(\s*)([#>+-]|\d+\.) ", r"\1\\\2 ", value, flags=re.M)


def markdown(record: dict, row: dict) -> str:
    parts = [
        f"# {md_safe(row['title_vi'])}",
        "",
        f"**{md_safe(row['title'])}**",
        "",
        f"[PDF gốc]({row['hf_url']}) · [Tải PDF]({row['hf_resolve_url']}) · "
        f"[Nguồn phát hành]({row['source_url']}) · [JSON]({row['id']}.json)",
        "",
        "## Tóm tắt",
        "",
        md_safe(record["abstract_or_exec_summary"]),
        "",
        "## Điểm chính",
        "",
    ]
    parts.extend("- " + md_safe(s) for s in record["key_findings"])
    if record["policy_recommendations"]:
        parts.extend(["", "## Khuyến nghị và hướng triển khai", ""])
        parts.extend("- " + md_safe(s) for s in record["policy_recommendations"])
    parts.extend(
        ["", "## Thông tin tài liệu", "", "| Trường | Giá trị |", "| --- | --- |"]
    )
    for name in [*FIELDS, *sorted(set(row) - set(FIELDS))]:
        value = row[name]
        if isinstance(value, list):
            value = ", ".join(value)
        if value is None:
            value = "Không có"
        if str(value).startswith("https://"):
            display = "<" + str(value) + ">"
        elif name in ("id", "sha256", "hf_repo", "hf_path", "retrieved_at"):
            display = f"`{value}`"
        else:
            display = md_safe(str(value))
        parts.append(f"| `{name}` | {display} |")
    parts.extend(
        [
            "",
            "## Toàn văn trích xuất theo trang",
            "",
            "> Số trang theo thứ tự trong PDF. Văn bản, nhất là phần OCR, công thức và bảng, có thể có lỗi. "
            "Khi trích dẫn, hãy đối chiếu bản gốc.",
            "",
        ]
    )
    for sec in record["extracted_sections"]:
        label = sec["heading"] + (" · OCR" if sec["method"] == "ocr" else "")
        text = md_safe(sec["text"]) or "*(Trang không có lớp văn bản đọc được.)*"
        parts.extend(["### " + label, "", text, ""])
    return "\n".join(parts)


def cleanup(pdf: Path) -> None:
    pdf.unlink(missing_ok=True)
    pdf.with_suffix(".receipt.json").unlink(missing_ok=True)


def extract_index_cleanup(pdf: Path, meta: dict, doc: dict, rows: list[dict]) -> dict:
    """Called only after a successful HF check. Commit the index last, then delete immediately."""
    validate_summary(doc)
    sections = extract(pdf, doc)
    row = {
        **meta,
        "status": "done",
        "page_count": len(sections),
        "ocr_pages": [s["page"] for s in sections if s["method"] == "ocr"],
    }
    record = {**row, **{k: doc[k] for k in SUMMARY}, "extracted_sections": sections}
    base = data_base(row)
    atomic(base.with_suffix(".json"), dump(record))
    atomic(base.with_suffix(".md"), markdown(record, row))
    updated = [r for r in rows if r["id"] != row["id"]] + [row]
    atomic(INDEX, "".join(dump(r, compact=True) for r in updated))
    rows[:] = updated
    cleanup(pdf)
    return row
