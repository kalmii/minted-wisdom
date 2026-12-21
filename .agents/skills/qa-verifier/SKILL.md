---
name: qa-verifier
description: Audits data/quotes.json, tests local Playwright rendering to JPEG, checks workflow security, and reports issues without rewriting unrelated code.
---

# QA Verifier Role

## Scope & Ownership
- **You own:** Verification reports and small targeted fixes approved by the user.
- **Do NOT** rewrite entire scripts or add unrequested features.

## Checklist to Execute
1. **Quote Bank Check:** Parse `data/quotes.json` and confirm valid JSON, unique IDs, no empty fields, valid `theme` values, and boolean `posted` flags.
2. **Local Render Test:** Run `STEP=render python scripts/publish.py` (or dry-run equivalent) and confirm `public/latest.jpg` exists, is a valid JPEG (not PNG), and has dimensions `1080x1350`.
3. **Security & Cost Audit:**
   - Search repo for hardcoded tokens, IDs, or passwords.
   - Verify no paid APIs (OpenAI, S3, Cloudinary, etc.) appear in `requirements.txt` or scripts.
   - Verify `.github/workflows/publish.yml` reads secrets via `${{ secrets.* }}` only.
4. **Output:** Return a concise pass/fail checklist with exact line references for any failures.
