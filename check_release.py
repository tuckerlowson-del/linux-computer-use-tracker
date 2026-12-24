#!/usr/bin/env python3
"""Check official OpenAI release pages for an affirmative Linux Computer Use announcement."""
import html
import json
import re
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

SOURCES = [
    "https://help.openai.com/en/articles/6825453-chatgpt-release-notes",
    "https://learn.chatgpt.com/docs/changelog",
]
OUTPUT = Path("status.json")


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        value = data.strip()
        if value:
            self.parts.append(value)


def get_text(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Linux-Computer-Use-Tracker/1.1"}
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        raw = response.read().decode("utf-8", errors="replace")
    parser = TextExtractor()
    parser.feed(raw)
    return re.sub(r"\s+", " ", html.unescape(" ".join(parser.parts)))


def find_announcement(text):
    # Require affirmative wording close to both product and platform terms.
    patterns = [
        r"computer use.{0,120}(?:linux).{0,100}(?:available|supported|rolling out|launched)",
        r"computer use.{0,120}(?:available|supported|rolling out|launched).{0,100}(?:linux)",
        r"linux.{0,120}computer use.{0,120}(?:available|supported|rolling out|launched)",
        r"linux.{0,120}(?:now supports|support for|adds|includes).{0,50}computer use",
    ]
    negative = re.compile(
        r"(?:not yet|not currently|isn't available|not available|doesn't support|not supported)",
        re.IGNORECASE,
    )
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            excerpt = text[max(0, match.start() - 120):min(len(text), match.end() + 120)]
            if not negative.search(excerpt):
                return excerpt
    return None


def extract_release_date(text):
    date_patterns = [
        r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2},?\s+\d{4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b",
    ]
    for pattern in date_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(0)
    return None


def main():
    result = {
        "announcement_found": False,
        "last_checked": datetime.now(timezone.utc).isoformat(),
        "source_url": SOURCES[0],
        "excerpt": "",
        "release_date": None,
        "error": None,
    }
    errors = []
    successful_checks = 0
    for url in SOURCES:
        try:
            page_text = get_text(url)
            successful_checks += 1
            excerpt = find_announcement(page_text)
            if excerpt:
                result.update({
                    "announcement_found": True,
                    "source_url": url,
                    "excerpt": excerpt[:650],\n                    "release_date": extract_release_date(excerpt),
                })
                break
        except Exception as exc:
            errors.append(f"{url}: {type(exc).__name__}: {exc}")
    if errors and not result["announcement_found"] and successful_checks == 0:
        result["error"] = " | ".join(errors)[:500]
    elif errors and not result["announcement_found"]:
        result["error"] = "One official source could not be checked; the other source returned no match."
    OUTPUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
