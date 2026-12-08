import json
import os
import re
import sys
import urllib.request

def build_tool(slug: str, idea_desc: str):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set.")
        sys.exit(1)

    with open("templates/SYSTEM_PROMPT.md", "r", encoding="utf-8") as f:
        system_prompt = f.read()

    user_prompt = f"""
{system_prompt}

Build a web tool for the following specification:
- Tool Slug: {slug}
- Description: {idea_desc}
"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": 0.4}
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    print(f"[*] Generating tool '{slug}'...")
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    raw_html = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    # 마크다운 코드블록(```html ... ```)이 섞여 나올 경우 자동 제거
    raw_html = re.sub(r"^```(?:html)?\s*", "", raw_html)
    raw_html = re.sub(r"\s*```$", "", raw_html)

    out_dir = os.path.join("tools", slug)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "index.html")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(raw_html)

    print(f"[+] Saved: {out_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 scripts/2_build_tool.py <slug> <description>")
        sys.exit(1)
    build_tool(sys.argv[1], sys.argv[2])
