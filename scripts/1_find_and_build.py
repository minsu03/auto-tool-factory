import json
import os
import re
import subprocess
import sys
import urllib.request

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set.")
        sys.exit(1)

    existing = os.listdir("tools") if os.path.exists("tools") else []
    existing_str = ", ".join(existing) if existing else "none"

    prompt = f"""
You are a product researcher for niche, high-search-volume English micro web tools.
Suggest ONE useful single-page web tool that can be built 100% with client-side HTML/JS (no backend, no external API).
Do NOT repeat any of these existing tools: {existing_str}

Output ONLY valid JSON in this exact format (no markdown, no explanation):
{{"slug": "short-kebab-case-name", "description": "Clear 2-sentence specification of features and inputs/outputs."}}
"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9}
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    print("[*] Finding a new micro-tool idea...")
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    idea = json.loads(raw)
    slug = re.sub(r"[^a-z0-9-]", "", idea["slug"].lower())
    desc = idea["description"]

    print(f"[+] New Idea: {slug}\n    {desc}")
    subprocess.run(["python3", "scripts/2_build_tool.py", slug, desc], check=True)
    print(f"\n[DONE] Open with: open tools/{slug}/index.html")

if __name__ == "__main__":
    main()
