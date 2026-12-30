"""Reject PDF files (including renamed ones), secrets files and local state in Git."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT)


def check_index() -> None:
    for item in git("ls-files", "--stage", "-z").split(b"\0"):
        if not item:
            continue
        spec, raw = item.split(b"\t", 1)
        mode, oid, stage = spec.decode().split()
        filename = raw.decode("utf-8", "surrogateescape")
        path = PurePosixPath(filename.casefold())
        if path.name.endswith(".pdf") or any(
            s in {"tmp_pdfs", ".vault", "__pycache__", ".venv", ".env"}
            or s.startswith(".env.")
            for s in path.parts
        ):
            raise ValueError(f"Forbidden file in Git index: {filename}")
        if stage != "0" or mode not in ("100644", "100755"):
            raise ValueError(f"Expected an ordinary file: {filename}")
        if b"%PDF-" in git("cat-file", "blob", oid)[:1024]:
            raise ValueError(f"PDF signature detected: {filename}")


if __name__ == "__main__":
    try:
        check_index()
    except (ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
    print("Git index verified: no PDF or local state.")
