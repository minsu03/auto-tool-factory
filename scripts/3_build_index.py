import os
from datetime import date

BASE_URL = "https://auto-tool-factory.vercel.app"
tools_dir = "tools"
tools = sorted([d for d in os.listdir(tools_dir) if os.path.isdir(os.path.join(tools_dir, d))])
today = date.today().isoformat()

# 1. index.html 생성
cards = ""
for slug in tools:
    title = slug.replace("-", " ").title()
    cards += f'''
      <a href="/tools/{slug}/index.html" class="block p-6 bg-white rounded-xl border border-gray-200 hover:border-blue-500 hover:shadow-md transition">
        <h2 class="text-lg font-semibold text-gray-900">{title}</h2>
        <p class="text-sm text-gray-500 mt-1">Open free tool &rarr;</p>
      </a>'''

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Free Online Micro Tools - Fast & Privacy-First</title>
  <meta name="description" content="A growing collection of free, fast, client-side online web tools for developers, writers, and everyday tasks. No sign-up required." />
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen p-8">
  <div class="max-w-4xl mx-auto">
    <h1 class="text-3xl font-bold text-gray-900 mb-2">Free Online Micro Tools</h1>
    <p class="text-gray-600 mb-8">Fast, privacy-first browser tools. 100% client-side, no sign-up required.</p>
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">{cards}
    </div>
  </div>
</body>
</html>'''

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

# 2. sitemap.xml 생성
urls = [f"  <url><loc>{BASE_URL}/</loc><lastmod>{today}</lastmod><priority>1.0</priority></url>"]
for slug in tools:
    urls.append(f"  <url><loc>{BASE_URL}/tools/{slug}/index.html</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")

sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write(sitemap)

# 3. robots.txt 생성
robots = f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n"
with open("robots.txt", "w", encoding="utf-8") as f:
    f.write(robots)

print(f"[+] Updated index.html, sitemap.xml, and robots.txt with {len(tools)} tools.")
