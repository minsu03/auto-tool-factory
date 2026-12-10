import argparse
import datetime
import json
import os
import subprocess
import urllib.error
import urllib.request

BASE_URL = "https://auto-tool-factory.vercel.app"

COLORS = {
    "tool_start": 0x3B82F6,   # Blue
    "blog_start": 0x8B5CF6,   # Purple
    "uploaded": 0x10B981,     # Green
    "failed": 0xEF4444,       # Red
}


def send_discord(title, description="", color=0x5865F2, fields=None):
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if not webhook_url:
        print(f"[!] DISCORD_WEBHOOK_URL is not set; skipping Discord notification ({title}).")
        return False

    embed = {
        "title": title,
        "description": description[:4000] if description else "",
        "color": color,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    if fields:
        embed["fields"] = fields

    payload = {
        "username": "Auto Tool Factory",
        "embeds": [embed],
    }

    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "DiscordBot (https://github.com/minsu03/auto-tool-factory, 1.0)",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"[+] Discord notification sent (HTTP {resp.status}): {title}")
            return 200 <= resp.status < 300
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", errors="ignore")[:300]
        except Exception:
            pass
        print(f"[!] Discord notification failed (HTTP {e.code}): {body}")
        return False
    except Exception as e:
        print(f"[!] Discord notification failed (non-fatal): {e}")
        return False


def notify_uploaded():
    tool_slugs = []
    blog_slugs = []
    try:
        out = subprocess.check_output(
            ["git", "show", "--name-status", "--pretty=", "HEAD"],
            text=True,
        )
        for line in out.splitlines():
            parts = line.strip().split("\t")
            if len(parts) < 2:
                continue
            status, path = parts[0], parts[1]
            if not status.startswith("A"):
                continue
            if path.startswith("tools/") and path.endswith("/index.html"):
                tool_slugs.append(path.split("/")[1])
            elif path.startswith("blog/") and path.endswith("/index.html"):
                blog_slugs.append(path.split("/")[1])
    except Exception as e:
        print(f"[!] Could not inspect git HEAD for Discord summary: {e}")

    fields = []
    if tool_slugs:
        tool_links = "\n".join(
            f"- [{s.replace('-', ' ').title()}]({BASE_URL}/tools/{s}/index.html)"
            for s in tool_slugs
        )
        fields.append({"name": "🛠️ 업로드된 온라인 툴", "value": tool_links, "inline": False})
    if blog_slugs:
        blog_links = "\n".join(
            f"- [{s.replace('-', ' ').title()} Guide]({BASE_URL}/blog/{s}/index.html)"
            for s in blog_slugs
        )
        fields.append({"name": "✍️ 업로드된 블로그 글", "value": blog_links, "inline": False})

    desc = "새 온라인 툴과 블로그 글이 GitHub에 커밋·푸시되어 배포가 시작되었습니다."
    if not fields:
        desc = "변경사항이 GitHub에 업로드되었습니다."

    send_discord(
        title="🚀 툴 & 블로그 업로드 완료",
        description=desc,
        color=COLORS["uploaded"],
        fields=fields or None,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", choices=["uploaded", "failed"], required=True)
    parser.add_argument("--run-url", default="")
    args = parser.parse_args()

    if args.event == "uploaded":
        notify_uploaded()
    elif args.event == "failed":
        fields = []
        if args.run_url:
            fields.append({"name": "📋 실행 로그", "value": f"[GitHub Actions 로그 보기]({args.run_url})", "inline": False})
        send_discord(
            title="❌ Auto Tool Factory 실행 실패",
            description="자동화 파이프라인 실행 중 오류가 발생했습니다. 로그를 확인해 주세요.",
            color=COLORS["failed"],
            fields=fields or None,
        )


if __name__ == "__main__":
    main()
