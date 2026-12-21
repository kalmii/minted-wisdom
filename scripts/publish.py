from __future__ import annotations

import html
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import requests
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parent.parent
QUOTES_PATH = ROOT_DIR / "data" / "quotes.json"
TEMPLATE_PATH = ROOT_DIR / "templates" / "card.html"
OUTPUT_IMAGE_PATH = ROOT_DIR / "public" / "latest.jpg"

GRAPH_API_BASE = "https://graph.instagram.com/v24.0"
VALID_THEMES = {"obsidian", "emerald", "navy"}
HTTP_TIMEOUT_SECONDS = 30
POLL_INTERVAL_SECONDS = 5
MAX_POLL_ATTEMPTS = 24
VIEWPORT_WIDTH = 1080
VIEWPORT_HEIGHT = 1350
JPEG_QUALITY = 92


def load_quotes(path: Path = QUOTES_PATH) -> list[dict[str, Any]]:
    """Load the quote bank JSON file."""
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("data/quotes.json must contain a JSON array.")
    return data


def save_quotes(quotes: list[dict[str, Any]], path: Path = QUOTES_PATH) -> None:
    """Persist the updated quote bank JSON file."""
    content = json.dumps(quotes, indent=2, ensure_ascii=False) + "\n"
    path.write_text(content, encoding="utf-8")


