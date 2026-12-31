"""Run one reviewed batch in order, publish immediately and report a verified commit."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml
from filelock import FileLock
from huggingface_hub import HfApi

from build_pages import build, load_record
from common import (
    CACHE,
    CATALOG,
    FAILURES,
    GH_BASE,
    GH_REPO,
    HF_BASE,
    HF_REPO,
    INDEX,
    PAGES,
    ROOT,
    atomic,
    data_base,
    dump,
    duplicate,
    get_sources,
    load_jsonl,
    now,
    prepare,
    require,
)
from extract_pdf import cleanup, extract_index_cleanup
from fetch_and_sync_hf import (
    Blocked,
    confirm,
    download,
    fingerprint,
    retry,
    status,
    upload_confirmed,
)
from guard_git import check_index
from dataset_card import sync_card
from verify_cloud import verify_release
from sources import check_publisher


def run(*cmd: str) -> str:
    return subprocess.check_output(cmd, cwd=ROOT, text=True, encoding="utf-8").strip()


def git(*args: str) -> str:
    return run("git", *args)


def preflight(api: HfApi) -> None:
    require(git("branch", "--show-current") == "main", "Run on main")
    require(
        git("remote", "get-url", "origin").removesuffix(".git")
        in (GH_BASE, f"git@github.com:{GH_REPO}"),
        "Unexpected GitHub remote",
    )
    require(
        run(
            "gh",
            "repo",
            "view",
            GH_REPO,
            "--json",
            "viewerPermission",
            "--jq",
            ".viewerPermission",
        )
        in ("ADMIN", "MAINTAIN", "WRITE"),
        "Missing GitHub write permission",
    )
    require(
        git("ls-remote", "origin", "refs/heads/main").split()[0]
        == git("rev-parse", "HEAD"),
        "Sync main and push any pending local commit before ingesting",
    )
    require(
        not git("diff", "--cached", "--name-only"),
        "Resolve staged changes before ingestion",
    )
    require(
        not git(
            "status",
            "--porcelain",
            "--",
            "catalog/batches",
            "catalog/sources.yml",
            "scripts",
        ),
        "Commit the reviewed batch manifest, registry and scripts first",
    )
    check_index()
    retry(api.whoami)
    info = retry(lambda: api.dataset_info(HF_REPO))
    require(
        not info.private and any(s.rfilename == "README.md" for s in info.siblings),
        "Public HF dataset card missing",
    )
    CACHE.mkdir(exist_ok=True)
    require(CACHE.resolve() == CACHE, "Unexpected PDF cache directory")


def batch_plan(number: int) -> list[dict]:
    plan = yaml.safe_load(
        (CATALOG / "batches" / f"{number:03}.yml").read_text(encoding="utf-8")
    )
    docs = plan["documents"]
    require(plan["batch"] == number, "Wrong batch number")
    lo, hi = (3, 5) if number == 1 else (10, 20)
    require(lo <= len(docs) <= hi, f"Expected {lo}–{hi} reviewed documents")
    return docs


def report_failure(batch: int, doc: dict, stage: str, exc: Exception, pdf: Path | None):
    # Never log bearer tokens, signed storage URLs, response bodies or absolute local paths.
    reason = type(exc).__name__
    if isinstance(exc, (ValueError, Blocked)) and not status(exc):
        message = str(exc).partition("\n")[0][:180]
        if "://" not in message and "hf_" not in message:
            reason += " - " + message
    entry = {
        "at": now(),
        "batch": batch,
        "id": doc.get("id"),
        "stage": stage,
        "source": doc.get("source"),
        "error": reason,
        "http": status(exc) or status(exc.__cause__),
        "pdf_retained": bool(pdf and pdf.exists()),
    }
    with FAILURES.open("a", encoding="utf-8", newline="\n") as log:
        log.write(dump(entry, compact=True))
        log.flush()
        os.fsync(log.fileno())
    print("  ERROR", dump(entry, compact=True).strip(), flush=True)


def resolve_failures(complete: set[str]):
    events = load_jsonl(FAILURES)
    dirty = False
    for e in events:
        if e.get("id") in complete and not e.get("resolved_at"):
            e.update(
                {
                    "resolved_at": now(),
                    "resolution": "Verified, indexed and cleared the local PDF.",
                }
            )
            dirty = True
    if dirty:
        atomic(FAILURES, "".join(dump(e, compact=True) for e in events))


def publish(label: str, batch: int, count: int, rows: list[dict]) -> str:
    build()
    check_index()
    tracked = [
        "catalog/index.jsonl",
        "logs/failed.jsonl",
        "README.md",
        "site/summaries/index.json",
    ]
    for row in rows:
        if row["status"] == "done":
            tracked.extend(
                str(data_base(row).with_suffix(ext).relative_to(ROOT))
                for ext in (".json", ".md")
            )
    # A pathspec file avoids the Windows command-line limit for a large catalog.
    pathspec = ROOT / ".vault" / "publish-paths"
    try:
        atomic(pathspec, "\0".join(Path(path).as_posix() for path in tracked) + "\0")
        git("add", "--pathspec-from-file=" + str(pathspec), "--pathspec-file-nul")
    finally:
        pathspec.unlink(missing_ok=True)
    check_index()
    if git("diff", "--cached", "--name-only"):
        print(
            git("commit", "-m", f"data({label}): add batch {batch} ({count} docs)"),
            flush=True,
        )
        print(git("push", "origin", "main"), flush=True)
    head = git("rev-parse", "HEAD")
    require(
        git("ls-remote", "origin", "refs/heads/main").split()[0] == head,
        "Push could not be verified",
    )
    return head


def ingest(batch: int, api: HfApi):
    docs = batch_plan(batch)
    sources = get_sources()
    preflight(api)
    rows = load_jsonl(INDEX)
    new = uploaded = failed = skipped = 0
    blocked = False
    complete = set()
    processed_sources = []
    for doc in docs:
        stage, pdf = "validate", None
        try:
            print(f"[{doc.get('id', '?')}]", flush=True)
            src = sources[doc["source"]]
            meta = prepare(doc, src)
            pdf = CACHE / (meta["id"] + ".pdf")
            prev = duplicate(meta, rows)
            if prev:
                # Recover the narrow crash window after the index write, before unlink().
                if prev["id"] == meta["id"] and (
                    pdf.exists() or pdf.with_suffix(".receipt.json").exists()
                ):
                    stage = "cleanup"
                    if pdf.exists():
                        require(
                            not pdf.is_symlink()
                            and fingerprint(pdf)[0] == prev["sha256"],
                            "Unexpected cached PDF",
                        )
                    load_record(prev)
                    retry(lambda: confirm(api, prev))
                    cleanup(pdf)
                if prev["id"] == meta["id"]:
                    complete.add(meta["id"])
                print(f"  already indexed: {prev['id']}", flush=True)
                skipped += 1
                continue
            stage = "publisher"
            check_publisher(doc, src)
            stage = "download"
            pdf, attr = download(meta, src["hosts"])
            meta.update(attr)
            print(
                f"  {attr['file_size_bytes']:,} bytes, SHA-256 {attr['sha256']}",
                flush=True,
            )
            same = next(
                (
                    r
                    for r in rows
                    if r["status"] == "done" and r["sha256"] == meta["sha256"]
                ),
                None,
            )
            if same:
                load_record(same)
                retry(lambda: confirm(api, same))
                cleanup(pdf)
                skipped += 1
                complete.add(same["id"])
                print(f"  identical to {same['id']}", flush=True)
                continue
            stage = "upload_verify"
            uploaded += int(upload_confirmed(api, meta, pdf))
            print(f"  verified HF: {meta['hf_path']}", flush=True)
            stage = "extract_index_cleanup"
            row = extract_index_cleanup(pdf, meta, doc, rows)
            complete.add(meta["id"])
            processed_sources.append(meta["source"])
            new += 1
            print(f"  {row['page_count']} pages indexed, local PDF removed", flush=True)
        except Exception as exc:
            failed += 1
            report_failure(batch, doc, stage, exc, pdf)
            if (
                isinstance(exc, Blocked)
                or status(exc) in (401, 403, 429, 451)
                or stage == "upload_verify"
            ):
                blocked = True
                break
    resolve_failures(complete)
    label = "+".join(
        dict.fromkeys(processed_sources or [d.get("source", "unknown") for d in docs])
    )
    sha = publish(label, batch, new, rows)
    stats = {
        "batch": batch,
        "added": new,
        "hf_new": uploaded,
        "json_added": new,
        "md_added": new,
        "skipped": skipped,
        "failed": failed,
        "blocked": blocked,
        "commit": sha,
        "tmp_bytes": sum(p.stat().st_size for p in CACHE.rglob("*") if p.is_file()),
        "github": GH_BASE,
        "hf": HF_BASE,
        "pages": PAGES,
    }
    if not blocked:
        try:
            sync_card(api)
            stats.update(verify_release(sha))
        except Exception as exc:
            stats["verification_error"] = type(exc).__name__
            print(json.dumps(stats, indent=2), flush=True)
            raise
    print(json.dumps(stats, indent=2), flush=True)
    return 2 if blocked else int(bool(failed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", type=int, required=True)
    parser.add_argument(
        "--validate", action="store_true", help="Validate inputs offline and exit"
    )
    args = parser.parse_args()
    if args.validate:
        sources, seen = get_sources(), []
        for d in batch_plan(args.batch):
            meta = prepare(d, sources[d["source"]])
            require(duplicate(meta, seen) is None, "Duplicate in batch manifest")
            seen.append({**meta, "status": "done"})
        print(f"{len(seen)} reviewed inputs validated.")
        return 0
    (ROOT / ".vault").mkdir(exist_ok=True)
    with FileLock(str(ROOT / ".vault" / "ingest.lock"), timeout=0):
        try:
            return ingest(args.batch, HfApi())
        except (
            Blocked,
            subprocess.CalledProcessError,
            TimeoutError,
            ValueError,
        ) as exc:
            print(f"Batch stopped: {exc}", file=sys.stderr)
            return 2
        except Exception as exc:
            # Do not print private request URLs or authorization headers on remote errors.
            print(
                f"Batch stopped: {type(exc).__name__}, HTTP {status(exc)}. Check gh auth status and hf auth whoami.",
                file=sys.stderr,
            )
            return 2


if __name__ == "__main__":
    sys.exit(main())
