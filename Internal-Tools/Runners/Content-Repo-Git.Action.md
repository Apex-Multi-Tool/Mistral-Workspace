# Git Action Workflow to Sync Context Repo

{Context-Desc} 
Content Repo Sync Git Action Workflow {/Context-Desc}
        
**Git.Action**

// **Keeps our Context Repo Updated on development changes.**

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