def find_next_unposted(quotes: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Return the first quote entry where posted is false."""
    for entry in quotes:
        if not entry.get("posted", False):
            return entry
    return None


def render_html(template_text: str, entry: dict[str, Any]) -> str:
    """Populate template placeholders with escaped quote fields."""
    raw_theme = str(entry.get("theme", "obsidian")).strip().lower()
    theme = raw_theme if raw_theme in VALID_THEMES else "obsidian"

    replacements = {
        "{{THEME}}": html.escape(theme, quote=True),
        "{{CATEGORY}}": html.escape(str(entry.get("category", "Finance"))),
        "{{QUOTE}}": html.escape(str(entry.get("quote", ""))),
        "{{AUTHOR}}": html.escape(str(entry.get("author", ""))),
        "{{ROLE}}": html.escape(str(entry.get("role", ""))),
    }
    rendered = template_text
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    return rendered


def render_card(entry: dict[str, Any]) -> None:
    """Render a quote card to public/latest.jpg (1080x1350 JPEG, quality 92)."""
    template_text = TEMPLATE_PATH.read_text(encoding="utf-8")
    rendered_html = render_html(template_text, entry)

    OUTPUT_IMAGE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(
                viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
                device_scale_factor=1,
            )
            page.set_content(rendered_html, wait_until="load")
            page.screenshot(
                path=str(OUTPUT_IMAGE_PATH),
                type="jpeg",
                quality=JPEG_QUALITY,
                full_page=False,
            )
        finally:
            browser.close()

    print(f"Rendered quote id={entry.get('id')} to {OUTPUT_IMAGE_PATH.relative_to(ROOT_DIR)}")


def get_required_env(name: str) -> str:
    """Read a required environment variable without printing its value."""
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def build_caption(entry: dict[str, Any]) -> str:
    """Format the Instagram caption for a quote or concept entry."""
    quote_text = str(entry.get("quote", "")).strip()
    author = str(entry.get("author", "")).strip()
    role = str(entry.get("role", "")).strip()
    category = str(entry.get("category", "Finance")).strip()
    tag = "".join(ch for ch in category if ch.isalnum())

    lines = [f'"{quote_text}"', "", f"— {author}"]
    if role:
        lines.append(role)

    hashtags = ["#Finance", "#Investing", "#WealthBuilding", "#FinancialLiteracy"]
    if tag and f"#{tag.lower()}" not in {h.lower() for h in hashtags}:
        hashtags.append(f"#{tag}")
    lines.extend(["", " ".join(hashtags)])
    return "\n".join(lines)


def create_media_container(
    ig_user_id: str,
    access_token: str,
    image_url: str,
    caption: str,
) -> str:
    """Create an Instagram media container and return its creation ID."""
    url = f"{GRAPH_API_BASE}/{ig_user_id}/media"
    payload = {
        "image_url": image_url,
        "caption": caption,
        "access_token": access_token,
    }
    resp = requests.post(url, data=payload, timeout=HTTP_TIMEOUT_SECONDS)
    resp.raise_for_status()
    data = resp.json()
    creation_id = data.get("id")
    if not creation_id:
        raise RuntimeError("Instagram API did not return a media container ID.")
    return str(creation_id)


def wait_for_container(creation_id: str, access_token: str) -> None:
    """Poll the media container status until it reports FINISHED."""
    url = f"{GRAPH_API_BASE}/{creation_id}"
    params = {
        "fields": "status_code,status",
        "access_token": access_token,
    }
    for attempt in range(1, MAX_POLL_ATTEMPTS + 1):
        resp = requests.get(url, params=params, timeout=HTTP_TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
        status_code = str(data.get("status_code", "")).upper()

        if status_code == "FINISHED":
            print(f"Media container ready on poll attempt {attempt}.")
            return
        if status_code in {"ERROR", "EXPIRED"}:
            detail = data.get("status", "No additional detail provided.")
            raise RuntimeError(f"Media container failed with status {status_code}: {detail}")

        print(f"Waiting for media container (attempt {attempt}/{MAX_POLL_ATTEMPTS}, status={status_code or 'PENDING'}).")
        time.sleep(POLL_INTERVAL_SECONDS)

    raise TimeoutError(f"Media container did not finish after {MAX_POLL_ATTEMPTS} attempts.")


def publish_media_container(
    ig_user_id: str,
    access_token: str,
    creation_id: str,
) -> str:
    """Publish a prepared Instagram media container and return the post ID."""
    url = f"{GRAPH_API_BASE}/{ig_user_id}/media_publish"
    payload = {
        "creation_id": creation_id,
        "access_token": access_token,
    }
    resp = requests.post(url, data=payload, timeout=HTTP_TIMEOUT_SECONDS)
    resp.raise_for_status()
    data = resp.json()
    post_id = data.get("id")
    if not post_id:
        raise RuntimeError("Instagram API did not return a published media ID.")
    return str(post_id)


def run_publish(quotes: list[dict[str, Any]], entry: dict[str, Any]) -> None:
    """Execute the 2-step container -> poll -> publish flow and mark posted."""
    ig_user_id = get_required_env("IG_USER_ID")
    access_token = get_required_env("IG_ACCESS_TOKEN")
    pages_base_url = get_required_env("PAGES_BASE_URL").rstrip("/")

    quote_id = entry.get("id")
    image_url = f"{pages_base_url}/latest.jpg?v={quote_id}"
    caption = build_caption(entry)

    print(f"Publishing quote id={quote_id} with image URL cache-buster ?v={quote_id}")
    creation_id = create_media_container(
        ig_user_id=ig_user_id,
        access_token=access_token,
        image_url=image_url,
        caption=caption,
    )
    wait_for_container(creation_id=creation_id, access_token=access_token)
    post_id = publish_media_container(
        ig_user_id=ig_user_id,
        access_token=access_token,
        creation_id=creation_id,
    )
    print(f"Published Instagram post successfully (post_id={post_id}).")

    entry["posted"] = True
    save_quotes(quotes)
    print(f"Marked quote id={quote_id} as posted in {QUOTES_PATH.relative_to(ROOT_DIR)}")


def main() -> int:
    """Entry point driven by the STEP environment variable (render or publish)."""
    step = os.environ.get("STEP", "").strip().lower()
    if step not in {"render", "publish"}:
        print("Error: STEP environment variable must be set to 'render' or 'publish'.", file=sys.stderr)
        return 1

    quotes = load_quotes()
    entry = find_next_unposted(quotes)
    if entry is None:
        print("No unposted quotes remaining in data/quotes.json.")
        return 0

    if step == "render":
        render_card(entry)
    else:
        run_publish(quotes, entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
