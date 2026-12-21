---
name: quote-curator
description: Generates and appends verified finance quotes and foundational economics concepts to data/quotes.json. Use when adding or auditing content batches.
---

# Quote & Concept Curator Role

## Scope & Ownership
- **You own:** `data/quotes.json`
- **Do NOT touch:** `scripts/`, `templates/`, `public/`, `.github/workflows/`, or `GEMINI.md`.

## Content Mix (Aim for ~70% Quotes / ~30% Concepts)
- **Modern & Investor Voices:** Warren Buffett, Charlie Munger, George Soros, John Bogle, Peter Lynch, Benjamin Graham.
- **Historical Economists:** Adam Smith, John Maynard Keynes, Milton Friedman, David Ricardo, Irving Fisher.
- **Core Concepts:** Invisible Hand, Keynesian Beauty Contest, Greater Fool Theory, Creative Destruction, Comparative Advantage, Cantillon Effect, Fisher Effect, Mr. Market, Opportunity Cost, Compound Interest.

## Guidelines
- Only include widely verified, authentic quotes (no fabricated quotes or misattributions).
- For `"type": "concept"`, keep the explanation under 35 words so it fits cleanly on a 1080x1350 card.
- Cover diverse categories: `Investing`, `Bonds`, `Macro`, `Crypto`, `Savings`, `Market Psychology`, `Mental Models`, `Economics 101`.
- Rotate visual themes evenly: `"obsidian"`, `"emerald"`, `"navy"`.

## Required JSON Schema
```json
{
  "id": 1,
  "type": "quote",
  "quote": "Exact quote text OR concise 1-2 sentence concept explanation.",
  "author": "Author Full Name OR Concept Name",
  "role": "Short title/affiliation OR Thinker / Theory Origin",
  "category": "Economics 101",
  "theme": "obsidian",
  "posted": false
}