#!/usr/bin/env python3
"""Validate the repository shape for the paper-figure-pptx Codex skill."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}[a-z0-9]$")


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_simple_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        fail("SKILL.md must start with YAML frontmatter delimited by ---")

    end = text.find("\n---\n", 4)
    if end == -1:
        fail("SKILL.md frontmatter closing delimiter was not found")

    raw = text[4:end]
    body = text[end + len("\n---\n") :]
    data: dict[str, str] = {}

    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            fail(f"Unsupported frontmatter line: {line}")
        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        data[key] = value

    return data, body


def validate_skill(root: Path) -> None:
    skill_md = root / "SKILL.md"
    if not skill_md.is_file():
        fail("SKILL.md is missing")

    text = skill_md.read_text(encoding="utf-8")
    metadata, body = parse_simple_frontmatter(text)

    name = metadata.get("name", "")
    description = metadata.get("description", "")

    if not name:
        fail("frontmatter field 'name' is required")
    if not NAME_RE.match(name):
        fail("frontmatter field 'name' must be lowercase hyphen-case and under 64 characters")
    if not description:
        fail("frontmatter field 'description' is required")
    if len(description.split()) < 12:
        fail("frontmatter field 'description' should be descriptive enough to trigger the skill")
    if not body.strip():
        fail("SKILL.md body is empty")

    agents = root / "agents" / "openai.yaml"
    if agents.exists():
        agent_text = agents.read_text(encoding="utf-8")
        if "interface:" not in agent_text:
            fail("agents/openai.yaml exists but has no interface section")
        if "display_name:" not in agent_text:
            fail("agents/openai.yaml exists but has no display_name")
        if "short_description:" not in agent_text:
            fail("agents/openai.yaml exists but has no short_description")

    readme = root / "README.md"
    license_file = root / "LICENSE"
    if not readme.is_file():
        fail("README.md is missing")
    if not license_file.is_file():
        fail("LICENSE is missing")

    print("Skill repository validation passed.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    args = parser.parse_args()
    validate_skill(Path(args.root).resolve())


if __name__ == "__main__":
    main()

