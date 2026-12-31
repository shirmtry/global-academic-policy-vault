"""Reject PDF files (including renamed ones), secrets files and local state in Git."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT)


def check_blobs(blobs: dict[str, str]) -> None:
    """Read objects through one Git process, with bounded memory even for large blobs."""
    with subprocess.Popen(
        ["git", "cat-file", "--batch"],
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as cat:
        try:
            for oid, filename in blobs.items():
                cat.stdin.write(oid.encode("ascii") + b"\n")
                cat.stdin.flush()
                header = cat.stdout.readline().split()
                if len(header) != 3 or header[1] != b"blob":
                    raise ValueError(f"Cannot read Git blob: {filename}")
                size = int(header[2])
                start = cat.stdout.read(min(size, 1024))
                remaining = size - len(start)
                while remaining:
                    chunk = cat.stdout.read(min(remaining, 128 * 1024))
                    if not chunk:
                        raise ValueError(f"Truncated Git blob: {filename}")
                    remaining -= len(chunk)
                if cat.stdout.read(1) != b"\n":
                    raise ValueError(f"Bad Git blob terminator: {filename}")
                if b"\x25PDF-" in start:
                    raise ValueError(f"PDF signature detected: {filename}")
        finally:
            cat.stdin.close()
    if cat.returncode:
        raise ValueError("Git blob inspection failed")


def check_index() -> None:
    blobs = {}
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
        blobs[oid] = filename
    check_blobs(blobs)


if __name__ == "__main__":
    try:
        check_index()
    except (ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
    print("Git index verified: no PDF or local state.")
