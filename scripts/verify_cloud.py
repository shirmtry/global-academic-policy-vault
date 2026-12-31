"""Verify publication of a main commit, its Pages deployment and original PDFs."""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path

import requests
from huggingface_hub import HfApi

from build_pages import OUTPUT, build
from common import (
    CACHE,
    FAILURES,
    GH_BASE,
    GH_REPO,
    HF_BASE,
    HF_REPO,
    INDEX,
    PAGES,
    ROOT,
    data_base,
    load_jsonl,
    require,
)
from fetch_and_sync_hf import TIMEOUT, confirm, retry
from guard_git import check_blobs, check_index, git
from dataset_card import read_public, render


def gh_api(path: str) -> dict:
    return json.loads(
        subprocess.check_output(
            ["gh", "api", f"repos/{GH_REPO}/{path}"], cwd=ROOT, timeout=60
        )
    )


def wait_for_pages(head: str, seconds: int = 900) -> str:
    """Find the deployment for this commit, including re-runs."""
    deadline = time.monotonic() + seconds
    last = None
    while True:
        result = gh_api(
            f"actions/workflows/pages.yml/runs?head_sha={head}&branch=main&per_page=10"
        )
        runs = [run for run in result["workflow_runs"] if run["head_sha"] == head]
        if runs:
            run = max(runs, key=lambda r: r["id"])
            if last != (run["id"], run["status"]):
                print("Pages", run["html_url"], run["status"], flush=True)
                last = (run["id"], run["status"])
            if run["status"] == "completed":
                require(
                    run["conclusion"] == "success",
                    f"Pages failed, inspect: gh run view {run['id']} --log-failed",
                )
                jobs = gh_api(f"actions/runs/{run['id']}/jobs")["jobs"]
                require(
                    any(
                        j["name"] == "Deploy GitHub Pages"
                        and j["conclusion"] == "success"
                        for j in jobs
                    ),
                    "Deployment job missing or skipped",
                )
                return run["html_url"]
        if time.monotonic() >= deadline:
            raise TimeoutError(f"GitHub Pages run did not finish for {head}")
        time.sleep(6)


def public_equal(url: str, file: Path):
    def check():
        with requests.get(url, timeout=TIMEOUT) as r:
            r.raise_for_status()
            return r.content == file.read_bytes()

    return retry(check)


def verify_pages(head: str):
    for file in (ROOT / "site/index.html", OUTPUT):
        path = file.relative_to(ROOT / "site").as_posix()
        # A completed deploy may take a few seconds to reach the edge cache.
        url = f"{PAGES}{path}?rev={head}"
        for attempt in range(12):
            try:
                if public_equal(url, file):
                    break
            except requests.HTTPError as exc:
                if exc.response.status_code != 404:
                    raise
            if attempt == 11:
                raise ValueError(f"Live Pages differs from {path} at {head}")
            time.sleep(5)
    r = requests.get(PAGES, timeout=TIMEOUT)
    r.raise_for_status()
    require('id="cards"' in r.text, "Unexpected public homepage")


def check_history() -> int:
    """Inspect all historical Git blobs, including content with renamed files."""
    objects = git("rev-list", "--objects", "--all").splitlines()
    for item in objects:
        _, _, name = item.partition(b" ")
        require(not name.lower().endswith(b".pdf"), "PDF filename in Git history")
    ids = [item.partition(b" ")[0] for item in objects]
    data = subprocess.check_output(
        ["git", "cat-file", "--batch-check=%(objectname) %(objecttype)"],
        input=b"\n".join(ids) + b"\n",
        cwd=ROOT,
    )
    blobs = [
        line.split()[0].decode()
        for line in data.splitlines()
        if line.endswith(b" blob")
    ]
    check_blobs({oid: oid for oid in blobs})
    return len(blobs)


def verify_release(head: str, *, thorough=False, wait=900) -> dict:
    check_index()
    require(git("rev-parse", "HEAD").decode().strip() == head, "Unexpected local SHA")
    require(
        gh_api("commits/main")["sha"] == head, "GitHub main differs from local commit"
    )
    workflow = wait_for_pages(head, wait)
    verify_pages(head)
    rows = [row for row in load_jsonl(INDEX) if row["status"] == "done"]
    hf = HfApi(token=False)
    files = retry(lambda: hf.list_repo_files(HF_REPO, repo_type="dataset"))
    pdfs = {f for f in files if f.lower().endswith(".pdf")}
    indexed = {r["hf_path"] for r in rows}
    require(indexed <= pdfs, "Missing PDF on Hugging Face")
    tree = gh_api(f"git/trees/{head}?recursive=1")
    require(not tree["truncated"], "GitHub tree too large for a single response")
    paths = {entry["path"]: entry for entry in tree["tree"] if entry["type"] == "blob"}
    require(not any(p.lower().endswith(".pdf") for p in paths), "PDF in GitHub tree")
    local = {}
    for entry in git("ls-tree", "-r", "-z", head).split(b"\0"):
        if entry:
            header, key = entry.decode().split("\t", 1)
            local[key] = header.split()[-1]
    for r in rows:
        for ext in (".json", ".md"):
            path = data_base(r).with_suffix(ext).relative_to(ROOT).as_posix()
            require(
                path in paths and local.get(path) == paths[path]["sha"],
                f"Missing or inconsistent remote file: {path}",
            )
        if thorough:
            retry(lambda: confirm(hf, r, stream_hash=True))
            print("Public PDF verified:", r["id"], flush=True)
    if thorough:
        require(not pdfs - indexed, "Unindexed PDFs on HF, see logs/failed.jsonl")
    failures = load_jsonl(FAILURES)
    result = {
        "commit": head,
        "actions": workflow,
        "github": GH_BASE,
        "hf": HF_BASE,
        "pages": PAGES,
        "hf_total": len(pdfs),
        "hf_bytes_indexed": sum(r["file_size_bytes"] for r in rows),
        "hf_pending": len(pdfs - indexed),
        "json_total": len(rows),
        "md_total": len(rows),
        "pages_extracted": sum(r["page_count"] for r in rows),
        "tmp_bytes": sum(p.stat().st_size for p in CACHE.rglob("*") if p.is_file()),
        "unresolved": len({e["id"] for e in failures if not e.get("resolved_at")}),
        "log": GH_BASE + "/blob/main/logs/failed.jsonl",
    }
    if thorough:
        revision = retry(lambda: hf.dataset_info(HF_REPO).sha)
        require(
            retry(lambda: read_public(revision)) == render(rows), "Stale dataset card"
        )
        result["git_blobs_checked"] = check_history()
        require(result["tmp_bytes"] == 0, "Local PDF buffer is not empty")
        require(
            not git("status", "--porcelain"),
            "Working tree contains unpublished changes",
        )
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--full",
        action="store_true",
        help="Hash every public PDF in memory and inspect all Git history",
    )
    cli.add_argument(
        "--wait", type=int, default=900, help="Maximum wait for deployment in seconds"
    )
    args = cli.parse_args()
    build(check=True)
    print(
        json.dumps(
            verify_release(
                git("rev-parse", "HEAD").decode().strip(),
                thorough=args.full,
                wait=args.wait,
            ),
            indent=2,
            ensure_ascii=False,
        )
    )
