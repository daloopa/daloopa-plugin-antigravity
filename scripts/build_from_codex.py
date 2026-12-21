#!/usr/bin/env python3
"""Build the Antigravity skills from a checkout of daloopa-plugin-codex.

Usage: python3 scripts/build_from_codex.py ../daloopa-plugin-codex

The Codex skills are the right base: they carry no `argument-hint` or
`$ARGUMENTS` (Antigravity does not substitute them) and they generate files
directly rather than through Claude artifacts.

Antigravity documents skill resources as paths relative to the skill folder,
so each skill gets its own copy of the shared reference files it cites, under
`references/`, and its `../name` references are rewritten to match.

`skills/setup/` is maintained in this repo and is never overwritten.

Three more things are applied on every build, so a rebuild keeps them:
- `scripts/descriptions.json` supplies each skill's frontmatter description,
  with its "Use when" and "Don't use for" boundaries.
- `TEXT_FIXES` rewords passages for Antigravity (see the comments there).
- Sibling skills are cited by name, never by a `../` path, and a reference
  file that lives in another skill's folder is copied into this one.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "skills"
KEEP = {"setup"}
BODY_LIMIT_BYTES = 24_000  # Antigravity loads only the first 24,000 bytes of a SKILL.md
BODY_TARGET_BYTES = 22_000  # leave headroom so small upstream edits do not overflow
DESCRIPTIONS = json.loads((Path(__file__).with_name("descriptions.json")).read_text())
DESCRIPTION_LIMIT = 1024

# (old, new) pairs applied to every SKILL.md and reference file. The build
# lists any pair that matched nothing, so an upstream rewording is noticed.
TEXT_FIXES = [
    # The plugin ships no `update` skill; refreshes go through the skills it has.
    ("The context is saved as JSON so `/update` can detect and diff a new quarter",
     "The context is saved as JSON so a later `/research-note` run can detect and diff a new quarter"),
    ("| For `/update` |", "| For a later refresh |"),
    ("| Existing coverage that a new quarter has made stale | `/update` |",
     "| Existing coverage that a new quarter has made stale | `/knowledge-base {TICKER} refresh`, "
     "or re-run `/research-note` |"),
    # This plugin declares one MCP server.
    ("verify that the Daloopa MCP servers are enabled", "verify that the Daloopa MCP server is enabled"),
    # The PDF renderer is a script in Daloopa's project repo, not in the plugin.
    ("The renderer runs Chrome with its sandbox disabled, so the page must load nothing from the network.",
     "The deck must open and print correctly offline, so the page loads nothing from the network."),
    ("3. Render: `python infra/deck_renderer.py --input reports/{TICKER}_deck.html "
     "--output reports/{TICKER}_deck.pdf`. Confirm the PDF exists and its page count equals the slide count. "
     "If rendering fails or times out, report the error; the HTML remains usable in a browser.",
     "3. Deliver: the HTML file is the standalone output, and the user can print it to PDF from a browser. "
     "Only if `infra/deck_renderer.py` exists (project repo only), also render "
     "`python infra/deck_renderer.py --input reports/{TICKER}_deck.html --output reports/{TICKER}_deck.pdf` "
     "and confirm the PDF's page count equals the slide count. If the script is absent or rendering fails, "
     "say so and deliver the HTML."),
]


def cite_siblings(text: str, skill: Path, refs: Path, skills: set[str]) -> str:
    """Replace `../sibling/...` paths, which Antigravity cannot resolve."""
    def ref_file(m: re.Match) -> str:
        source = skill.parent / m.group(1) / "references" / m.group(2)
        if not source.is_file():
            sys.exit(f"{skill.name}: cites {m.group(0)}, which does not exist")
        shutil.copyfile(source, refs / m.group(2))
        return f"references/{m.group(2)}"

    def skill_file(m: re.Match) -> str:
        if m.group(1) not in skills:
            sys.exit(f"{skill.name}: cites unknown skill {m.group(1)}")
        return f"the `{m.group(1)}` skill"

    text = re.sub(r"\.\./([a-z0-9-]+)/references/([\w.-]+)", ref_file, text)
    text = re.sub(r"`\.\./([a-z0-9-]+)/SKILL\.md`", skill_file, text)
    if re.search(r"\.\./[a-z0-9-]+/", text):
        sys.exit(f"{skill.name}/SKILL.md still has a ../ path into another skill")
    return text


def set_description(text: str, name: str) -> str:
    desc = DESCRIPTIONS.get(name)
    if desc is None:
        sys.exit(f"{name}: add a description to scripts/descriptions.json")
    if len(desc) > DESCRIPTION_LIMIT or "Use when" not in desc or "Don't use for" not in desc:
        sys.exit(f"{name}: description needs 'Use when' and \"Don't use for\" within {DESCRIPTION_LIMIT} characters")
    out, n = re.subn(r"(?m)^description:.*$", lambda _: "description: " + json.dumps(desc, ensure_ascii=False),
                     text, count=1)
    if n != 1:
        sys.exit(f"{name}: no description line in frontmatter")
    return out


def closure(text: str, shared: dict[str, str]) -> set[str]:
    """Shared files a text cites, plus the shared files those cite."""
    need: set[str] = set()
    todo = [text]
    while todo:
        cur = todo.pop()
        for name, body in shared.items():
            if name not in need and name in cur:
                need.add(name)
                todo.append(body)
    return need


def split_oversize(text: str, refs: Path) -> str:
    """Move the largest `## ` sections of an oversize skill into references/.

    Antigravity silently drops everything past the limit, so the section stays
    in the plugin as a file the skill is told to read at that step.
    """
    while len(text.encode()) > BODY_TARGET_BYTES:
        parts = re.split(r"(?m)^(?=## )", text)
        idx = max(range(1, len(parts)), key=lambda i: len(parts[i].encode()), default=None)
        if idx is None or "(moved to references/" in parts[idx]:
            break
        heading, _, body = parts[idx].partition("\n")
        slug = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
        (refs / f"{slug}.md").write_text(f"# {heading[3:].strip()}\n{body}")
        parts[idx] = (f"{heading}\n\nThe instructions for this step are in "
                      f"`references/{slug}.md` (moved to references/ for length). "
                      f"Read that file in full when you reach this step and follow it exactly.\n\n")
        text = "".join(parts)
    return text


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).resolve() / "skills"
    if not src.is_dir():
        sys.exit(f"No skills/ folder under {sys.argv[1]}")

    shared = {p.name: p.read_text() for p in sorted(src.iterdir())
              if p.is_file() and p.suffix in {".md", ".html"}}
    names = sorted(shared, key=len, reverse=True)

    for old in OUT.iterdir() if OUT.exists() else []:
        if old.is_dir() and old.name not in KEEP:
            shutil.rmtree(old)

    built = 0
    used: set[str] = set()
    skill_names = {p.name for p in src.iterdir() if (p / "SKILL.md").is_file()}
    for skill in sorted(p for p in src.iterdir() if (p / "SKILL.md").is_file()):
        if skill.name in KEEP:
            continue
        dest = OUT / skill.name
        refs = dest / "references"
        refs.mkdir(parents=True)
        if (skill / "references").is_dir():
            shutil.copytree(skill / "references", refs, dirs_exist_ok=True)

        text = (skill / "SKILL.md").read_text()
        own_refs = "".join(p.read_text() for p in refs.rglob("*") if p.is_file())
        for name in sorted(closure(text + own_refs, shared)):
            # Shared files cite each other by bare name, which stays correct
            # now that they sit side by side in references/.
            (refs / name).write_text(shared[name])

        for name in names:
            text = text.replace(f"../{name}", f"\0{name}")
            text = re.sub(rf"(?<![\w/\0-]){re.escape(name)}", f"\0{name}", text)
        text = text.replace("\0", "references/")
        text = cite_siblings(text, skill, refs, skill_names)
        text = set_description(text, skill.name)
        for old, new in TEXT_FIXES:
            if old in text:
                text = text.replace(old, new)
                used.add(old)
        text = split_oversize(text, refs)
        (dest / "SKILL.md").write_text(text)

        for ref in refs.rglob("*.md"):
            body = ref.read_text()
            fixed = re.sub(r"\.\./\.\./([a-z-]+\.(?:md|html))", r"\1", body)
            for old, new in TEXT_FIXES:
                if old in fixed:
                    fixed = fixed.replace(old, new)
                    used.add(old)
            if fixed != body:
                ref.write_text(fixed)

        front = re.match(r"---\n(.*?)\n---\n", text, re.S)
        declared = re.search(r"^name:\s*(.+)$", front.group(1), re.M) if front else None
        if not declared or declared.group(1).strip() != skill.name:
            sys.exit(f"{skill.name}: frontmatter name must match the folder name")
        if len(text.encode()) > BODY_LIMIT_BYTES:
            sys.exit(f"{skill.name}/SKILL.md is still {len(text.encode()):,} bytes "
                     f"after splitting (limit {BODY_LIMIT_BYTES:,})")
        built += 1

    stale = [old for old, _ in TEXT_FIXES if old not in used]
    if stale:
        # Fine once the same fix has landed upstream; then the entry can be deleted.
        print("TEXT_FIXES entries that matched nothing (already fixed upstream, or reworded):\n  "
              + "\n  ".join(stale))
    print(f"Built {built} skills into {OUT}")


if __name__ == "__main__":
    main()
