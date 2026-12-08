import os

tools_dir = "tools"
tools = sorted([d for d in os.listdir(tools_dir) if os.path.isdir(os.path.join(tools_dir, d))])

cards = ""
for slug in tools:
    title = slug.replace("-", " ").title()
    cards += f'''
      <a href="/tools/{slug}/index.html" class="block p-6 bg-white rounded-xl border border-gray-200 hover:border-blue-500 hover:shadow-md transition">
        <h2 class="text-lg font-semibold text-gray-900">{title}</h2>
        <p class="text-sm text-gray-500 mt-1">Open tool &rarr;</p>
      </a>'''

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Free Online Micro Tools</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen p-8">
  <div class="max-w-4xl mx-auto">
    <h1 class="text-3xl font-bold text-gray-900 mb-2">Free Online Micro Tools</h1>
    <p class="text-gray-600 mb-8">Fast, privacy-first browser tools. No sign-up required.</p>
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">{cards}
    </div>
  </div>
</body>
</html>'''

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"[+] Updated index.html with {len(tools)} tools.")
