import json
import os
import random
import re
import subprocess
import sys
import urllib.parse
import urllib.request

SEEDS = [
    "etsy fee calculator", "ebay fee calculator", "depop fee calculator",
    "poshmark fee calculator", "tiktok shop fee calculator", "print on demand profit calculator",
    "freelance hourly rate calculator", "youtube ad revenue calculator", "airbnb profit calculator",
    "car loan early payoff calculator", "credit card payoff calculator", "rent vs buy calculator",
    "paint calculator for", "flooring cost calculator", "electricity cost calculator for",
    "coffee to water ratio calculator", "dog calorie calculator", "cat age calculator",
    "sleep cycle calculator", "macro calculator for", "tip split calculator"
]

def fetch_google_suggestions():
    picked = random.sample(SEEDS, 3)
    suggestions = []
    for seed in picked:
        q = urllib.parse.quote(seed + " ")
        url = f"https://suggestqueries.google.com/complete/search?client=firefox&q={q}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                suggestions.extend(data[1][:6])
        except Exception:
            continue
    return list(dict.fromkeys(suggestions))

def call_gemini(api_key, prompt, use_search=True, max_retries=5):
    import http.client
    import time
    import urllib.error

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7}
    }
    if use_search:
        payload["tools"] = [{"google_search": {}}]

    retryable = {429, 500, 502, 503, 504}
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in retryable and attempt < max_retries:
                wait = min(10 * (2 ** (attempt - 1)), 60)
                print(f"[!] Gemini API HTTP {e.code} (attempt {attempt}/{max_retries}), retrying in {wait}s...")
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, http.client.HTTPException, OSError) as e:
            if attempt < max_retries:
                wait = min(10 * (2 ** (attempt - 1)), 60)
                print(f"[!] Network error ({e}) (attempt {attempt}/{max_retries}), retrying in {wait}s...")
                time.sleep(wait)
                continue
            raise

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set.")
        sys.exit(1)

    existing = os.listdir("tools") if os.path.exists("tools") else []
    existing_str = ", ".join(existing) if existing else "none"

    suggestions = fetch_google_suggestions()
    suggestions_str = "\n".join(f"- {s}" for s in suggestions) if suggestions else "none"
    print(f"[*] Fetched {len(suggestions)} real Google Autocomplete queries.")

    prompt = f"""
You are an SEO product strategist building high-RPM, low-competition English micro web tools for NON-DEVELOPERS.
Below are REAL Google Autocomplete search queries people are actively searching for right now:
{suggestions_str}

Task:
1. Pick ONE specific, high-demand, low-competition tool idea inspired by these real search queries (must work 100% client-side with HTML/JS, no backend, no external API).
2. Use Google Search to verify accurate, up-to-date 2026 formulas, rates, or fees if applicable (e.g., exact marketplace fees or standard conversion ratios).
3. STRICTLY AVOID developer tools (JSON, regex, Base64, SVG, code formatters, CSS tools) and do NOT repeat any existing tools: {existing_str}

Output ONLY valid JSON in this exact format (no markdown, no explanation):
{{"slug": "short-kebab-case-name", "description": "Clear 2-3 sentence specification including exact inputs, verified 2026 formulas/rates, and interactive outputs."}}
"""

    print("[*] Analyzing demand & verifying formulas with Google Search...")
    try:
        data = call_gemini(api_key, prompt, use_search=True)
    except Exception as e:
        print(f"[!] Search grounding fallback triggered ({e}), retrying standard mode...")
        data = call_gemini(api_key, prompt, use_search=False)

    parts = data["candidates"][0]["content"]["parts"]
    raw = "".join(p.get("text", "") for p in parts).strip()
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError(f"Could not parse JSON from response: {raw}")

    idea = json.loads(match.group(0))
    slug = re.sub(r"[^a-z0-9-]", "", idea["slug"].lower())
    desc = idea["description"]

    print(f"[+] New Idea: {slug}\n    {desc}")
    subprocess.run(["python3", "scripts/2_build_tool.py", slug, desc], check=True)
    subprocess.run(["python3", "scripts/4_build_blog.py", slug, desc], check=False)
    print(f"\n[DONE] Open with: open tools/{slug}/index.html")

if __name__ == "__main__":
    main()
