#!/usr/bin/env python3
"""Combine GitHub's contribution calendar with the existing profile view count."""

import json
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
from xml.etree import ElementTree

SNAPSHOT = Path(__file__).with_name("telemetry_snapshot.json")
COUNTER = "https://visitor-badge.laobi.icu/badge?page_id=hyzenciaga&left_text=views"
READ_ONLY = COUNTER + "&query_only=true"


def parse_views(svg: bytes) -> int:
    # The badge draws each label twice, once for its shadow.
    texts = {(node.text or "").strip() for node in ElementTree.fromstring(svg).iterfind(".//{*}text")}
    numbers = [int(text) for text in texts if text.isdecimal()]
    if "views" not in texts or len(numbers) != 1:
        raise ValueError("Unexpected profile counter response")
    return numbers[0]


def main() -> None:
    calendar = json.load(sys.stdin)
    previous = json.loads(SNAPSHOT.read_text(encoding="utf-8"))["views"]
    try:
        with urlopen(READ_ONLY, timeout=15) as response:
            views = parse_views(response.read(65536))
        if views < previous:
            raise ValueError("Profile counter went backwards")
    except (URLError, OSError, ElementTree.ParseError, ValueError) as exc:
        print(f"::warning::Keeping the last view count ({previous}): {exc}", file=sys.stderr)
        views = previous
    calendar["views"] = views
    SNAPSHOT.write_text(json.dumps(calendar, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
