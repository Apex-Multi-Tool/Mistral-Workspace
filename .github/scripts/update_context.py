#!/usr/bin/env python3
"""
Scans Media, Docs, Internal-Tools, Urls-And-Endpoints, Project-Files + root CHANGELOG.md
(including nested folders) and keeps the corresponding Context/*.json files + root README.md up to date.

Adds last_modified timestamp for every file.
"""

from __future__ import annotations
import json
import re
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(".")

SOURCE_FOLDERS = {
    "Media": "Context/Media/Media.json",
    "Docs": "Context/Docs/Docs.json",
    "Internal-Tools": "Context/Internal-Tools/Internal-Tools.json",
    "Urls-And-Endpoints": "Context/Urls-And-Endpoints/Urls-And-Endpoints.json",
    "Project-Files": "Context/Project-Files/Project-Files.json",
}

# Special single-file sources (root level)
SPECIAL_FILES = {
    "CHANGELOG.md": "Context/Changelog/Changelog.json",
}

DESC_PATTERN = re.compile(
    r"\{Context-Desc\}\s*(.*?)\s*\{/Context-Desc\}",
    re.DOTALL | re.IGNORECASE,
)

def iso_mtime(path: Path) -> str:
    """Return file last modified time in UTC ISO format."""
    return subprocess.check_output(
        ["git", "log", "-1", "--format=%cI", "--", str(path)],
        text=True,
    ).strip()

def extract_description(file_path: Path) -> str | None:
    if file_path.suffix.lower() not in {".md", ".markdown", ".txt", ".json", ".yml", ".yaml"}:
        return None
    try:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return None
    match = DESC_PATTERN.search(text)
    if match:
        return " ".join(match.group(1).strip().split())
    return None

def scan_folder(folder: str) -> list[dict]:
    entries = []
    base = ROOT / folder
    if not base.exists():
        return entries

    for path in sorted(base.rglob("*")):
        if path.is_file() and not path.name.startswith("."):
            rel = path.as_posix()
            rel_inside = path.relative_to(base).as_posix()
            parent = str(Path(rel_inside).parent)
            if parent == ".":
                parent = ""

            entries.append({
                "path": rel,
                "filename": path.name,
                "subfolder": parent,               # e.g. "Workers", "Runners", "Workers/api"
                "description": extract_description(path),
                "last_modified": iso_mtime(path),  # ← universal timestamp
            })
    return entries

def scan_special_file(filename: str) -> list[dict]:
    path = ROOT / filename
    if not path.exists():
        return []
    return [{
        "path": filename,
        "filename": path.name,
        "subfolder": "",
        "description": extract_description(path),
        "last_modified": iso_mtime(path),
    }]

def write_json(target: str, files: list[dict]):
    target_path = ROOT / target
    target_path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),  # when this index was generated
        "files": files,
    }
    target_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    print(f"✓ Updated {target} ({len(files)} files)")

