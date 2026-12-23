"""Collect FAQ/help page text from official Chicago-area library websites.

Polite by design:
- checks robots.txt before fetching
- identifies itself with a User-Agent
- waits between requests
- stores short text extracts for local indexing, with source URLs

Usage:
    python src/collect.py
Output:
    data/pages.json
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
OUTPUT = ROOT / "data" / "pages.json"
USER_AGENT = "ChicagoLibraryFAQChatbot/0.1 (student research project)"
DELAY_SECONDS = 2
MAX_CHARS = 4000


def allowed_by_robots(url: str) -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    parser = RobotFileParser()
    try:
        parser.set_url(robots_url)
        parser.read()
        return parser.can_fetch(USER_AGENT, url)
    except Exception:
        return True


def extract_text(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    text = " ".join(soup.get_text(" ", strip=True).split())
    return title, text[:MAX_CHARS]


def main() -> None:
    with open(SOURCES, encoding="utf-8") as f:
        libraries = json.load(f)

    entries = []
    for lib in libraries:
        for url in lib["faq_urls"]:
            if not allowed_by_robots(url):
                print(f"SKIP robots.txt: {url}")
                continue
            try:
                response = requests.get(
                    url, headers={"User-Agent": USER_AGENT}, timeout=20
                )
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"FAIL {url}: {exc}")
                continue

            title, text = extract_text(response.text)
            if len(text) < 100:
                print(f"SKIP too little text: {url}")
                continue

            entries.append(
                {
                    "library": lib["library"],
                    "type": lib["type"],
                    "topic": "faq",
                    "question": title or f"{lib['library']} FAQ",
                    "answer": text,
                    "source_url": url,
                }
            )
            print(f"OK {lib['library']}: {url}")
            time.sleep(DELAY_SECONDS)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(entries)} pages to {OUTPUT}")


if __name__ == "__main__":
    main()
