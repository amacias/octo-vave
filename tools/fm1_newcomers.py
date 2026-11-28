#!/usr/bin/env python3
"""Draft a catalogue issue for each top-10 firmware that has no catalog entry yet.

A project can climb into the top 10 (it gets a card) without anyone writing its catalog entry:
the card is then built from GitHub metadata ("not curated yet"), and its validations can't go
into firmware/validated.json, which only takes catalogued firmware. The nightly workflow
(.github/workflows/watch-releases.yml) runs this after publishing the homepage ranking, so the
maintainer gets an issue with a draft entry to finish, instead of finding out later.

It never edits catalog.json itself: the tagline, card art, install method and above all whether
the firmware can go back to stock need a person to read the project's docs.

Input: the ranking the homepage publishes (docs/data/firmware.json) and the catalogue issues
already filed (--existing, the JSON of `gh issue list --label catalogue --state all --json body`).
Each issue carries a marker with the repository, so a project gets one issue, ever: closing it
(done or not wanted) keeps it from coming back. Output: for each new one, <n>-<id>.title and
<n>-<id>.md in --out, which the workflow files with `gh issue create`. Standard library only.

    python tools/fm1_newcomers.py --existing issues.json --out drafts/     # what the workflow runs
    python tools/fm1_newcomers.py --dry-run                                # print the drafts
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server  # noqa: E402  (TOP_CARDS: the ranks that get a card)

SNAPSHOT = ROOT / "docs" / "data" / "firmware.json"
CATALOG = ROOT / "firmware" / "catalog.json"
MARKER = "<!-- catalogue-newcomer: {} -->"
MARKER_RE = re.compile(r"<!-- catalogue-newcomer: ([\w.-]+/[\w.-]+) -->")


def newcomers(snapshot, catalog):
    """Top-10 projects with no catalog entry (by repository, the way the server matches them)."""
    repos = {f.get("source", {}).get("repo", "").lower() for f in catalog["firmware"]}
    ids = {f["id"] for f in catalog["firmware"]}
    return [p for p in snapshot.get("ranked", [])[:server.TOP_CARDS]
            if p.get("repo") and p["repo"].lower() not in repos and p.get("id") not in ids]


def filed(existing):
    """Repositories that already have a catalogue issue, open or closed."""
    return {m.lower() for issue in existing for m in MARKER_RE.findall(issue.get("body") or "")}


def summary(p):
    """GitHub's description (cut off with … when long), then the licence, the way catalog summaries end."""
    desc = (p.get("desc") or "TODO: a sentence or two from the README").strip()
    if not desc.endswith((".", "…", "!", "?")):
        desc += "."
    return desc + (f" {p['license']}." if p.get("license") else "")


def draft_entry(p):
    """A catalog entry with what GitHub tells; every TODO needs the project's docs."""
    owner = p["repo"].split("/")[0]
    return {
        "id": p["id"],
        "name": p.get("name") or p["id"],
        "author": owner,
        "kind": "community",
        "tagline": "TODO: one line, what it is",
        "tags": ["TODO", "TODO", "TODO"],
        "art": {"hue": 0, "image": f"img/fw/{p['id']}.png", "credit": "TODO: URL of the screen image"},
        "links": {"install": "TODO: the project's installer page, or remove", "repo": p.get("url") or f"https://github.com/{p['repo']}"},
        "summary": summary(p),
        "install": "TODO: how it installs (web installer, Python tool, M-UPGRADE)",
        "source": {"type": "github", "repo": p["repo"], "assetPatterns": ["\\.fwsc$"]},
        "traits": {
            "source": "open",
            "revert": None,
            "revertNote": "TODO: can its tools put stock back? Octo-Vave's Stock Install always can",
            "requires_stock_version": None,
            "requires_stock_note": "TODO: does it need a stock version first?",
            "install_method": ["TODO: web, python, m-upgrade"],
        },
    }


def issue(p):
    latest = p.get("latest") or {}
    title = f"Catalogue: {p.get('name') or p['id']} entered the top 10 (#{p.get('rank', '?')})"
    stats = " · ".join(x for x in (
        f"★ {p['stars']}" if p.get("stars") is not None else "",
        f"{p['downloads']} downloads" if p.get("downloads") is not None else "",
        f"latest {latest['version']} ({latest.get('date', '')})" if latest.get("version") else "",
        p.get("license") or "no license") if x)
    body = "\n".join([
        MARKER.format(p["repo"]),
        f"**[{p['repo']}]({p.get('url') or 'https://github.com/' + p['repo']})** is #{p.get('rank', '?')} on the leaderboard "
        "and has no entry in `firmware/catalog.json`. Its card is built from GitHub metadata (\"not curated yet\"), "
        "and validations of it can't go into `firmware/validated.json` until it has one.",
        "",
        stats,
        "",
        "### Draft entry",
        "Filled in from GitHub; every `TODO` needs the project's own docs.",
        "",
        "~~~json",
        json.dumps(draft_entry(p), indent=2, ensure_ascii=False),
        "~~~",
        "",
        "### To add it",
        "- [ ] Tagline, three tags, summary and install line from the project's README or site",
        "- [ ] Firmware files: `assetPatterns` picks the FM-1 `.fwsc` (builds for M-VAVE's other keyboards are left out on their own)",
        "- [ ] Return to stock (`revert`, `revertNote`) and any stock version it needs, read from its docs",
        f"- [ ] Card art: a 480×480 screen in `web/img/fw/{p['id']}.png`, its source URL in `art.credit`, and a `hue`",
        "- [ ] Append the entry to `firmware/catalog.json` and the id to the Firmware options in "
        "`.github/ISSUE_TEMPLATE/validation-report.yml` (before `other`)",
        "- [ ] `python tools/fm1_validate.py check` passes",
        "",
        "Not wanted in the catalogue? Close this issue: it won't be filed again.",
    ])
    return title, body + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--existing", type=Path, help="JSON list of catalogue issues (gh issue list --json body)")
    ap.add_argument("--out", type=Path, help="folder for the drafts (<n>-<id>.title / .md)")
    ap.add_argument("--dry-run", action="store_true", help="print the drafts instead of writing them")
    args = ap.parse_args()
    sys.stdout.reconfigure(errors="replace")  # a cp1252 console can't print every character
    if not args.dry_run and not args.out:
        ap.error("--out is required unless --dry-run")
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    existing = json.loads(args.existing.read_text(encoding="utf-8")) if args.existing else []
    done = filed(existing)
    todo = [p for p in newcomers(snapshot, catalog) if p["repo"].lower() not in done]
    if not todo:
        print("No new top-10 firmware without a catalog entry.")
        return
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
    for n, p in enumerate(todo, 1):
        title, body = issue(p)
        print(f"new: {title}")
        if args.dry_run:
            print(body)
            continue
        stem = args.out / f"{n:02d}-{re.sub(r'[^a-z0-9-]', '-', p['id'].lower())}"
        stem.with_suffix(".title").write_text(title + "\n", encoding="utf-8")
        stem.with_suffix(".md").write_text(body, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
