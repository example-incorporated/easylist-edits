#!/usr/bin/env python3
"""Render filter lists and create an import index for GitHub Pages."""

import argparse
import html
from pathlib import Path
import subprocess
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parent.parent


def title_of(path):
    with path.open(encoding="utf-8") as source:
        header = source.readline().strip()
        if not header.startswith("[Adblock Plus "):
            raise ValueError(f"{path} does not have an Adblock Plus header")
        for line in source:
            if line.startswith("! Title:"):
                return line.partition(":")[2].strip()
    raise ValueError(f"{path} does not have a title")


def build(site, base_url):
    if not base_url.startswith("https://"):
        raise ValueError("The Pages base URL must be an HTTPS URL")
    output = site / "easylist"
    output.mkdir(parents=True, exist_ok=True)
    entries = []

    for template in sorted(ROOT.glob("*.template")):
        destination = output / f"{template.stem}.txt"
        subprocess.run(
            ["flrender", "-i", f"easylist={ROOT}", str(template), str(destination)],
            check=True,
        )
        entries.append((title_of(destination), destination.relative_to(site)))

    for source in sorted((site / "custom-lists").glob("*.txt")):
        entries.append((title_of(source), source.relative_to(site)))

    rows = []
    for title, path in entries:
        url = f"{base_url.rstrip('/')}/{path.as_posix()}"
        subscribe = "abp:subscribe?" + urlencode({"location": url, "title": title})
        rows.append(
            f'<li>{html.escape(title)} ({html.escape(path.name)}): '
            f'<a href="{html.escape(url, quote=True)}">list URL</a> '
            f'<a href="{html.escape(subscribe, quote=True)}">subscribe</a></li>'
        )

    (site / "index.html").write_text(
        "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Filter lists</title></head><body><h1>Filter lists</h1>"
        "<p>Use a list URL to import the plain-text filter list, or use "
        "Subscribe with a compatible extension.</p><ul>\n"
        + "\n".join(rows)
        + "\n</ul></body></html>\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("base_url")
    args = parser.parse_args()
    build(args.site, args.base_url)
