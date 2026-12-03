#!/usr/bin/env python3
"""Builds the VoxelMon site's home page and news pages from posts/*.md.

A post is a file posts/YYYY-MM-DD-some-name.md:

    ---
    title: VoxelMon 0.3.2 is here
    tag: Update
    image: images/shot1.jpg
    summary: One line for the list.
    ---
    Paragraphs, ## headings, - lists, **bold** and [links](https://...).

Run `python3 build.py`; it writes index.html, blog.html and blog-<name>.html.
The privacy policy and terms of service are separate pages and are left alone.
"""
import datetime
import html
import math
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
DISCORD = "https://discord.gg/B8APARzxCp"
SERVER_GUIDE = "https://karagra.github.io/voxelmon-server/"
DOWNLOADS = "https://github.com/Karagra/voxelmon-server/releases"
EMAIL = "playkgamingnetwork@gmail.com"
BUG_REPORTS = "https://github.com/Karagra/voxelmon-issues/issues/new/choose"
HOME_POSTS = 3


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)


def markdown(body: str) -> str:
    out, para, items = [], [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in body.splitlines():
        line = line.rstrip()
        if not line:
            flush()
        elif line.startswith("## "):
            flush()
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:])
        elif items and line.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return "\n".join(out)


def load_posts():
    posts = []
    for path in sorted((ROOT / "posts").glob("*.md"), reverse=True):
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})-(.+)\.md$", path.name)
        if not m:
            raise SystemExit(f"{path.name}: name it YYYY-MM-DD-some-name.md")
        text = path.read_text(encoding="utf-8")
        head, body = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S).groups()
        meta = dict(line.split(": ", 1) for line in head.splitlines() if ": " in line)
        for key in ("title", "tag", "image", "summary"):
            if key not in meta:
                raise SystemExit(f"{path.name}: missing '{key}:'")
        date = datetime.date(int(m[1]), int(m[2]), int(m[3]))
        words = len(re.findall(r"\w+", body))
        posts.append({**meta, "slug": m[4], "date": date, "body": body,
                      "when": f"{date:%B} {date.day}, {date.year}",
                      "read": f"{max(1, math.ceil(words / 200))} min read"})
    return posts


CSP = ("script-src 'self' 'unsafe-inline'; script-src-attr 'none'; object-src 'none'; base-uri 'none'; "
       "form-action 'none'; img-src 'self' data:; font-src 'self'; upgrade-insecure-requests")
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%23102c42'/%3E"
           "%3Cpath d='M32 6 56 19v26L32 58 8 45V19Z' fill='%230983b0' stroke='%2300ddf2' stroke-width='3'/%3E%3Cpath d='M8 19 32 32 56 19 32 6Z' fill='%2336e6f5'/%3E"
           "%3Cpath d='M8 19 32 32v26L8 45Z' fill='%2309a9d0'/%3E%3C/svg%3E")
CUBE = ('<svg class="cube-logo" viewBox="0 0 48 48" aria-hidden="true"><path d="M24 3 43 13v22L24 46 5 35V13Z" fill="#003455" stroke="#13d8f1" stroke-width="2"/>'
        '<path d="M5 13 24 24 43 13 24 3Z" fill="#34e3f4"/><path d="M5 13 24 24v22L5 35Z" fill="#0aa9d0"/><path d="M43 13 24 24v22l19-11Z" fill="#0877a5"/>'
        '<path d="M5 13 24 24 43 13" fill="none" stroke="#a5faff" stroke-width="1.5"/></svg>')


