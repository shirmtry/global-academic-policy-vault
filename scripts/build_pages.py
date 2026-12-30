"""Rebuild short public summaries only. Never copy raw text, PDFs or logs into site/."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import quote

from common import (
    FIELDS,
    GH_BASE,
    INDEX,
    ROOT,
    atomic,
    data_base,
    dump,
    duplicate,
    load_jsonl,
    paths,
    require,
    validate_summary,
    validate_url,
)

PUBLIC = (
    "id",
    "title",
    "title_vi",
    "authors_or_agency",
    "year",
    "type",
    "country_or_region",
    "topic_tags",
    "key_findings",
    "policy_recommendations",
    "hf_url",
    "source_url",
)
OUTPUT = ROOT / "site" / "summaries" / "index.json"


def load_record(row: dict) -> dict:
    key = row["id"]
    require(
        all(f in row and (f == "doi" or row[f]) for f in FIELDS),
        f"Missing metadata: {key}",
    )
    require(
        all(row.get(k) == v for k, v in paths(row).items()),
        f"Inconsistent HF path: {key}",
    )
    require(
        re.fullmatch("[0-9a-f]{64}", row["sha256"]) and row["file_size_bytes"] > 0,
        f"Invalid file attributes: {key}",
    )
    validate_url(row["source_url"])
    base = data_base(row)
    record = json.loads(base.with_suffix(".json").read_text(encoding="utf-8"))
    require(all(record[k] == v for k, v in row.items()), f"Metadata mismatch: {key}")
    validate_summary(record)
    sections = record["extracted_sections"]
    require(
        [s["page"] for s in sections] == list(range(1, row["page_count"] + 1)),
        f"Incomplete pages: {key}",
    )
    md_file = base.with_suffix(".md")
    markdown = md_file.read_text(encoding="utf-8")
    require(
        all(f"`{name}`" in markdown for name in FIELDS)
        and all(
            row[k] in markdown
            for k in ("hf_path", "hf_url", "hf_resolve_url", "sha256")
        ),
        f"Markdown metadata incomplete: {key}",
    )
    require(
        markdown.count("\n### Trang ") == len(sections),
        f"Markdown pages missing: {key}",
    )
    summary = {field: record[field] for field in PUBLIC}
    summary["details_url"] = f"{GH_BASE}/blob/main/" + quote(
        md_file.relative_to(ROOT).as_posix()
    )
    return summary


def write_or_check(path: Path, body: str, check: bool):
    if check:
        require(path.read_text(encoding="utf-8") == body, f"Out of date: {path.name}")
    else:
        atomic(path, body)


def build(*, check=False) -> int:
    rows, summaries = [], []
    for row in load_jsonl(INDEX):
        if row["status"] != "done":
            continue
        require(duplicate(row, rows) is None, f"Duplicate record: {row['id']}")
        require(
            all(row["sha256"] != prev["sha256"] for prev in rows), "Duplicate SHA-256"
        )
        summaries.append(load_record(row))
        rows.append(row)
    summaries.sort(key=lambda d: -d["year"])
    write_or_check(OUTPUT, dump(summaries), check)
    studies = sum(r["type"] == "academic" for r in rows)
    pages = sum(r["page_count"] for r in rows)
    stats = (
        f"<!-- stats:start -->\n**{len(rows)} tài liệu** · {studies} nghiên cứu · "
        f"{len(rows) - studies} văn bản chính sách · {pages} trang\n<!-- stats:end -->"
    )
    readme = ROOT / "README.md"
    new, count = re.subn(
        "<!-- stats:start -->.*?<!-- stats:end -->",
        stats,
        readme.read_text(encoding="utf-8"),
        flags=re.S,
    )
    require(count == 1, "README stats markers missing")
    write_or_check(readme, new, check)
    for p in (ROOT / "site").rglob("*"):
        if p.is_file():
            require(
                not p.is_symlink()
                and (
                    p == OUTPUT
                    or p.suffix in {".js", ".css", ".svg", ".html"}
                    or (
                        p.parent == ROOT / "site" / "assets" / "fonts"
                        and (p.suffix == ".woff2" or p.name.endswith("-OFL.txt"))
                    )
                    or p.name in {".gitkeep", ".nojekyll"}
                ),
                f"Unexpected public asset: {p.name}",
            )
    print(f"{len(rows)} summaries, {pages} pages verified.")
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Check existing outputs without writing"
    )
    build(check=parser.parse_args().check)