def update_root_readme(all_data: dict[str, list[dict]]):
    lines = [
        "# Mistral Github Workspace",
        "",
        "ApexMultiTools Project Workspace for Mistral",
        "",
        "## Context Indexes (auto-updated)",
        "",
        "Agents: find the latest project context data in [`Context/`](Context/).",
        "",
    ]

    for folder, files in all_data.items():
        lines.append(f"### {folder}")
        lines.append("")

        if not files:
            lines.append("_No files yet._")
            lines.append("")
            continue

        groups: dict[str, list] = defaultdict(list)
        for f in files:
            groups[f["subfolder"]].append(f)

        # Root files first
        if "" in groups:
            for f in groups[""]:
                desc = f["description"] or "*(no description)*"
                lines.append(f"- [`{f['filename']}`]({f['path']}) — {desc}")
            lines.append("")

        # Nested folders (Workers, Runners, etc.)
        for sub in sorted(k for k in groups if k):
            lines.append(f"#### `{sub}/`")
            lines.append("")
            for f in groups[sub]:
                desc = f["description"] or "*(no description)*"
                lines.append(f"- [`{f['filename']}`]({f['path']}) — {desc}")
            lines.append("")

    lines += [
        "---",
        "",
        "Context files live under `Context/{Folder}/`.",
        "",
        "Add a description to any markdown/text file with:",
        "",
        "```markdown",
        "{Context-Desc}",
        "Your short description here.",
        "{/Context-Desc}",
        "```",
        "",
    ]

    (ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print("✓ Updated root README.md (with nested grouping)")

# Folder READMEs that list their own documents between the two AUTO-DOCS markers
AUTO_READMES = [
    "Docs",
    "Internal-Tools",
    "Internal-Tools/Runners",
    "Internal-Tools/Workers",
    "Media",
    "Project-Files",
    "Urls-And-Endpoints",
]
RAW_URL = "https://raw.githubusercontent.com/Apex-Multi-Tool/Mistral-Workspace/main"
# Files that cannot carry a {Context-Desc} block
FIXED_DESCRIPTIONS = {
    "Context/Changelog/Changelog.json": "Index of the changelog",
    "Context/Docs/Docs.json": "Index of Docs",
    "Context/EsportBettingBot/bettingbot.json": "Development context for Esport/Apex Betting Bot",
    "Context/Internal-Tools/Internal-Tools.json": "Index of Internal Tools",
    "Context/Media/Media.json": "Index of Media",
    "Context/Project-Files/Project-Files.json": "Index of Project Files",
    "Context/Urls-And-Endpoints/Urls-And-Endpoints.json": "Index of Urls and Endpoints",
}
AUTO_BLOCK = re.compile(
    r"^<!-- AUTO-DOCS:START -->$.*?^<!-- AUTO-DOCS:END -->$",
    re.DOTALL | re.MULTILINE,
)

def update_folder_readme(folder: str):
    base = ROOT / folder
    readme = base / "Readme.md"
    if not readme.exists():
        return

    lines = ["<!-- AUTO-DOCS:START -->"]
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.name.lower() == "readme.md" or path.name.startswith("."):
            continue
        rel = path.relative_to(base).as_posix()
        full = path.as_posix()
        desc = (extract_description(path) or FIXED_DESCRIPTIONS.get(full)
                or "*(no description)*")
        if folder == "Media":
            desc = f"[Public URL]({RAW_URL}/{full.replace(' ', '%20')})"
        lines.append(f"- [`{rel}`]({rel.replace(' ', '%20')}) — {desc}")
    if len(lines) == 1:
        lines.append("_No documents yet._")
    lines.append("<!-- AUTO-DOCS:END -->")
    block = "\n".join(lines)

    text = readme.read_text(encoding="utf-8")
    if AUTO_BLOCK.search(text):
        text = AUTO_BLOCK.sub(lambda _: block, text, count=1)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    readme.write_text(text, encoding="utf-8")
    print(f"✓ Updated {readme.as_posix()}")

def main():
    # Ensure all source folders exist
    for folder in SOURCE_FOLDERS:
        (ROOT / folder).mkdir(exist_ok=True)

    # Refresh folder READMEs first so their timestamps and content get indexed
    for folder in AUTO_READMES:
        update_folder_readme(folder)

    all_data = {}

    # Normal folders (including nested Workers / Runners etc.)
    for folder, json_path in SOURCE_FOLDERS.items():
        files = scan_folder(folder)
        write_json(json_path, files)
        all_data[folder] = files

    # Special root files (Changelog)
    for filename, json_path in SPECIAL_FILES.items():
        files = scan_special_file(filename)
        write_json(json_path, files)
        # Show it under a nice name in the README
        all_data["Changelog"] = files

    update_folder_readme("Context")  # after the JSON files are written
    update_root_readme(all_data)
    print("Done.")

if __name__ == "__main__":
    main()
