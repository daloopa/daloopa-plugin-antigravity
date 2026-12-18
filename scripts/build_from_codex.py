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
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "skills"
KEEP = {"setup"}
BODY_LIMIT_BYTES = 24_000  # Antigravity loads only the first 24,000 bytes of a SKILL.md
BODY_TARGET_BYTES = 22_000  # leave headroom so small upstream edits do not overflow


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
        text = split_oversize(text, refs)
        (dest / "SKILL.md").write_text(text)

        for ref in refs.rglob("*.md"):
            body = ref.read_text()
            fixed = re.sub(r"\.\./\.\./([a-z-]+\.(?:md|html))", r"\1", body)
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

    print(f"Built {built} skills into {OUT}")


if __name__ == "__main__":
    main()