def page(title: str, description: str, body_class: str, on: str, main: str, sheets=(), scripts=()) -> str:
    def nav(name, href, label):
        current = ' aria-current="page"' if on == name else ""
        return f'<a href="{href}"{current}><span>{label}</span></a>'

    divider = '<span class="nav-divider" aria-hidden="true">|</span>'
    links = divider.join([nav("home", "index.html", "Home"), nav("news", "blog.html", "News"),
                          nav("gallery", "gallery.html", "Gallery"), f'<a href="{SERVER_GUIDE}"><span>Servers</span></a>'])
    extra = "".join(f'<link rel="stylesheet" href="{s}">' for s in sheets)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{html.escape(CSP)}"><meta name="referrer" content="no-referrer"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(description)}"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="motion.css"><link rel="icon" type="image/svg+xml" href="{FAVICON}">{extra}<link rel="stylesheet" href="depth.css"><link rel="preload" href="assets/jersey-10-400.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="responsive.css"><link rel="stylesheet" href="extra.css"></head><body class="{body_class}"><a class="skip-link" href="#main-content">Skip to content</a><header class="site-header modern-header"><div class="shell header-inner"><a class="logo" href="index.html" aria-label="VoxelMon home">{CUBE}Voxel<em>Mon</em></a><button class="menu-toggle" type="button" aria-label="Open navigation" aria-controls="main-navigation" aria-expanded="false"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 5h14M3 10h14M3 15h14"/></svg><span>Menu</span></button><nav id="main-navigation" class="nav" aria-label="Main navigation">{links}</nav><div class="header-actions"><a class="discord-link" href="{DISCORD}" target="_blank" rel="noopener noreferrer" aria-label="Join VoxelMon on Discord (opens in a new tab)" title="Join Discord"><img src="assets/discord-icon.svg" alt="" width="30" height="24"></a><a class="github-link" href="{BUG_REPORTS}" target="_blank" rel="noopener noreferrer" aria-label="Report a bug on GitHub (opens in a new tab)" title="Report a bug"><img src="assets/github-icon.svg" alt="" width="29" height="29"></a></div></div></header>{main}<footer class="site-footer"><div class="shell footer-inner"><a class="logo" href="index.html">{CUBE}Voxel<em>Mon</em></a><nav class="footer-links" aria-label="Footer"><a href="blog.html">News</a><a href="{SERVER_GUIDE}">Server guide</a><a href="{DOWNLOADS}">Server downloads</a><a href="privacy-policy.html">Privacy policy</a><a href="terms-of-service.html">Terms of service</a><a href="{BUG_REPORTS}">Report a bug</a><a href="mailto:{EMAIL}">Contact</a></nav><small>&copy; {datetime.date.today().year} K-Gaming Network &middot; Creature models by MeshTint, remade by Aga and Gaus Creations.</small></div></footer><script src="site.js" defer></script><script src="motion.js" defer></script>{"".join(f'<script src="{j}" defer></script>' for j in scripts)}</body></html>
