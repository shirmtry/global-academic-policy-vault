"""Discover PLOS research metadata or audit the publisher pages of reviewed records."""

from __future__ import annotations

import argparse
import re
import sys
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from common import (
    INDEX,
    dump,
    duplicate,
    get_sources,
    load_jsonl,
    normalized_doi,
    require,
    validate_url,
)
from fetch_and_sync_hf import Blocked, TIMEOUT, USER_AGENT, retry


def publisher_page(url: str, src: dict) -> BeautifulSoup:
    validate_url(url, [urlsplit(src["home"]).hostname])
    with requests.get(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "text/html"},
        timeout=TIMEOUT,
        stream=True,
        allow_redirects=False,
    ) as r:
        r.raise_for_status()
        require(
            r.status_code == 200
            and "html" in r.headers.get("Content-Type", "").lower(),
            "Publisher metadata page missing or redirected",
        )
        html = bytearray()
        for block in r.iter_content(65536):
            html.extend(block)
            require(
                len(html) < 15 * 1024 * 1024, "Publisher HTML is unexpectedly large"
            )
        page = BeautifulSoup(bytes(html), "html.parser")
    title = page.title.get_text(strip=True).lower() if page.title else ""
    if any(
        word in title
        for word in (
            "captcha",
            "just a moment",
            "access denied",
            "verify you are human",
        )
    ):
        raise Blocked("Publisher requires user verification")
    return page


def check_publisher(doc: dict, src: dict):
    """Re-check actual publisher links and attribution before fetching an original."""
    validate_url(doc["pdf_url"], src["hosts"])
    page = retry(lambda: publisher_page(doc["source_url"], src))
    links = {a["href"] for a in page.select("a[href]")}

    def meta(field):
        return [
            x["content"].strip()
            for x in page.select(f'meta[name="citation_{field}"][content]')
        ]

    if src["id"] == "gov-vn":
        require(doc["pdf_url"] in links, "Signed attachment no longer listed")
        fields = [tr.get_text(" ", strip=True) for tr in page.select("tr")]
        require(
            any(
                s.startswith("Ngày ban hành ") and s.endswith(str(doc["year"]))
                for s in fields
            ),
            "Government issue date mismatch",
        )
        require(
            any(s == "Cơ quan ban hành " + doc["authors_or_agency"][0] for s in fields),
            "Government agency mismatch",
        )
        require(
            any(
                s.startswith("Trích yếu ")
                and s[10:].strip().casefold() in doc["title"].casefold()
                for s in fields
            ),
            "Government decision title mismatch",
        )
        return
    require(doc["title"] in meta("title"), "Publisher title mismatch")
    require(
        set(meta("author")) <= set(doc["authors_or_agency"]) and meta("author"),
        "Publisher credits mismatch",
    )
    if src["id"] == "plos":
        require(meta("doi") == [doc["doi"]], "PLOS DOI mismatch")
        require(meta("pdf_url") == [doc["pdf_url"]], "PLOS PDF link mismatch")
        require(any(str(doc["year"]) in s for s in meta("date")), "PLOS year mismatch")
        require(
            any(
                a["href"].replace("http://", "https://") == src["license_url"]
                and "Copyright" in a.parent.get_text()
                for a in page.select("a[href]")
            ),
            "CC BY 4.0 copyright statement not found",
        )
        require(
            not any("retract" in t.casefold() for t in meta("article_type")),
            "Retracted work requires review",
        )
    elif src["id"] == "nist":
        require(doc["pdf_url"] in links, "NIST download link mismatch")
        require(
            any(
                normalized_doi(s) == normalized_doi(doc["doi"]) for s in meta("pdf_url")
            ),
            "NIST DOI mismatch",
        )
        require(
            any(s.startswith(str(doc["year"])) for s in meta("publication_date")),
            "NIST publication year mismatch",
        )
    else:
        raise ValueError("Add a publisher check for this registry entry")


def search_plos(phrase: str, limit: int) -> list[dict]:
    """Find review candidates, never approve a license or fetch a PDF automatically."""
    terms = " ".join(re.findall(r"\w+", phrase, flags=re.UNICODE))
    require(
        1 <= len(terms) <= 180 and 1 <= limit <= 20,
        "Enter a short search phrase and a limit from 1 to 20",
    )
    params = {
        "q": f'(title:"{terms}" OR abstract:"{terms}")',
        "fq": [
            "doc_type:full",
            'article_type:"Research Article"',
            'journal:("PLOS ONE" OR "PLOS Climate")',
        ],
        "sort": "publication_date desc",
        "fl": "id,title_display,author_display,journal,publication_date,copyright",
        "wt": "json",
        "rows": min(50, limit * 2),
    }

    def request():
        resp = requests.get(
            get_sources()["plos"]["api"],
            params=params,
            timeout=TIMEOUT,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        resp.raise_for_status()
        return resp.json()["response"]["docs"]

    rows = load_jsonl(INDEX)
    yields = []
    for d in retry(request):
        doi = d["id"]
        if not re.fullmatch(r"10\.1371/journal\.(?:pone|pclm)\.\d+", doi):
            continue
        if "Creative Commons Attribution License" not in d.get("copyright", ""):
            continue
        journal = "plosone" if ".pone." in doi else "climate"
        url = "https://journals.plos.org/" + journal + "/article"
        item = {
            "id": "plos-" + doi.split("journal.")[1].replace(".", "-"),
            "source": "plos",
            "type": "academic",
            "language": "en",
            "title": d["title_display"],
            "authors_or_agency": d["author_display"],
            "year": int(d["publication_date"][:4]),
            "doi": doi,
            "source_url": url + "?id=" + doi,
            "pdf_url": url + "/file?id=" + doi + "&type=printable",
            "redistribution_reviewed": False,
        }
        if duplicate(item, rows):
            continue
        yields.append(item)
        rows.append({**item, "status": "done"})
        if len(yields) >= limit:
            break
    return yields


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument(
        "--audit",
        action="store_true",
        help="Check publishers for the completed catalog",
    )
    action.add_argument(
        "--search", metavar="PHRASE", help="Find PLOS metadata for later review"
    )
    cli.add_argument("--limit", type=int, default=10)
    args = cli.parse_args()
    if args.audit:
        sources = get_sources()
        for row in load_jsonl(INDEX):
            if row["status"] == "done":
                check_publisher(row, sources[row["source"]])
                print("Publisher verified:", row["id"], flush=True)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(dump(search_plos(args.search, args.limit)), end="")
