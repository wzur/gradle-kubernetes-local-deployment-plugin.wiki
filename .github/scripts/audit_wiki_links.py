#!/usr/bin/env python3
"""Audit external links in a wiki Markdown file.

Usage:
    python3 .github/scripts/audit_wiki_links.py Home.md
"""

from __future__ import annotations

import argparse
import re
import ssl
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL_RE = re.compile(r"https?://[^\s)><\]\"'`]+")


class TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.capture = False
        self.titles: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "title":
            self.capture = True

    def handle_data(self, data):
        if self.capture:
            self.titles.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "title":
            self.capture = False


def strip_code_blocks(markdown: str) -> str:
    cleaned = re.sub(r"```.*?```", "\n", markdown, flags=re.S)
    cleaned = re.sub(r"~~~.*?~~~", "\n", cleaned, flags=re.S)
    cleaned = re.sub(r"(?m)^(?: {4}|\t).*$", "", cleaned)
    cleaned = re.sub(r"`[^`\n]*`", "", cleaned)
    return cleaned


def extract_urls(markdown: str) -> list[str]:
    markdown = strip_code_blocks(markdown)
    urls = []
    seen = set()
    for match in URL_RE.finditer(markdown):
        url = match.group(0).rstrip(".,;:)]}")
        if url and url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def fetch_url_details(url: str) -> tuple[int | None, str | None, str | None, str | None]:
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urlopen(request, timeout=20, context=context) as response:
            final_url = response.geturl()
            status = getattr(response, "status", None) or response.code
            content_type = response.headers.get_content_type()
            title = None
            if "text/html" in content_type:
                body = response.read(200000)
                text = body.decode("utf-8", errors="replace")
                parser = TitleParser()
                parser.feed(text)
                title = " ".join(parser.titles).strip() or None
            return status, final_url, title, None
    except HTTPError as exc:
        final_url = exc.geturl() or url
        return exc.code, final_url, None, str(exc)
    except URLError as exc:
        return None, url, None, str(exc)
    except Exception as exc:  # pragma: no cover - defensive fallback
        return None, url, None, f"{type(exc).__name__}: {exc}"


def audit_page(path: str) -> list[tuple[str, str, str, str]]:
    markdown = Path(path).read_text(encoding="utf-8")
    urls = extract_urls(markdown)
    findings: list[tuple[str, str, str, str]] = []

    for url in urls:
        status, final_url, title, error = fetch_url_details(url)
        if status is None:
            findings.append((url, "error", "broken", error or "URL could not be fetched."))
            continue
        if status != 200:
            findings.append((url, f"{status}", "broken", f"Expected HTTP 200, got {status}."))
            continue
        findings.append((url, f"{status} -> {final_url}", "ok", title or "Page reachable and returned HTTP 200."))

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit external links in a wiki page.")
    parser.add_argument("page", nargs="?", default="Home.md", help="Path to the wiki Markdown page to audit.")
    args = parser.parse_args()

    page = Path(args.page)
    if not page.exists():
        print(f"File not found: {page}")
        return 1

    findings = audit_page(str(page))
    if not findings:
        print(f"No external URLs found in {page}.")
        return 0

    print(f"Auditing {page}")
    print("- URL")
    print("- Status/result")
    print("- Problem type")
    print("- Brief explanation")
    print()

    problems = [item for item in findings if item[2] != "ok"]
    if not problems:
        print("No issues found.")
        return 0

    for url, result, problem_type, explanation in problems:
        print(f"- {url}")
        print(f"  Status/result: {result}")
        print(f"  Problem type: {problem_type}")
        print(f"  Brief explanation: {explanation}")
        print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
