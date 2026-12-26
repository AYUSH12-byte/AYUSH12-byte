#!/usr/bin/env python3
"""Generate a compact SVG dashboard from public GitHub profile data."""

from collections import Counter
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

USERNAME = "AYUSH12-byte"
OUTPUT = Path("assets/github-status.svg")
API = "https://api.github.com"


def github_get(endpoint):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-profile-status-generator",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"{API}{endpoint}", headers=headers)
    with urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def svg_text(x, y, value, size=14, color="#c9d1d9", weight=400):
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
        f'font-weight="{weight}" font-family="Segoe UI, Arial, sans-serif">'
        f'{escape(str(value))}</text>'
    )


def main():
    user = github_get(f"/users/{USERNAME}")
    repos = []
    page = 1
    while True:
        batch = github_get(
            f"/users/{USERNAME}/repos?type=owner&per_page=100&page={page}"
        )
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    languages = Counter()
    stars = sum(repo.get("stargazers_count", 0) for repo in repos)
    for repo in repos:
        if not repo.get("fork"):
            try:
                languages.update(github_get(repo["languages_url"].replace(API, "")))
            except Exception as error:
                print(f"Skipping language data for {repo.get('name')}: {error}")

    total = sum(languages.values())
    top = languages.most_common(5)
    top_language = top[0][0] if top else "Not available"

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="310" viewBox="0 0 760 310" role="img" aria-labelledby="title desc">',
        '<title id="title">Ayush Chaudhari GitHub status</title>',
        '<desc id="desc">Automatically generated GitHub profile and programming language summary.</desc>',
        '<rect width="760" height="310" rx="18" fill="#0d1117"/>',
        '<rect x="1" y="1" width="758" height="308" rx="17" fill="none" stroke="#30363d"/>',
        svg_text(28, 42, "MR. AYUSH CHAUDHARI", 20, "#f0f6fc", 700),
        svg_text(28, 66, "PYTHON-POWERED GITHUB STATUS", 11, "#8b949e", 600),
        '<line x1="28" y1="84" x2="732" y2="84" stroke="#30363d"/>',
    ]

    metrics = [
        ("PUBLIC REPOS", user.get("public_repos", 0)),
        ("FOLLOWERS", user.get("followers", 0)),
        ("TOTAL STARS", stars),
        ("TOP LANGUAGE", top_language),
    ]
    positions = [28, 205, 382, 559]
    for (label, value), x in zip(metrics, positions):
        parts.append(svg_text(x, 112, label, 10, "#8b949e", 600))
        parts.append(svg_text(x, 142, value, 21, "#58a6ff", 700))

    parts.append(svg_text(28, 184, "MOST USED LANGUAGES", 11, "#c9d1d9", 700))
    bar_x, bar_y, bar_w, gap = 28, 198, 704, 10
    if total:
        palette = ["#3572A5", "#f1e05a", "#e34c26", "#563d7c", "#2b7489"]
        cursor = bar_x
        for index, (language, amount) in enumerate(top):
            width = max(3, bar_w * amount / total)
            parts.append(
                f'<rect x="{cursor:.1f}" y="{bar_y}" width="{max(0, width-gap/2):.1f}" '
                f'height="9" rx="4" fill="{palette[index % len(palette)]}"/>'
            )
            cursor += width
        labels = "   ·   ".join(
            f"{name} {amount / total:.0%}" for name, amount in top
        )
        parts.append(svg_text(28, 235, labels, 12, "#c9d1d9"))
    else:
        parts.append(svg_text(28, 222, "Language data will appear after the first successful refresh.", 12, "#8b949e"))

    parts.append('<line x1="28" y1="258" x2="732" y2="258" stroke="#30363d"/>')
    parts.append(svg_text(28, 283, "Updated automatically with Python + GitHub Actions", 11, "#8b949e"))
    parts.append(svg_text(732, 283, "github.com/AYUSH12-byte", 11, "#58a6ff"))
    parts.append("</svg>")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(parts), encoding="utf-8")
    print(f"Updated {OUTPUT}")


if __name__ == "__main__":
    main()
