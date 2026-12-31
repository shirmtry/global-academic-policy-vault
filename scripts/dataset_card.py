"""Maintain corpus statistics and source credits in the public Hugging Face dataset card."""

from __future__ import annotations

from urllib.parse import quote
import requests
from huggingface_hub import HfApi

from common import GH_BASE, HF_BASE, HF_REPO, INDEX, PAGES, load_jsonl, require
from fetch_and_sync_hf import TIMEOUT, retry


START = "<!-- catalog:begin -->"
END = "<!-- catalog:end -->"


def md(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("|", r"\|")
        .replace("[", r"\[")
        .replace("]", r"\]")
        .replace("\n", " ")
    )


def render(rows: list[dict]) -> str:
    docs = sorted(
        (row for row in rows if row["status"] == "done"), key=lambda r: -r["year"]
    )
    languages = "\n".join("- " + code for code in sorted({d["language"] for d in docs}))
    sizes = sum(r["file_size_bytes"] for r in docs)
    pages = sum(r["page_count"] for r in docs)
    index = GH_BASE + "/blob/main/catalog/index.jsonl"
    lines = [
        f"""---
pretty_name: Global Academic & Policy PDFs
language:
{languages}
license: other
license_name: document-specific
license_link: {index}
tags:
- pdf
- open-access
- public-policy
- research
---

{START}
# Global Academic & Policy PDFs

**{len(docs)} original PDFs · {pages} pages · {sizes:,} bytes**

[Browse summaries in Vietnamese]({PAGES}) · [Machine-readable index]({GH_BASE.replace("github.com", "raw.githubusercontent.com")}/main/catalog/index.jsonl) · [Source registry]({GH_BASE}/blob/main/catalog/sources.yml)

This dataset preserves the original, unmodified publications. Each title below opens the PDF. The record links to a text extraction with author credits, source, license evidence, SHA-256, download URL, retrieval time and byte count. The GitHub Pages site provides short Vietnamese summaries. The summaries and OCR are unofficial and may contain errors.

## Hồ sơ tài liệu · Documents

| Year | Original PDF and authors | Rights | Source and extraction |
| --- | --- | --- | --- |"""
    ]
    for r in docs:
        record = GH_BASE + "/blob/main/data/" + quote(r["hf_path"][:-4] + ".md")
        credits = md(", ".join(r["authors_or_agency"]))
        lines.append(
            f"| {r['year']} | [{md(r['title'])}]({r['hf_url']})<br>{credits} | "
            f"[{md(r['license'])}]({r['license_url']}) | [Source]({r['source_url']}) · [Record]({record}) |"
        )
    lines.append(
        """
## Scope and layout

- `academic/<year>/<slug>.pdf` contains scholarly papers.
- `policy/<region>/<year>/<slug>.pdf` contains public policy documents.

The catalog includes only reviewed public-sector texts and academic works with redistribution rights. A file may appear here briefly before text extraction and indexing finish. To check downloaded bytes, compute SHA-256 and compare it with `sha256` in the [index]("""
        + index
        + """).

## Reuse and attribution

There is no blanket license for the collection. Check each publication and any exceptions for third-party figures, photographs or trademarks. Names, seals and logos do not imply endorsement. Cite the authors, publication and source of the individual document you use.

- PLOS articles retain copyright with the named authors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The files here are unchanged. The GitHub text has been reformatted and the project wrote the Vietnamese summaries.
- The Vietnamese administrative decision is an official text under Article 15(2) of the [Law on Intellectual Property](https://www.wipo.int/wipolex/en/legislation/details/12011). The signed PDF is authoritative.
- [NIST Technical Series](https://www.nist.gov/open/license) terms cover reprinting and derivative works. U.S. government-authored works in this series are not subject to U.S. copyright. Foreign rights are reserved subject to the stated worldwide reuse grant.
"""
    )
    for r in docs:
        if r["source"] == "nist":
            lines.append(
                f"{md(r['authors_or_agency'][0])} ({r['year']}). [{md(r['title'])}]({r['source_url']}). "
                f"National Institute of Standards and Technology. DOI {r['doi']}. Accessed {r['retrieved_at'][:10]}. {r['attribution']}"
            )
    lines.extend(
        [
            "",
            f"Report incorrect metadata or rights concerns through [GitHub Issues]({GH_BASE}/issues).",
            END,
            "",
        ]
    )
    return "\n".join(lines)


def read_public(revision: str) -> str:
    url = HF_BASE + "/raw/" + revision + "/README.md"
    r = requests.get(url, timeout=TIMEOUT)
    r.raise_for_status()
    return r.content.decode("utf-8")


def sync_card(api: HfApi) -> bool:
    desired = render(load_jsonl(INDEX))
    head = retry(lambda: api.dataset_info(HF_REPO).sha)
    current = retry(lambda: read_public(head))
    if desired == current:
        return False
    require(
        START in current and END in current,
        "Unexpected dataset card, review before updating",
    )
    commit = api.upload_file(
        path_or_fileobj=desired.encode("utf-8"),
        path_in_repo="README.md",
        repo_id=HF_REPO,
        repo_type="dataset",
        revision="main",
        parent_commit=head,
        commit_message="docs: refresh catalog totals, credits and links",
    )
    require(
        retry(lambda: read_public(commit.oid)) == desired,
        "HF dataset card verification failed",
    )
    print("Dataset card updated", commit.oid)
    return True


if __name__ == "__main__":
    print("Card changed:", sync_card(HfApi()))
