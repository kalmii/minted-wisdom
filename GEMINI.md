# Project: Automated Instagram Finance Quote Bot

## Goal
Zero-cost ($0/month) automated Instagram pipeline posting 2-3 finance quotes/day.
Stack: Python 3.12, Playwright (HTML/CSS -> JPEG), GitHub Pages (public HTTPS image host),
official Meta Graph API (graph.instagram.com), GitHub Actions cron.

## Hard Constraints
- NO paid APIs, NO S3/Cloudinary, NO OpenAI/Gemini runtime calls inside GitHub Actions.
- Output format MUST be JPEG (1080x1350, quality 92), never PNG.
- Meta Graph API only; never use unofficial Instagram bots or scraping libraries.
- Secrets (`IG_USER_ID`, `IG_ACCESS_TOKEN`, `PAGES_BASE_URL`) come from env/GitHub Secrets only.

## Architecture & File Ownership
- `data/quotes.json`: Curated quote bank with `posted` boolean flag.
- `templates/card.html`: Single HTML/CSS template with `{{PLACEHOLDERS}}` and CSS themes.
- `scripts/publish.py`: Renders card and executes 2-step container -> publish API flow.
- `.github/workflows/publish.yml`: Scheduled workflow (render -> push -> wait -> publish).

## Working Rules (Token Discipline)
1. Never rewrite unrelated files. Only modify files needed for the active task.
2. When verifying changes, run the actual script locally before declaring success.
3. Ask before adding new dependencies to `requirements.txt`.
