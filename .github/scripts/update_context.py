#!/usr/bin/env python3
"""
Scans Media, Docs, Internal-Tools, Urls-And-Endpoints
and keeps the corresponding Context/*.json files + root README.md up to date.
"""

from __future__ import annotations
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(".")
SOURCE_FOLDERS = {
    "Media": "Context/Media/Media.json",
    "Docs": "Context/Docs/Docs.json",
    "Internal-Tools": "Context/Internal-Tools/Internal-Tools.json",
    "Urls-And-Endpoints": "Context/Urls-And-Endpoints/Urls-And-Endpoints.json",
}

DESC_PATTERN = re.compile(
    r"\{Context-Desc\}\s*(.*?)\s*\{/Context-Desc\}",
    re.DOTALL | re.IGNORECASE,
)

def extract_description(file_path: Path) -> str | None:
    """Return description from {Context-Desc}...{/Context-Desc} or None."""
    if file_path.suffix.lower() not in {".md", ".markdown", ".txt", ".json", ".yml", ".yaml"}:
        return None
    try:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return None
    match = DESC_PATTERN.search(text)
    if match:
        return " ".join(match.group(1).strip().split())  # normalize whitespace
    return None


def scan_folder(folder: str) -> list[dict]:
    entries = []
    base = ROOT / folder
    if not base.exists():
        return entries

    for path in sorted(base.rglob("*")):
        if path.is_file() and not path.name.startswith("."):
            rel = path.as_posix()
            entries.append({
                "path": rel,
                "filename": path.name,
                "description": extract_description(path),
            })
    return entries


def write_json(target: str, files: list[dict]):
    target_path = ROOT / target
    target_path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": files,
    }
    target_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"✓ Updated {target} ({len(files)} files)")


def update_root_readme(all_data: dict[str, list[dict]]):
    """Rewrite the main README with a clean index of everything."""
    lines = [
        "# Mistral-Workspace",
        "",
        "Workspace for Mistral / Apex Multi-Tool.",
        "",
        "## Context Indexes (auto-updated)",
        "",
    ]

    for folder, files in all_data.items():
        lines.append(f"### {folder}")
        lines.append("")
        if not files:
            lines.append("_No files yet._")
        else:
            for f in files:
                desc = f["description"] or "*(no description)*"
                lines.append(f"- [`{f['path']}`]({f['path']}) — {desc}")
        lines.append("")

    lines += [
        "---",
        "",
        "Context files live under `Context/{Folder}/`.",
        "Add a description to any markdown file with:",
        "",
        "```markdown",
        "{Context-Desc}",
        "Your short description here.",
        "{/Context-Desc}",
        "```",
        "",
    ]

    (ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print("✓ Updated root README.md")


def main():
    # Ensure source folders exist
    for folder in SOURCE_FOLDERS:
        (ROOT / folder).mkdir(exist_ok=True)
        # Create a tiny placeholder if completely empty (optional)
        readme = ROOT / folder / "Readme.md"
        if not any((ROOT / folder).iterdir()):
            readme.write_text(f"// Place files for {folder} here\n", encoding="utf-8")

    all_data = {}
    for folder, json_path in SOURCE_FOLDERS.items():
        files = scan_folder(folder)
        write_json(json_path, files)
        all_data[folder] = files

    update_root_readme(all_data)
    print("Done.")


if __name__ == "__main__":
    main()
