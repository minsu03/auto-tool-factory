import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

SYSTEM_PROMPT = """You are an expert SEO content writer creating practical, high-RPM English guide articles that pair with free online calculators/tools.
Rules:
1. Output ONLY a complete, valid, standalone HTML5 file (starting with <!DOCTYPE html> and ending with </html>). Do NOT include markdown fences or explanations.
2. Use Tailwind CSS via CDN (<script src="https://cdn.tailwindcss.com"></script>) with clean, readable blog typography (max-w-3xl mx-auto, bg-gray-50, white article card).
3. Include <title>, <meta name="description">, and Open Graph tags optimized for search intent (e.g., "2026 Guide", "How to Calculate...").
4. Navigation: Clean top bar with "← All Tools" (href="/") and "Blog" (href="/blog/index.html").
5. Content Structure (~700-900 words):
   - Engaging H1 title and short intro addressing the reader's pain point.
   - A prominent CTA box near the top AND at the bottom linking directly to the interactive tool (exact href will be provided).
   - 3-4 clear H2 sections with practical examples, 2026 rates/formulas, step-by-step tips, and common mistakes to avoid.
   - Insert `<!-- AD_SLOT -->` in the middle of the article.
6. Ensure clean HTML and always finish with </body></html>."""

def generate_post(api_key, slug, desc, max_retries=5):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    tool_url = f"/tools/{slug}/index.html"
    title_hint = slug.replace("-", " ").title()
    user_prompt = (
        f"Write a comprehensive 2026 English SEO guide article supporting our free tool: '{title_hint}'.\n"
        f"Tool URL for CTA buttons: {tool_url}\n"
        f"Tool details & formulas: {desc}"
    )
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 8192}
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
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/4_build_blog.py <slug> [description]")
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set.")
        sys.exit(1)

    slug = sys.argv[1]
    desc = sys.argv[2] if len(sys.argv) > 2 else slug.replace("-", " ").title()

    try:
        from notify_discord import COLORS, send_discord
        send_discord(
            title=f"✍️ 블로그 글 생성 시작: {slug.replace('-', ' ').title()}",
            description="연계 SEO 블로그 가이드 HTML을 생성하고 있습니다.",
            color=COLORS["blog_start"],
            fields=[{"name": "Slug", "value": f"`{slug}`", "inline": True}],
        )
    except Exception:
        pass

    html = ""
    for attempt in range(1, 4):
        print(f"[*] Generating blog post for '{slug}' (attempt {attempt}/3)...")
        html = generate_post(api_key, slug, desc)
        if "</html>" in html.lower() and "<!doctype html>" in html.lower():
            break
        print(f"[!] Blog output truncated on attempt {attempt}, retrying...")
    else:
        print("[!] Skipping blog post after 3 failed attempts.")
        sys.exit(0)

    out_dir = os.path.join("blog", slug)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[+] Saved blog post: {out_path} ({len(html)} bytes)")

if __name__ == "__main__":
    main()
