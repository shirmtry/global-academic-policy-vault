"""Offline checks over the real catalog, including the published summaries."""

import json
import re
import sys
import unittest
from datetime import datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_pages import OUTPUT, PUBLIC, build, load_record  # noqa: E402
from common import (  # noqa: E402
    CATALOG,
    FAILURES,
    INDEX,
    ROOT,
    SUMMARY,
    data_base,
    duplicate,
    get_sources,
    load_jsonl,
    prepare,
)
from guard_git import check_index, git  # noqa: E402


class CatalogChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [r for r in load_jsonl(INDEX) if r["status"] == "done"]
        cls.summaries = json.loads(OUTPUT.read_text(encoding="utf-8"))
        cls.sources = get_sources()
        cls.docs = {}
        for path in sorted((CATALOG / "batches").glob("*.yml")):
            batch = yaml.safe_load(path.read_text(encoding="utf-8"))
            for doc in batch["documents"]:
                cls.docs.setdefault(doc["id"], doc)

    def test_real_files_and_metadata(self):
        expected = set()
        for r in self.rows:
            with self.subTest(doc=r["id"]):
                base = data_base(r)
                expected.update(base.with_suffix(ext) for ext in (".md", ".json"))
                doc = self.docs[r["id"]]
                meta = prepare(doc, self.sources[doc["source"]])
                for k, v in meta.items():
                    self.assertEqual(r[k], v, k)
                self.assertIsNotNone(datetime.fromisoformat(r["retrieved_at"]).tzinfo)
                record = json.loads(
                    base.with_suffix(".json").read_text(encoding="utf-8")
                )
                for key in SUMMARY:
                    self.assertEqual(record[key], doc[key])
                pages = record["extracted_sections"]
                self.assertEqual(
                    [p["page"] for p in pages if p["method"] == "ocr"], r["ocr_pages"]
                )
                for p in pages:
                    if "table" in p:
                        self.assertIn(
                            "\n".join("\t".join(c) for c in p["table"]), p["text"]
                        )
                self.assertGreater(sum(len(p["text"]) for p in pages), 300)
        actual = {p for p in (ROOT / "data").rglob("*") if p.suffix in (".md", ".json")}
        self.assertEqual(expected, actual)

    def test_summary_allowlist(self):
        self.assertEqual(build(check=True), len(self.rows))
        self.assertEqual(len(self.summaries), len(self.rows))
        self.assertEqual(
            [s["year"] for s in self.summaries],
            sorted((d["year"] for d in self.rows), reverse=True),
        )
        for d in self.summaries:
            self.assertEqual(set(d), set(PUBLIC) | {"details_url"})
            matching = next(row for row in self.rows if row["id"] == d["id"])
            self.assertEqual(d, load_record(matching))
            self.assertNotIn("extracted_sections", d)
        self.assertEqual(list((ROOT / "site").rglob("*.json")), [OUTPUT])

    def test_duplicates_by_id_doi_or_source(self):
        for row in self.rows:
            # Change one field at a time and independently check each actual key.
            keys = {"id": row["id"].upper(), "source_url": row["source_url"] + "#top"}
            if row["doi"]:
                keys["doi"] = "https://doi.org/" + row["doi"].upper()
            for key, value in keys.items():
                other = next(r for r in self.rows if r["id"] != row["id"])
                candidate = {**other, key: value}
                self.assertIs(duplicate(candidate, [row]), row)
                self.assertIsNone(duplicate(candidate, [{**row, "status": "failed"}]))
            self.assertIsNone(duplicate(row, [r for r in self.rows if r != row]))

    def test_source_registry_requires_redistribution_review(self):
        for d in self.docs.values():
            with self.subTest(doc=d["id"]):
                prepare(d, self.sources[d["source"]])
                with self.assertRaises(ValueError):
                    prepare(
                        {**d, "redistribution_reviewed": False},
                        self.sources[d["source"]],
                    )
                with self.assertRaises(ValueError):
                    prepare(
                        {
                            **d,
                            "pdf_url": d["source_url"].replace("https://", "http://"),
                        },
                        self.sources[d["source"]],
                    )

    def test_assets_and_git(self):
        check_index()
        site = ROOT / "site"
        for ref in re.findall(
            r'(?:href|src)="(assets/[^"]+)"',
            (site / "index.html").read_text(encoding="utf-8"),
        ):
            self.assertTrue((site / ref).is_file(), ref)
        for ref in re.findall(
            r"url\(([^)]+)\)", (site / "assets/fonts.css").read_text(encoding="utf-8")
        ):
            self.assertEqual((site / "assets" / ref).read_bytes()[:4], b"wOF2")
        for filename in [
            "sample.PdF",
            "tmp_pdfs/receipt.json",
            ".env",
            "scripts/__pycache__/data",
        ]:
            self.assertEqual(
                git("check-ignore", "--no-index", "--", filename).decode().strip(),
                filename,
            )

    def test_failure_log_redacted(self):
        for failure in load_jsonl(FAILURES):
            self.assertIn("at", failure)
            self.assertNotIn("https://", str(failure))
            self.assertIn(failure["id"], self.docs)
            if "resolved_commit" in failure:
                self.assertIn(failure["id"], {d["id"] for d in self.rows})


if __name__ == "__main__":
    unittest.main()
