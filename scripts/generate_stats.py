"""Builds assets/stats.svg for the profile README.

The card is a static file stored in this repo, so it never breaks like the
third-party stats widgets do. Run it by hand to refresh the numbers:

    python scripts/generate_stats.py

It needs the GitHub CLI (`gh`) logged in as the profile owner, because the
contribution count includes private work (counts only, no repo names).
"""
import json
import subprocess
from datetime import date

USER = "DevmanushRaky"

QUERY = """
{ user(login: "%s") {
    createdAt
    followers { totalCount }
    contributionsCollection { contributionCalendar { totalContributions } }
} }
""" % USER


def gh_graphql(query):
    out = subprocess.run(
        ["gh", "api", "graphql", "-f", "query=" + query],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(out)["data"]["user"]


def fmt(n):
    return f"{n:,}"


def build_svg(contributions, followers, since_year):
    updated = date.today().strftime("%b %Y")
    tiles = [
        (fmt(contributions), "contributions in the last 12 months"),
        (fmt(followers), "followers"),
        (str(since_year), "building on GitHub since"),
    ]
    w, h, gap, pad = 760, 150, 16, 20
    tw = (w - 2 * pad - 2 * gap) / 3
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub stats">',
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#6EE7B7"/><stop offset="0.5" stop-color="#3B82F6"/><stop offset="1" stop-color="#8B5CF6"/>'
        '</linearGradient></defs>',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="#0d1117" stroke="#30363d"/>',
    ]
    for i, (num, label) in enumerate(tiles):
        x = pad + i * (tw + gap)
        parts.append(f'<rect x="{x}" y="{pad}" width="{tw}" height="{h - 2*pad - 14}" rx="10" fill="#161b22" stroke="#30363d"/>')
        cx = x + tw / 2
        parts.append(f'<text x="{cx}" y="{pad + 50}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="38" font-weight="700" fill="url(#g)">{num}</text>')
        parts.append(f'<text x="{cx}" y="{pad + 78}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" fill="#8b949e">{label}</text>')
    parts.append(f'<text x="{w - pad}" y="{h - 8}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#6e7681">Updated {updated}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    u = gh_graphql(QUERY)
    svg = build_svg(
        u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        u["followers"]["totalCount"],
        int(u["createdAt"][:4]),
    )
    with open("assets/stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("assets/stats.svg written")
