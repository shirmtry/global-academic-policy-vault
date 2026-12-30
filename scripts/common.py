"""Shared paths, validation and durable, UTF-8 storage for the public catalog."""

from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog"
INDEX = CATALOG / "index.jsonl"
FAILURES = ROOT / "logs" / "failed.jsonl"
CACHE = ROOT / "tmp_pdfs"
GH_REPO = "shirmtry/global-academic-policy-vault"
HF_REPO = "SHIRMTRY/global-academic-policy-pdfs"
HF_BASE = f"https://huggingface.co/datasets/{HF_REPO}"
GH_BASE = f"https://github.com/{GH_REPO}"
PAGES = "https://shirmtry.github.io/global-academic-policy-vault/"
FIELDS = (
    "id",
    "title",
    "authors_or_agency",
    "year",
    "type",
    "country_or_region",
    "topic_tags",
    "status",
    "hf_repo",
    "hf_path",
    "hf_url",
    "hf_resolve_url",
    "source_url",
    "doi",
    "sha256",
    "file_size_bytes",
    "license",
    "retrieved_at",
)
SUMMARY = ("abstract_or_exec_summary", "key_findings", "policy_recommendations")


def now() -> str:
    return (
        datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    )


def dump(value, *, compact=False) -> str:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            indent=None if compact else 2,
            separators=(",", ":") if compact else None,
            allow_nan=False,
        )
        + "\n"
    )


def atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, suffix=".tmp") as f:
        tmp = Path(f.name)
        try:
            f.write(content.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(s)
        for s in path.read_text(encoding="utf-8").splitlines()
        if s.strip()
    ]


def get_sources() -> dict:
    config = yaml.safe_load((CATALOG / "sources.yml").read_text(encoding="utf-8"))
    return {s["id"]: s for s in config["sources"]}


def normalized_doi(doi: str | None) -> str:
    return re.sub(
        r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", (doi or "").strip().casefold()
    )


def normalized_url(url: str) -> str:
    u = urlsplit(url.strip())
    queries = sorted(
        (k, v)
        for k, v in parse_qsl(u.query, keep_blank_values=True)
        if not k.casefold().startswith("utm_")
    )
    return urlunsplit(
        (
            u.scheme.casefold(),
            u.netloc.casefold(),
            u.path.rstrip("/"),
            urlencode(queries),
            "",
        )
    )


def duplicate(doc: dict, rows: list[dict]) -> dict | None:
    doi = normalized_doi(doc.get("doi"))
    url = normalized_url(doc["source_url"])
    for r in rows:
        if r["status"] == "done" and (
            r["id"].casefold() == doc["id"].casefold()
            or normalized_url(r["source_url"]) == url
            or (doi and doi == normalized_doi(r.get("doi")))
        ):
            return r
    return None


def require(condition, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_url(url: str, hosts: list[str] | None = None) -> None:
    u = urlsplit(url)
    require(
        u.scheme == "https"
        and u.hostname
        and u.port in (None, 443)
        and not u.username
        and not u.password
        and not re.search(r"[\s<>\\]", url),
        "Invalid HTTPS URL",
    )
    if hosts is not None:
        require(u.hostname in hosts, "Host missing from reviewed source registry")


def paths(doc: dict) -> dict:
    ident, year, kind = doc["id"], doc["year"], doc["type"]
    require(
        re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", ident) and 2 < len(ident) <= 76,
        "Invalid identifier",
    )
    require(
        isinstance(year, int) and 1500 <= year <= datetime.now(timezone.utc).year,
        "Invalid year",
    )
    require(kind in ("academic", "policy"), "Invalid document type")
    region = doc["region_slug"]
    require(re.fullmatch(r"[a-z]{2,12}(?:-[a-z]{2,12})*", region), "Invalid region")
    folder = "academic" if kind == "academic" else "policy/" + region
    path = f"{folder}/{year}/{ident}.pdf"
    return {
        "hf_repo": HF_REPO,
        "hf_path": path,
        "hf_url": f"{HF_BASE}/blob/main/{path}",
        "hf_resolve_url": f"{HF_BASE}/resolve/main/{path}",
    }


def data_base(row: dict) -> Path:
    return (ROOT / "data" / paths(row)["hf_path"]).with_suffix("")


def validate_summary(doc: dict) -> None:
    findings, recs = doc["key_findings"], doc["policy_recommendations"]
    require(
        isinstance(findings, list) and 3 <= len(findings) <= 5, "Expected 3–5 findings"
    )
    require(
        isinstance(recs, list) and (doc["type"] != "policy" or recs),
        "Missing recommendations",
    )
    require(
        all(
            isinstance(s, str) and s.strip()
            for s in [doc["abstract_or_exec_summary"], *findings, *recs]
        ),
        "Empty summary",
    )


def prepare(doc: dict, src: dict) -> dict:
    require(
        doc["type"] == src["type"] and doc["language"] in src["languages"],
        "Source mismatch",
    )
    require(doc.get("redistribution_reviewed") is True, "Rights review required")
    for field in ("title", "title_vi", "country_or_region", "rights_evidence"):
        require(isinstance(doc[field], str) and doc[field].strip(), f"Missing {field}")
    for field in ("authors_or_agency", "topic_tags", "verify_terms"):
        require(
            isinstance(doc[field], list)
            and doc[field]
            and all(isinstance(x, str) and x.strip() for x in doc[field]),
            f"Invalid {field}",
        )
    validate_url(doc["source_url"], [urlsplit(src["home"]).hostname])
    validate_url(doc["pdf_url"], src["hosts"])
    validate_url(src["license_url"])
    doi = doc["doi"]
    require(doi is None or re.fullmatch(r"10\.\d{4,9}/\S+", doi), "Invalid DOI")
    validate_summary(doc)
    return {
        **{k: v for k, v in doc.items() if k not in (*SUMMARY, "verify_terms")},
        **paths(doc),
        "license": src["license"],
        "license_url": src["license_url"],
        "attribution": src["attribution"],
    }
