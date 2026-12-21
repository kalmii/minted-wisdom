# Automated Instagram Finance Quote Bot (Starter Workspace)

This folder is pre-configured for **Google Antigravity** using `GEMINI.md`, scoped `.agents/rules/`, and 3 phase-based skills inside `.agents/skills/`.

## How to Run Each Phase (Start a Fresh Chat per Phase)
1. **Chat 1 — Quote Curation (`Low` thinking):**
   > Use the `quote-curator` skill to populate `data/quotes.json` with 100 verified finance quotes.
2. **Chat 2 — Pipeline Build (`Low`/`Medium` thinking):**
   > Use the `pipeline-builder` skill to build `templates/card.html`, `scripts/publish.py`, `requirements.txt`, and `.github/workflows/publish.yml`.
3. **Chat 3 — Verification (`Medium` thinking):**
   > Use the `qa-verifier` skill to validate `data/quotes.json`, test-render `public/latest.jpg`, and check for hardcoded secrets or PNG outputs.
