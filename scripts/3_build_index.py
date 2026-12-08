import os
from datetime import date

BASE_URL = "https://auto-tool-factory.vercel.app"
today = date.today().isoformat()

tools_dir = "tools"
blog_dir = "blog"
tools = sorted([d for d in os.listdir(tools_dir) if os.path.isdir(os.path.join(tools_dir, d))]) if os.path.exists(tools_dir) else []
posts = sorted([d for d in os.listdir(blog_dir) if os.path.isdir(os.path.join(blog_dir, d))]) if os.path.exists(blog_dir) else []

# 1. 메인 index.html (도구 + 블로그 가이드 섹션)
tool_cards = ""
for slug in tools:
    title = slug.replace("-", " ").title()
    tool_cards += f'''
      <a href="/tools/{slug}/index.html" class="block p-6 bg-white rounded-xl border border-gray-200 hover:border-blue-500 hover:shadow-md transition">
        <h2 class="text-lg font-semibold text-gray-900">{title}</h2>
        <p class="text-sm text-gray-500 mt-1">Open free tool &rarr;</p>
      </a>'''

post_cards = ""
for slug in posts:
    title = slug.replace("-", " ").title() + " — 2026 Guide"
    post_cards += f'''
      <a href="/blog/{slug}/index.html" class="block p-5 bg-white rounded-xl border border-gray-200 hover:border-emerald-500 hover:shadow-md transition">
        <span class="text-xs font-semibold uppercase tracking-wide text-emerald-600">Guide</span>
        <h3 class="text-base font-semibold text-gray-900 mt-1">{title}</h3>
        <p class="text-sm text-gray-500 mt-1">Read full guide &rarr;</p>
      </a>'''

blog_section = f'''
    <div class="mt-14">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-2xl font-bold text-gray-900">Guides &amp; Calculators Blog</h2>
        <a href="/blog/index.html" class="text-sm font-medium text-blue-600 hover:underline">View all guides &rarr;</a>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">{post_cards}
      </div>
    </div>''' if posts else ""

index_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Free Online Micro Tools &amp; Guides - Fast &amp; Privacy-First</title>
  <meta name="description" content="Free, fast, client-side online calculators, converters, and practical 2026 guides. No sign-up required." />
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen p-8">
  <div class="max-w-4xl mx-auto">
    <div class="flex items-center justify-between mb-2">
      <h1 class="text-3xl font-bold text-gray-900">Free Online Micro Tools</h1>
      <a href="/blog/index.html" class="text-sm font-semibold text-blue-600 hover:underline">Guides &amp; Blog &rarr;</a>
    </div>
    <p class="text-gray-600 mb-8">Fast, privacy-first browser calculators and practical guides. 100% client-side, no sign-up required.</p>
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">{tool_cards}
    </div>{blog_section}
  </div>
</body>
</html>'''

with open("index.html", "w", encoding="utf-8") as f:
    f.write(index_html)

# 2. blog/index.html 생성
os.makedirs(blog_dir, exist_ok=True)
blog_index_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Guides &amp; Articles - Free Online Micro Tools</title>
  <meta name="description" content="Practical 2026 guides on e-commerce fees, personal finance, and everyday calculations." />
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen p-8">
  <div class="max-w-4xl mx-auto">
    <a href="/" class="text-sm font-medium text-blue-600 hover:underline">&larr; All Tools</a>
    <h1 class="text-3xl font-bold text-gray-900 mt-3 mb-2">Guides &amp; Articles</h1>
    <p class="text-gray-600 mb-8">Step-by-step guides paired with our free interactive calculators.</p>
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">{post_cards if post_cards else '<p class="text-gray-500">New guides coming daily.</p>'}
    </div>
  </div>
</body>
</html>'''

with open(os.path.join(blog_dir, "index.html"), "w", encoding="utf-8") as f:
    f.write(blog_index_html)

# 3. sitemap.xml 생성 (도구 + 블로그 모두 포함)
urls = [
    f"  <url><loc>{BASE_URL}/</loc><lastmod>{today}</lastmod><priority>1.0</priority></url>",
    f"  <url><loc>{BASE_URL}/blog/index.html</loc><lastmod>{today}</lastmod><priority>0.9</priority></url>",
]
for slug in tools:
    urls.append(f"  <url><loc>{BASE_URL}/tools/{slug}/index.html</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")
for slug in posts:
    urls.append(f"  <url><loc>{BASE_URL}/blog/{slug}/index.html</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")

sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write(sitemap)

# 4. robots.txt 생성
with open("robots.txt", "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n")

print(f"[+] Updated site with {len(tools)} tools and {len(posts)} blog posts.")
