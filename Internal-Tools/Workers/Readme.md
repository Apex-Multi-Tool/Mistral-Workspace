{Context-Desc}
Context Repo Sync git action Runner
{/Context-Desc}

# Git Action Repo Sync

{Context-Desc} 
Content Repo Sync Git Action Workflow {/Context-Desc}
        
# Content-Repo-Git.Action

// Keeps our Context Repo Updated on development changes.

**Update Context**

```
update-context.yml 
name: Update Context Index

on:
  push:
    branches: [main]
    paths:
      - 'Media/**'
      - 'Docs/**'
      - 'Internal-Tools/**'          # already covers Workers/ and Runners/
      - 'Urls-And-Endpoints/**'
      - 'Project-Files/**'
      - 'CHANGELOG.md'               # ← new
      - '.github/workflows/update-context.yml'
      - '.github/scripts/update_context.py'
      
  workflow_dispatch:
    inputs:
      reason:
        description: 'Why are you forcing a rebuild? (optional)'
        required: false
        default: 'Manual full rebuild'

permissions:
  contents: write

jobs:
  update-context:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v5
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v6
        with:
          python-version: '3.12'

      - name: Update Context JSONs + README
        run: |
          echo "=== Current directory ==="
          pwd
          echo "=== Listing .github ==="
          ls -la .github || true
          echo "=== Listing .github/scripts ==="
          ls -la .github/scripts || true
          echo "=== Trying to run the script ==="
          python .github/scripts/update_context.py

      - name: Commit & Push changes
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"

          git add Context/ README.md CHANGELOG.md \
                  Media/ Docs/ Internal-Tools/ Urls-And-Endpoints/ Project-Files/ || true

          if git diff --staged --quiet; then
            echo "No changes to commit"
            exit 0
          fi

          REASON="${{ github.event.inputs.reason || 'Auto update from push' }}"
          git commit -m "chore(context): update context indexes – ${REASON} [skip ci]"

          # Fix non-fast-forward by rebasing on latest main
          git pull --rebase origin main
          git push origin main

      - name: Send notification (optional)
        if: success()
        env:
          WEBHOOK_URL: ${{ secrets.CONTEXT_WEBHOOK_URL }}
        run: |
          if [ -z "$WEBHOOK_URL" ]; then
            echo "No WEBHOOK_URL secret set – skipping notification"
            exit 0
          fi

          curl -s -X POST "$WEBHOOK_URL" \
            -H "Content-Type: application/json" \
            -d "{
              \"event\": \"context_updated\",
              \"repo\": \"${{ github.repository }}\",
              \"sha\": \"${{ github.sha }}\",
              \"actor\": \"${{ github.actor }}\",
              \"message\": \"Context indexes were updated\",
              \"timestamp\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"
            }" || echo "Webhook call failed (non-blocking)"
```

**Helper Script**

```
update-context.py
#!/usr/bin/env python3
"""
Scans Media, Docs, Internal-Tools, Urls-And-Endpoints, Project-Files + root CHANGELOG.md
(including nested folders) and keeps the corresponding Context/*.json files + root README.md up to date.

Adds last_modified timestamp for every file.
"""

from __future__ import annotations
import json
import re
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
    try:
        ts = path.stat().st_mtime
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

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

def main():
    # Ensure all source folders exist
    for folder in SOURCE_FOLDERS:
        (ROOT / folder).mkdir(exist_ok=True)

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

    update_root_readme(all_data)
    print("Done.")

if __name__ == "__main__":
    main()

```

---



