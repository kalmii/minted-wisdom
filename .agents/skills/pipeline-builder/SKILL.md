---
name: pipeline-builder
description: Builds and maintains the HTML/CSS card template, Python Playwright renderer, Meta Graph API publisher, and GitHub Actions workflow.
---

# Pipeline Builder Role

## Scope & Ownership
- **You own:** `templates/card.html`, `scripts/publish.py`, `scripts/refresh_token.py`, `requirements.txt`, `.github/workflows/publish.yml`, `.github/workflows/refresh_token.yml`.
- **Do NOT touch:** `data/quotes.json` (except reading it for testing) or `GEMINI.md`.

## Implementation Requirements
1. **`templates/card.html`:** 1080x1350 layout with placeholders `{{THEME}}`, `{{CATEGORY}}`, `{{QUOTE}}`, `{{AUTHOR}}`, `{{ROLE}}` and themes `obsidian`, `emerald`, `navy`.
2. **`scripts/publish.py`:**
   - Support `STEP=render` (renders next unposted quote to `public/latest.jpg`, JPEG quality 92).
   - Support `STEP=publish` (calls `https://graph.instagram.com/v24.0` 2-step container -> poll `FINISHED` -> publish flow, then sets `"posted": true` in `data/quotes.json`).
   - Append cache-buster `?v=<id>` to `image_url`.
3. **`.github/workflows/publish.yml`:**
   - Runs 2-3x/day via `cron` plus `workflow_dispatch`.
   - Step order: Render JPEG -> commit & push `public/latest.jpg` -> `sleep 30` for GitHub Pages -> publish to Instagram -> commit updated `data/quotes.json`.
4. **`requirements.txt`:** Only `playwright` and `requests` unless explicitly approved.
