# slug: a Chinese title

[`titles.txt`](titles.txt) has the title `台灣 AI 工具 2026`. From this folder:

```bash
uvx slug-twinread==0.1.2 --libs python-slugify,django --file titles.txt
```

**What differs:** python-slugify writes the Chinese characters in Latin letters and gives `tai-wan-ai-gong-ju-2026`. Django's `slugify` drops them and gives `ai-2026`.

**What goes wrong:** when a site changes its slug library, old links and search results lead to a 404 page. With Django, titles that differ only in their Chinese characters also get the same slug.

**Fix:** save the slug when the page is created instead of computing it from the title each time. If you change libraries, run both on your full list of titles and redirect every old URL whose slug changed.
