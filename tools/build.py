#!/usr/bin/env python3
"""Build the multipage site from src/ (Japanese: index.html + chapters/<id>.html) and i18n/en/ (English).

    python3 tools/build.py

Writes, at the repository root (served by GitHub Pages):
  index.html, <id>/index.html          Japanese pages (home, parts, genres, chapters,
                                       troubles, glossary, about, privacy)
  en/index.html, en/<id>/index.html    the same pages in English
  assets/site-ja.css, assets/site-en.css, assets/ja.js, assets/en.js, assets/search-ja.json, assets/search-en.json
  404.html, sitemap.xml, robots.txt
Generated files are listed in tools/generated.txt; the next build removes them first.
Edit src/index.html, src/chapters/ and i18n/en/, never the generated files.

Each page carries its own title, description, canonical URL, hreflang, OGP and
JSON-LD, and its content as plain HTML. The page script (assets/<lang>.js) then
adds the glossary tooltips, the video controls and the table of contents.
Needs python3 and node (no packages).
"""
import hashlib, html, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://movienote.net"
OG_IMAGE = {"ja": SITE + "/img/og/ogp-1.png", "en": SITE + "/img/og/ogp-en-1.png"}
MANIFEST = os.path.join(ROOT, "tools", "generated.txt")
LANGS = {"ja": {"base": "/", "locale": "ja_JP"}, "en": {"base": "/en/", "locale": "en_US"}}
SPECIAL = ["troubles", "glossary", "about", "privacy"]


def read(p):
    return open(p, encoding="utf-8").read()


def write(rel, text, written):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)
    written.append(rel)


def strip_tags(s):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def short(s, n):
    s = s.strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def vhash(text):
    return hashlib.sha1(text.encode()).hexdigest()[:10]


def esc(s):
    return html.escape(s, quote=True)


# ---------- 1. the two single-page sources ----------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srcdoc import load_ja
src_ja = load_ja()
tmp = tempfile.mkdtemp()
r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_en.py"), os.path.join(tmp, "en.html")],
                   capture_output=True, text=True)
if r.returncode:
    print(r.stdout + r.stderr); sys.exit(1)
src_en = read(os.path.join(tmp, "en.html"))


def parse(doc):
    d = {}
    d["lang"] = re.search(r'<html lang="([^"]+)"', doc).group(1)
    head = doc[doc.index("<head>") + 6: doc.index("<style>")]
    d["title"] = html.unescape(re.search(r"<title>(.*?)</title>", head).group(1))
    head = re.sub(r"<title>.*?</title>\n?", "", head)
    head = re.sub(r'(href|src)="(\.\./)?img/', r'\1="/img/', head)
    d["head"] = head.strip()
    d["css"] = doc[doc.index("<style>") + 7: doc.index("</style>")]
    d["after_style"] = doc[doc.index("</style>") + 8: doc.index("</head>")].strip()  # analytics
    tpl = dict(re.findall(r'<template id="([^"]+)">(.*?)</template>', doc, re.S))
    d["bodies"] = {k: v for k, v in tpl.items() if k.startswith("body-")}
    d["pages"] = {k: v for k, v in tpl.items() if k.startswith("page-")}
    d["tipfigs"] = {k: v for k, v in tpl.items() if k.startswith("tipfig-")}
    scripts = re.findall(r"<script>(.*?)</script>", doc[doc.index("<body>"):], re.S)
    if len(scripts) != 2:
        raise SystemExit("expected 2 scripts in the body, found %d" % len(scripts))
    d["data"], d["site"] = scripts
    return d


def fix_links(h, base):
    """Links inside chapter text: #cg-3 -> /cg-3/ (or /en/cg-3/), img/ -> /img/."""
    h = re.sub(r'href="(?:\.\./)?#([a-z0-9-]+)"',
               lambda m: 'href="%s"' % ((base if not m.group(0).startswith('href="../') else "/") +
                                        ("" if m.group(1) == "top" else m.group(1) + "/")), h)
    h = re.sub(r'(src|href|poster)="(?:\.\./)?img/', r'\1="/img/', h)
    return add_alt(h)


def add_alt(h):
    """Images in figures get alt text from the figure's label and their own caption label."""
    def fig(m):
        label = html.unescape(m.group(1))
        def img(mi):
            lb = re.search(r'<span class="lb">(.*?)</span>', h2[mi.end():mi.end() + 300])
            t = label + ("：" if re.search(r"[\u3040-\u9fff]", label) else ": ") + strip_tags(lb.group(1)) if lb else label
            return mi.group(0).replace('alt=""', 'alt="%s"' % esc(t), 1)
        h2 = m.group(0)
        return re.sub(r'<img [^>]*alt=""[^>]*>', img, h2)
    return re.sub(r'<figure [^>]*aria-label="([^"]*)"[^>]*>.*?</figure>', fig, h, flags=re.S)


