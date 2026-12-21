---
trigger: glob
globs:
  - "**/*.py"
  - "**/*.html"
  - "**/*.yml"
  - "**/*.yaml"
---

# Code Style & Quality Rules

## Python (`scripts/*.py`)
- Target Python 3.12+ with clear type hints on function signatures.
- Use `pathlib.Path` for file operations and explicit `encoding="utf-8"`.
- Always call `resp.raise_for_status()` on HTTP requests and use explicit timeouts.
- Never log, print, or hardcode access tokens or user IDs.

## HTML/CSS (`templates/*.html`)
- Keep styles inline or self-contained inside `<style>` so Playwright renders offline.
- Target exact viewport dimensions: `1080px x 1350px` (4:5 portrait ratio).
- Use CSS custom properties (e.g., `--accent`) for theme switching (`obsidian`, `emerald`, `navy`).

## GitHub Actions (`.github/workflows/*.yml`)
- Pin major action versions (`actions/checkout@v4`, `actions/setup-python@v5`).
- Scope `permissions` minimally (`contents: write` only where needed).
- Always pull sensitive values from `${{ secrets.* }}`.
