"""Exercise the public site in a real browser against the checked-in summaries."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check_site(url: str, browser_path: str | None = None) -> None:
    expected = json.loads(
        (ROOT / "site/summaries/index.json").read_text(encoding="utf-8")
    )
    first_batch = {d["id"]: d for d in expected}
    assert expected, "The catalog has no documents to test"
    with sync_playwright() as api:
        browser = api.chromium.launch(headless=True, executable_path=browser_path)
        try:
            for width, height in [(1440, 1000), (390, 844), (320, 700)]:
                page = browser.new_page(
                    viewport={"width": width, "height": height},
                    color_scheme="light",
                    locale="vi-VN",
                    reduced_motion="reduce",
                )
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on(
                    "console",
                    lambda m: errors.append(m.text) if m.type == "error" else None,
                )
                page.on(
                    "response",
                    lambda r: errors.append(str(r.status) + " " + urlsplit(r.url).path)
                    if r.status >= 400
                    else None,
                )
                response = page.goto(url, wait_until="networkidle", timeout=45000)
                assert response.ok, response.status
                page.wait_for_selector("article")
                assert page.locator("#total").inner_text() == str(len(expected))
                assert page.locator("#count").inner_text() == str(len(expected))
                while page.locator("#more").is_visible():
                    page.locator("#more").click()
                articles = page.locator("article")
                assert articles.count() == len(expected)
                assert page.evaluate("document.body.scrollWidth <= innerWidth")
                for idx, d in enumerate(expected):
                    card = articles.nth(idx)
                    assert card.locator("h3").inner_text() == d["title_vi"]
                    assert card.locator("li").all_text_contents() == d["key_findings"]
                    assert card.locator(".recommend").count() == int(
                        d["type"] == "policy"
                    )
                    for cls, key in [
                        ("detail", "details_url"),
                        ("pdf", "hf_url"),
                        ("source", "source_url"),
                    ]:
                        link = card.locator("." + cls)
                        assert (
                            link.is_visible() and link.get_attribute("href") == d[key]
                        )
                        assert link.get_attribute(
                            "target"
                        ) == "_blank" and "noopener" in link.get_attribute("rel")
                if width >= 776:
                    page.locator("#listview").click()
                    assert page.locator("#cards.rows").count() == 1
                    page.locator("#gridview").click()
                    assert page.locator("#cards.rows").count() == 0
                page.locator("#order").select_option("old")
                assert int(articles.first.locator("time").inner_text()) == min(
                    d["year"] for d in expected
                )
                page.locator("#order").select_option("new")
                page.locator("#theme").click()
                assert page.locator("html").get_attribute("data-theme") == "dark"
                page.keyboard.press("/")
                assert page.evaluate("document.activeElement.id") == "q"
                for phrase, key in [
                    ("tri tue nhan tao", "vn-chien-luoc-ai-1671-qd-ttg"),
                    ("nang nong", "india-heat-action-plans"),
                    ("energy", "eu-clean-energy-sdg7"),
                    ("Elham Tabassi", "nist-ai-rmf-1-0"),
                    ("hoc truc tuyen", "vietnam-elearning-student-satisfaction"),
                ]:
                    if key in first_batch:
                        page.locator("#q").fill(phrase)
                        while (
                            page.locator("#more").is_visible()
                            and not page.locator("#title-" + key).count()
                        ):
                            page.locator("#more").click()
                        assert page.locator("#title-" + key).count() == 1, phrase
                page.locator("#q").fill("")
                for field, key in [
                    ("type", "type"),
                    ("region", "country_or_region"),
                    ("year", "year"),
                    ("topic", "topic_tags"),
                ]:
                    sample = expected[0][key]
                    value = sample[0] if isinstance(sample, list) else sample
                    page.locator("#" + field).select_option(str(value))
                    target = sum(
                        value in d[key] if isinstance(d[key], list) else value == d[key]
                        for d in expected
                    )
                    assert int(page.locator("#count").text_content()) == target
                    page.locator("#" + field).select_option("")
                for field, value in [
                    ("type", expected[0]["type"]),
                    ("year", str(expected[0]["year"])),
                    ("region", expected[0]["country_or_region"]),
                    ("topic", expected[0]["topic_tags"][0]),
                ]:
                    page.locator("#" + field).select_option(value)
                assert page.locator("#title-" + expected[0]["id"]).is_visible()
                assert all(
                    key + "=" in page.url for key in ["type", "year", "region", "topic"]
                )
                page.reload(wait_until="networkidle")
                assert page.locator("html").get_attribute("data-theme") == "dark"
                assert (
                    page.locator("#region").input_value()
                    == expected[0]["country_or_region"]
                )
                page.locator(".tools .reset").click()
                page.locator(".tags button").first.click()
                assert (
                    page.locator("#topic").input_value() == expected[0]["topic_tags"][0]
                )
                page.locator("#q").fill("zzz-no-document-zzz")
                assert page.locator("#empty").is_visible() and articles.count() == 0
                page.locator("#empty .reset").click()
                assert int(page.locator("#count").inner_text()) == len(expected)
                assert not errors, errors
                print(
                    f"{width}px OK: {len(expected)} summaries, search, four filters, reset, links, layout and theme"
                )
                page.close()
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--url", default="https://shirmtry.github.io/global-academic-policy-vault/"
    )
    parser.add_argument(
        "--browser", help="Path to an installed Chrome or Chromium executable"
    )
    args = parser.parse_args()
    check_site(args.url, args.browser)
