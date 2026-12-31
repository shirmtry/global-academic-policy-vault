"""Download just one reviewed original. Confirm the bytes on HF before extraction."""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from urllib.parse import urljoin

import httpx
import pymupdf
import requests
from huggingface_hub import HfApi

from common import CACHE, GH_BASE, HF_REPO, atomic, dump, now, require, validate_url

LIMIT = 150 * 1024 * 1024
TIMEOUT = (12, 75)
USER_AGENT = f"AcademicPolicyVault/1.0 (+{GH_BASE})"


class Blocked(RuntimeError):
    """Stop on authentication or a source access restriction. Never work around it."""


def status(exc) -> int | None:
    return getattr(getattr(exc, "response", None), "status_code", None)


def retry(operation):
    for attempt in range(3):
        try:
            return operation()
        except Exception as exc:
            code = status(exc)
            if code in (401, 403, 407, 451):
                raise Blocked(f"Access denied (HTTP {code})") from exc
            transient = (
                code in (408, 409, 425, 429)
                or (code and 500 <= code <= 599)
                or isinstance(
                    exc,
                    (
                        requests.Timeout,
                        requests.ConnectionError,
                        requests.exceptions.ChunkedEncodingError,
                        httpx.TransportError,
                        TimeoutError,
                    ),
                )
            )
            if not transient or attempt == 2:
                if code == 429:
                    raise Blocked("Rate limit reached (HTTP 429)") from exc
                raise
            delay = getattr(getattr(exc, "response", None), "headers", {}).get(
                "Retry-After", ""
            )
            seconds = int(delay) if delay.isdecimal() else 2 ** (attempt + 1)
            if seconds > 120:
                raise Blocked(f"Server requested a pause of {seconds} seconds") from exc
            print(
                f"  retry {attempt + 2}/3 in {seconds}s ({code or type(exc).__name__})",
                flush=True,
            )
            time.sleep(seconds)


def fingerprint(pdf: Path) -> tuple[str, int]:
    size = pdf.stat().st_size
    with pdf.open("rb") as stream:
        require(
            0 < size <= LIMIT and b"%PDF-" in stream.read(1024), "Missing PDF header"
        )
        stream.seek(max(0, size - 4096))
        require(b"%%EOF" in stream.read(), "Truncated PDF")
        stream.seek(0)
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    with pymupdf.open(pdf, filetype="pdf") as parsed:
        require(
            parsed.is_pdf and not parsed.needs_pass and 0 < parsed.page_count <= 1500,
            "Empty, encrypted or unsupported PDF",
        )
    return sha, size


def download(row: dict, hosts: list[str]) -> tuple[Path, dict]:
    CACHE.mkdir(exist_ok=True)
    pdf = CACHE / (row["id"] + ".pdf")
    partial = pdf.with_suffix(".pdf.partial")
    require(
        not pdf.is_symlink() and not partial.is_symlink(), "Unsafe local cache file"
    )
    require(
        CACHE.resolve() == CACHE, "PDF buffer must be inside the current repository"
    )
    if pdf.exists():
        # Only resume a verified file from this source. Keep it on any upload failure.
        sha, size = fingerprint(pdf)
        receipt = json.loads(
            pdf.with_suffix(".receipt.json").read_text(encoding="utf-8")
        )
        require(
            receipt["pdf_url"] == row["pdf_url"] and receipt["sha256"] == sha,
            "Cached PDF needs review",
        )
        return pdf, {
            "sha256": sha,
            "file_size_bytes": size,
            "retrieved_at": receipt["retrieved_at"],
        }

    def attempt():
        url = row["pdf_url"]
        try:
            for _ in range(5):
                validate_url(url, hosts)
                with requests.get(
                    url,
                    stream=True,
                    allow_redirects=False,
                    timeout=TIMEOUT,
                    headers={"User-Agent": USER_AGENT, "Accept": "application/pdf"},
                ) as resp:
                    if resp.is_redirect:
                        url = urljoin(url, resp.headers["Location"])
                        continue
                    resp.raise_for_status()
                    media_type = resp.headers.get("Content-Type", "").lower()
                    if "html" in media_type or resp.status_code == 202:
                        raise Blocked(
                            "Source returned HTML or a challenge instead of a PDF"
                        )
                    require(resp.status_code == 200, "Unexpected PDF response")
                    size = int(resp.headers.get("Content-Length") or 0)
                    require(size <= LIMIT, "PDF too large")
                    with partial.open("wb") as fh:
                        for chunk in resp.iter_content(128 * 1024):
                            require(fh.tell() + len(chunk) <= LIMIT, "PDF too large")
                            fh.write(chunk)
                        fh.flush()
                        os.fsync(fh.fileno())
                    if size and not resp.headers.get("Content-Encoding"):
                        require(partial.stat().st_size == size, "Incomplete response")
                    sha, size = fingerprint(partial)
                    metadata = {
                        "sha256": sha,
                        "file_size_bytes": size,
                        "retrieved_at": now(),
                    }
                    atomic(
                        pdf.with_suffix(".receipt.json"),
                        dump({**metadata, "pdf_url": row["pdf_url"]}),
                    )
                    os.replace(partial, pdf)
                    return pdf, metadata
            raise ValueError("Too many redirects")
        finally:
            partial.unlink(missing_ok=True)

    return retry(attempt)


def remote_file(api: HfApi, path: str, revision: str = "main"):
    found = api.get_paths_info(
        repo_id=HF_REPO, paths=[path], repo_type="dataset", revision=revision
    )
    return next((item for item in found if item.path == path), None)


def confirm(api: HfApi, row: dict, *, stream_hash: bool = False) -> None:
    """Check the live remote path, size and digest. Never populate a local HF PDF cache."""
    item = remote_file(api, row["hf_path"])
    require(
        item is not None and item.size == row["file_size_bytes"],
        "HF path or byte count mismatch",
    )
    if item.lfs:
        require(item.lfs.sha256 == row["sha256"], "HF LFS digest mismatch")
    if not item.lfs or stream_hash:
        digest = hashlib.sha256()
        total = 0
        with requests.get(
            row["hf_resolve_url"],
            timeout=TIMEOUT,
            stream=True,
            headers={"User-Agent": USER_AGENT},
        ) as r:
            r.raise_for_status()
            for chunk in r.iter_content(256 * 1024):
                total += len(chunk)
                require(total <= row["file_size_bytes"], "HF returned excess data")
                digest.update(chunk)
        require(
            total == row["file_size_bytes"] and digest.hexdigest() == row["sha256"],
            "Public HF download differs from original",
        )


def upload_confirmed(api: HfApi, row: dict, pdf: Path) -> bool:
    """Never overwrite an existing path. A lost response can safely be retried."""
    pushed = False

    def attempt():
        nonlocal pushed
        head = api.dataset_info(HF_REPO).sha
        if remote_file(api, row["hf_path"], head) is None:
            api.upload_file(
                path_or_fileobj=pdf,
                path_in_repo=row["hf_path"],
                repo_id=HF_REPO,
                repo_type="dataset",
                revision="main",
                parent_commit=head,
                commit_message=f"pdf({row['source']}): add {row['id']}",
            )
            pushed = True
        confirm(api, row)
        return pushed

    return retry(attempt)