# ---------- 2. render every page with the page script (node) ----------
def prerender(d, routes):
    inp = {"data": d["data"], "site": d["site"], "routes": routes,
           "bodies": {k: strip_tags(v) for k, v in d["bodies"].items()},
           "pages": {k: fix_links(v, LANGS[d["lang"]]["base"]) for k, v in d["pages"].items()}}
    fi, fo = os.path.join(tmp, "in.json"), os.path.join(tmp, "out.json")
    json.dump(inp, open(fi, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run(["node", os.path.join(ROOT, "tools", "prerender.js"), fi, fo], capture_output=True, text=True)
    if r.returncode:
        print(r.stdout + r.stderr); sys.exit(1)
    return json.load(open(fo, encoding="utf-8"))


ja, en = parse(src_ja), parse(src_en)
# routes come from the Japanese data
probe = prerender(ja, [])
ROUTES = ["top"] + [p["id"] for p in probe["parts"]] + [g["id"] for g in probe["groups"]] + \
         [a["id"] for a in probe["flat"]] + SPECIAL
ids = set(ROUTES)
if len(ids) != len(ROUTES):
    raise SystemExit("duplicate page ids")


def url(lang, pid):
    return SITE + LANGS[lang]["base"] + ("" if pid == "top" else pid + "/")


# ---------- 3. assets ----------
old = read(MANIFEST).split() if os.path.exists(MANIFEST) else []
for rel in old:
    p = os.path.join(ROOT, rel)
    if os.path.isfile(p):
        os.remove(p)
for rel in sorted(set(os.path.dirname(x) for x in old), key=len, reverse=True):
    p = os.path.join(ROOT, rel)
    if rel and os.path.isdir(p) and not os.listdir(p):
        os.rmdir(p)
written = []


# ---------- 4. pages ----------
HOME_REDIRECT = ('<script>(function(){var h=location.hash.slice(1),R=%s;'
                 'if(R.indexOf(h)>=0)location.replace("%%s"+h+"/")})()</script>')
INTRO = ('<script>try{if(!sessionStorage.getItem("mqHome")){sessionStorage.setItem("mqHome","1");'
         'document.currentScript.previousElementSibling.classList.add("intro")}}catch(e){}</script>')


def build_lang(d, other):
    lang, base = d["lang"], LANGS[d["lang"]]["base"]
    out = prerender(d, ROUTES + ["404"])
    flat = {a["id"]: a for a in out["flat"]}
    parts = {p["id"]: p for p in out["parts"]}
    groups = {g["id"]: g for g in out["groups"]}
    site_name, site_sub = d["title"].split(" — ", 1) if " — " in d["title"] else (d["title"], "")
    sep = "｜" if lang == "ja" else " | "

    css = d["css"].strip() + "\n"
    write("assets/site-%s.css" % lang, css, written)
    css_url = "/assets/site-%s.css?v=%s" % (lang, vhash(css))

    # search index and page script
    search = {a["id"]: a["index"] for a in out["flat"]}
    sj = json.dumps(search, ensure_ascii=False, separators=(",", ":"))
    write("assets/search-%s.json" % lang, sj, written)
    tip = {k: fix_links(v, base).strip() for k, v in d["tipfigs"].items()}
    js = (d["data"].strip() + "\nvar TIPFIG=" + json.dumps(tip, ensure_ascii=False) + ";\n"
          'var MQ_SEARCH="/assets/search-%s.json?v=%s";\n' % (lang, vhash(sj)) + d["site"].strip() + "\n")
    write("assets/%s.js" % lang, js, written)
    js_url = "/assets/%s.js?v=%s" % (lang, vhash(js))

    def first(tag, h):
        m = re.search(r"<%s\b[^>]*>(.*?)</%s>" % (tag, tag), h, re.S)
        return strip_tags(m.group(1)) if m else ""

    for pid in ROUTES + ["404"]:
        body = out["pages"][pid]
        crumbs = [(site_name, url(lang, "top"))]
        typ = "website"
        if pid == "top":
            title = d["title"]
            desc = first("p", body[body.index('<header class="band"'):])
            body = body.replace('<nav class="bars intro"', '<nav class="bars"', 1)
            body = re.sub(r'(<nav class="bars"[^>]*>.*?</nav>)', lambda m: m.group(1) + INTRO, body, count=1, flags=re.S)
        elif pid in flat:
            a = flat[pid]
            p = parts[a["part"]]
            title = "%s（%s）%s%s" % (a["title"], a["num"], sep, d["title"]) if lang == "ja" else \
                "%s (%s)%s%s" % (a["title"], a["num"], sep, d["title"])
            desc = a["summary"] or a["sub"]
            typ = "article"
            crumbs.append((p["label"], url(lang, p["id"])))
            if a["group"]:
                crumbs.append((groups[a["group"]]["title"], url(lang, a["group"])))
            crumbs.append((a["title"], url(lang, pid)))
            if a["pub"]:
                tb = d["bodies"].get(a["body"])
                if tb is None:
                    raise SystemExit("%s: no body template %s" % (pid, a["body"]))
                ph = '<article class="body" id="body"></article>'
                if body.count(ph) != 1:
                    raise SystemExit("%s: body placeholder not found" % pid)
                body = body.replace(ph, '<article class="body" id="body">' + fix_links(tb, base) + "</article>")
        elif pid in parts:
            p = parts[pid]
            title = p["label"] + sep + d["title"]
            desc = p["desc"]
            crumbs.append((p["label"], url(lang, pid)))
        elif pid in groups:
            g = groups[pid]
            p = parts[g["part"]]
            title = g["title"] + sep + d["title"]
            desc = g["summary"]
            crumbs += [(p["label"], url(lang, p["id"])), (g["title"], url(lang, pid))]
        else:
            h1 = first("h1", body)
            title = h1 + sep + d["title"]
            m = re.search(r"</h1>(.*)", body, re.S)
            desc = first("p", m.group(1)) if m else ""
            if pid != "404":
                crumbs.append((h1, url(lang, pid)))
        desc = short(desc, 160)

        head = ['<meta charset="utf-8">'] + [l for l in d["head"].split("\n") if 'charset=' not in l]
        head.append("<title>%s</title>" % esc(title))
        if desc:
            head.append('<meta name="description" content="%s">' % esc(desc))
        if pid != "404":
            head.append('<link rel="canonical" href="%s">' % url(lang, pid))
            for l2 in ("ja", "en"):
                head.append('<link rel="alternate" hreflang="%s" href="%s">' % (l2, url(l2, pid)))
            head.append('<link rel="alternate" hreflang="x-default" href="%s">' % url("en", pid))
            og = [("og:type", typ), ("og:site_name", site_name + (" — " + site_sub if site_sub else "")),
                  ("og:title", title if pid == "top" else title.split(sep)[0]), ("og:description", desc),
                  ("og:url", url(lang, pid)), ("og:image", OG_IMAGE[lang]), ("og:image:width", "1200"),
                  ("og:image:height", "630"), ("og:locale", LANGS[lang]["locale"]),
                  ("og:locale:alternate", LANGS[other]["locale"])]
            head += ['<meta property="%s" content="%s">' % (k, esc(v)) for k, v in og]
            head.append('<meta name="twitter:card" content="summary_large_image">')
            ld = []
            if pid == "top":
                ld.append({"@context": "https://schema.org", "@type": "WebSite", "name": site_name,
                           "alternateName": d["title"], "url": url(lang, "top"), "inLanguage": lang,
                           "description": desc})
            else:
                ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
            if typ == "article":
                ld.append({"@context": "https://schema.org", "@type": "Article", "headline": flat[pid]["title"],
                           "description": desc, "inLanguage": lang, "url": url(lang, pid), "image": OG_IMAGE[lang],
                           "isPartOf": {"@type": "WebSite", "name": site_name, "url": url(lang, "top")},
                           "publisher": {"@type": "Organization", "name": site_name, "url": SITE + "/"}})
            for x in ld:
                head.append('<script type="application/ld+json">%s</script>' %
                            json.dumps(x, ensure_ascii=False).replace("</", "<\\/"))
        if pid == "top":
            redirect = [r for r in ROUTES if r != "top"]
            head.insert(1, HOME_REDIRECT.replace("%%s", base) % json.dumps(redirect))
        head.append('<link rel="stylesheet" href="%s">' % css_url)
        if d["after_style"]:
            head.append(d["after_style"])
        page = ('<!DOCTYPE html>\n<!-- 自動生成ファイル。直すときは src/（章の本文は src/chapters/、英語は i18n/en/）を編集して python3 tools/build.py -->\n'
                '<html lang="%s">\n<head>\n%s\n</head>\n<body data-page="%s">\n<div id="app">%s</div>\n'
                '<script src="%s"></script>\n</body>\n</html>\n') % (lang, "\n".join(head), pid, body, js_url)
        if pid == "404":
            if lang == "ja":
                page = page.replace("</article>", '<p lang="en">Page not found. <a href="/en/">Go to the English top page</a>.</p></article>', 1)
                write("404.html", page, written)
            continue
        write(base.lstrip("/") + ("" if pid == "top" else pid + "/") + "index.html", page, written)


build_lang(ja, "en")
build_lang(en, "ja")

# ---------- 5. sitemap, robots ----------
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for pid in ROUTES:
    for lang in ("ja", "en"):
        sm.append("  <url><loc>%s</loc>" % url(lang, pid) +
                  "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l, url(l, pid)) for l in ("ja", "en")) +
                  '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>' % url("en", pid))
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n", written)
# Not open to search engines yet. When going public: remove the noindex meta from
# src/index.html and switch ROBOTS_OPEN to True (see 設計メモ「マルチページ化」).
ROBOTS_OPEN = False
robots = ("User-agent: *\nAllow: /\n" if ROBOTS_OPEN else "User-agent: *\nDisallow: /\n") + "\nSitemap: %s/sitemap.xml\n" % SITE
write("robots.txt", robots, written)

open(MANIFEST, "w", encoding="utf-8").write("\n".join(sorted(written)) + "\n")
shutil.rmtree(tmp)
print("wrote %d files (%d pages per language)" % (len(written), len(ROUTES)))