"""


def post_list(posts) -> str:
    rows = []
    for p in posts:
        rows.append(f'<article class="journal-entry"><a class="journal-link" href="blog-{p["slug"]}.html"><div class="journal-image"><img src="{p["image"]}" alt="" loading="lazy" decoding="async"></div>'
                    f'<div class="journal-copy"><div class="journal-title-line"><h3>{inline(p["title"])}</h3><time datetime="{p["date"]}">{p["when"]}</time></div>'
                    f'<p>{inline(p["summary"])}</p><div class="journal-footer"><div class="journal-details"><span class="journal-category">{inline(p["tag"])}</span></div></div></div></a></article>')
    return '<div class="journal-feed">' + "".join(rows) + "</div>"


GALLERY = [
    ("snow-village-night", "A snowy village at night"),
    ("village-plaza", "A village plaza on a sunny day"),
    ("coral-reef-low", "Swimming over a coral reef"),
    ("forest-trees", "Under the trees in a forest"),
    ("ruin-meadow", "An old ruin in a meadow"),
    ("dungeon-corridor", "A dungeon corridor"),
    ("dungeon-boss-hall", "A dungeon boss hall"),
]


def home(posts) -> str:
    latest = posts[0]
    mascot = ('<img class="hero-mascot" src="assets/voxelmon-logo.webp" alt="VoxelMon&#8217;s wolf mascot holding a cyan VM cube" width="1254" height="1254" decoding="async" '
              'srcset="assets/voxelmon-logo-320.webp 320w, assets/voxelmon-logo-640.webp 640w, assets/voxelmon-logo-960.webp 960w, assets/voxelmon-logo.webp 1254w" '
              'sizes="(max-width:600px) 88px, (max-width:1474px) 19vw, 280px">')
    def platform(icon, cls, w, h, name, soon=False):
        tag = '<span class="platform-soon">Coming soon</span>' if soon else ""
        return f'<li><span class="platform-brand platform-brand-icon"><img class="platform-icon {cls}" src="assets/{icon}" alt="" width="{w}" height="{h}"><span>{name}{tag}</span></span></li>'
    platforms = (platform("meta-icon.svg", "icon-meta", 43, 29, "Meta Quest") + platform("pico-icon.svg", "icon-pico", 32, 32, "PICO")
                 + platform("steam-frame-icon.svg", "icon-frame", 31, 34, "Steam Frame", True) + platform("steamvr-icon.svg", "icon-steamvr", 39, 39, "SteamVR", True))
    splash = ('<section class="splash" aria-labelledby="home-title"><picture class="hero-landscape" aria-hidden="true"><img src="assets/banner.jpg" alt="" width="1920" height="1080" fetchpriority="high" decoding="async"></picture>'
              f'<div class="splash-shade"></div><div class="splash-center"><div class="splash-brand">{mascot}<div class="hero-wordmark"><h1 id="home-title">Voxel<span>Mon</span></h1>'
              '<p class="hero-vr-label">Catch, train and battle Voxelmon in VR.</p></div></div>'
              f'<a class="hero-news" href="blog-{latest["slug"]}.html"><span class="hero-news-tag">New</span><span>{inline(latest["title"])}</span><span aria-hidden="true">&#8594;</span></a>'
              f'<div class="platform-lineup" aria-label="Platforms"><ul class="platform-list">{platforms}</ul></div></div></section>')
    journal = ('<section class="blog-section journal-section" id="news" aria-labelledby="news-title"><div class="shell news-board"><div class="journal-heading">'
               '<h2 id="news-title" class="section-title">Latest news</h2><a class="all-posts-link" href="blog.html">All news <span aria-hidden="true">&#8594;</span></a></div>'
               f'{post_list(posts[:HOME_POSTS])}</div></section>')
    server = ('<section class="server-band" aria-labelledby="server-title"><img class="server-band-image" src="assets/gallery/snow-village-night.jpg" alt="" aria-hidden="true" loading="lazy" decoding="async">'
              '<div class="shell server-band-inner"><h2 id="server-title" class="section-title">Run your own server</h2>'
              '<p>Host a VoxelMon world on your own PC, a rented server or Docker. It stays online when you log off, so your friends can drop in any time. Plugins and content packs let you change how it plays.</p>'
              f'<div class="panel-buttons"><a class="panel-button" href="{SERVER_GUIDE}">Server guide</a><a class="panel-button quiet" href="{DOWNLOADS}">Download</a></div></div></section>')
    return f'<main id="main-content">{splash}{journal}{server}</main>'


def main():
    posts = load_posts()
    for old in ROOT.glob("blog*.html"):
        old.unlink()
    (ROOT / "index.html").write_text(page("Home | VoxelMon", "Catch, train and battle Voxelmon in a world of blocks. A VR game for Meta Quest and PICO.",
                                          "home-page", "home", home(posts)), encoding="utf-8")
    archive = ('<main id="main-content" class="blog-archive"><div class="shell"><header class="page-head"><h1>News</h1></header>'
               f'{post_list(posts)}</div></main>')
    (ROOT / "blog.html").write_text(page("News | VoxelMon", "VoxelMon news and updates.", "interior-page blog-page", "news",
                                         archive, ["interior.css"]), encoding="utf-8")
    tiles = "".join(f'<a class="gallery-tile" href="assets/gallery/{n}.jpg" data-caption="{a}"><img src="assets/gallery/{n}-thumb.jpg" alt="{a}" loading="lazy" decoding="async" width="800" height="450"></a>' for n, a in GALLERY)
    gallery = ('<main id="main-content" class="blog-archive"><div class="shell"><header class="page-head"><h1>Gallery</h1></header>'
               f'<div class="gallery-grid">{tiles}</div></div></main>')
    (ROOT / "gallery.html").write_text(page("Gallery | VoxelMon", "Pictures from VoxelMon.", "interior-page blog-page", "gallery", gallery, ["interior.css"], ["gallery.js"]), encoding="utf-8")
    for p in posts:
        article = (f'<main id="main-content" class="article-main"><article class="article-wrap"><header class="article-heading"><a class="back-link" href="blog.html">&#8592; News</a>'
                   f'<div class="article-meta"><span class="article-category">{inline(p["tag"])}</span><div class="article-date"><time datetime="{p["date"]}">{p["when"]}</time><span>{p["read"]}</span></div></div>'
                   f'<h1>{inline(p["title"])}</h1><p class="article-lead">{inline(p["summary"])}</p></header><img class="article-image" src="{p["image"]}" alt="" decoding="async">'
                   f'<div class="article-text">{markdown(p["body"])}<a class="article-next" href="blog.html">All news<span aria-hidden="true">&#8594;</span></a></div></article></main>')
        (ROOT / f"blog-{p['slug']}.html").write_text(page(f"{p['title']} | VoxelMon", p["summary"], "article-page", "news", article, ["article.css"]), encoding="utf-8")
    print(f"built the home page, the news and gallery pages and {len(posts)} post(s)")


if __name__ == "__main__":
    main()
