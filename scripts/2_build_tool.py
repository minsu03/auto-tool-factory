import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

def generate_html(api_key, system_prompt, slug, desc, max_retries=5):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": f"Build a complete web tool for '{slug}'.\nSpecification: {desc}"}]}],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 8192
        }
    }
    data = None
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                break
        except urllib.error.HTTPError as e:
            if e.code in RETRYABLE_STATUS_CODES and attempt < max_retries:
                wait = min(10 * (2 ** (attempt - 1)), 60)
                print(f"[!] Gemini API HTTP {e.code} (retry {attempt}/{max_retries}), waiting {wait}s...")
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < max_retries:
                wait = min(10 * (2 ** (attempt - 1)), 60)
                print(f"[!] Network error ({e}) (retry {attempt}/{max_retries}), waiting {wait}s...")
                time.sleep(wait)
                continue
            raise

    raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    raw = re.sub(r"^```(?:html)?\s*", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\s*```$", "", raw)
    return raw.strip()

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 scripts/2_build_tool.py <slug> <description>")
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set.")
        sys.exit(1)

    slug = sys.argv[1]
    desc = sys.argv[2]

    try:
        from notify_discord import COLORS, send_discord
        send_discord(
            title=f"🛠️ 툴 생성 시작: {slug.replace('-', ' ').title()}",
            description=desc,
            color=COLORS["tool_start"],
            fields=[{"name": "Slug", "value": f"`{slug}`", "inline": True}],
        )
    except Exception:
        pass

    with open("templates/SYSTEM_PROMPT.md", "r", encoding="utf-8") as f:
        system_prompt = f.read()

    html = ""
    for attempt in range(1, 4):
        print(f"[*] Generating tool '{slug}' (attempt {attempt}/3)...")
        html = generate_html(api_key, system_prompt, slug, desc)
        if "</html>" in html.lower() and "<!doctype html>" in html.lower():
            break
        print(f"[!] Output truncated or invalid on attempt {attempt}, retrying...")
    else:
        print("Error: Failed to generate complete HTML after 3 attempts.")
        sys.exit(1)

    out_dir = os.path.join("tools", slug)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[+] Saved complete HTML: {out_path} ({len(html)} bytes)")

if __name__ == "__main__":
    main()
