#!/usr/bin/env python3
"""Build the English single-page source from src/index.html plus the English sources in i18n/en/.

Per part: i18n/en/parts/<part>.json (summaries, outlines, glossary, tooltip
figures; set "translated": true when the part is done). Names, titles, subtitles,
troubles: i18n/en/meta.json. Interface strings: i18n/en/ui.json.
Translated chapters: i18n/en/bodies/<id>.html. Use <!--SVG n | 日本語=>English | ...-->
to reuse the n-th SVG of the Japanese chapter with its text labels replaced. In them, <div class="frame"></div>
is filled with the matching video frame from the Japanese chapter (in order), and
href="@IMG" with the matching embedded image. Chapters without a translation show
a note linking to the Japanese chapter.
Normally run through tools/build.py, which writes the multipage site.
Run alone: python3 tools/build_en.py OUT.html
"""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = os.path.join(ROOT, "i18n", "en")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srcdoc import load_ja
s = load_ja()
meta = json.load(open(os.path.join(I, "meta.json"), encoding="utf-8"))
ui = json.load(open(os.path.join(I, "ui.json"), encoding="utf-8"))
# per-part files: i18n/en/parts/<part>.json = {translated, articles:{id:{summary,outline}}, glossary:[...], tipfigs:{id:[[ja,en]]}}
P = {}
for f in sorted(os.listdir(os.path.join(I, "parts"))):
    if f.endswith(".json"): P[f[:-5]] = json.load(open(os.path.join(I, "parts", f), encoding="utf-8"))
tips = {}
for d in P.values(): tips.update(d.get("tipfigs", {}))
for d in P.values():
    for aid, a in d.get("articles", {}).items(): meta["articles"].setdefault(aid, {}).update(a)
errors = []
def J(v): return json.dumps(v, ensure_ascii=False)

# 1. chapter bodies
def body(m):
    tid, ja = m.group(1), m.group(2)
    aid = tid[len("body-"):]
    f = os.path.join(I, "bodies", aid + ".html")
    if not os.path.exists(f):
        return ('<template id="%s">\n  <p class="tk">The English translation of this chapter is not ready yet. '
                '<a href="../#%s" hreflang="ja">Read it in Japanese</a>.</p>\n</template>' % (tid, aid))
    en = open(f, encoding="utf-8").read()
    frames = re.findall(r'<div class="frame">.*?</div>', ja, re.S)
    n = en.count('<div class="frame"></div>')
    if n != len(frames): errors.append("%s: %d frames in English, %d in Japanese" % (aid, n, len(frames)))
    for fr in frames: en = en.replace('<div class="frame"></div>', fr, 1)
    svgs = re.findall(r'<svg\b.*?</svg>', ja, re.S)
    def svg(m2):
        k = int(m2.group(1)) - 1
        if k >= len(svgs): errors.append("%s: no SVG %d" % (aid, k + 1)); return ""
        out = svgs[k]
        for pair in m2.group(2).split("|")[1:]:
            j, e = [x.strip() for x in pair.split("=>")]
            if ">%s<" % j not in out: errors.append("%s: SVG %d has no text %s" % (aid, k + 1, j))
            out = out.replace(">%s<" % j, ">%s<" % e)
        return out
    en = re.sub(r'<!--SVG (\d+)(.*?)-->', svg, en, flags=re.S)
    left = re.sub(r'href="data:[^"]+"', '', en)
    left = re.sub(r'<div class="frame">.*?</div>', '', left, flags=re.S)
    left = re.sub(r'<span lang="ja">.*?</span>', '', left)
    jp = re.findall(r'[^<>\n]{0,20}[\u3040-\u30ff\u4e00-\u9fff][^<>\n]{0,20}', left)
    if jp: errors.append("%s: Japanese left: %s" % (aid, " / ".join(jp[:5])))
    imgs = re.findall(r'href="(data:image/[^"]+)"', ja)
    if en.count('href="@IMG"') != len(imgs): errors.append("%s: image count differs" % aid)
    for im in imgs: en = en.replace('href="@IMG"', 'href="%s"' % im, 1)
    return '<template id="%s">%s</template>' % (tid, en)
s = re.sub(r'<template id="(body-[^"]+)">(.*?)</template>', body, s, flags=re.S)

# 1b. site pages (about, privacy): i18n/en/pages/<id>.html, required
def page(m):
    pid = m.group(1)[len("page-"):]
    f = os.path.join(I, "pages", pid + ".html")
    if not os.path.exists(f): errors.append("no English page: " + pid); return m.group(0)
    return '<template id="%s">\n%s</template>' % (m.group(1), open(f, encoding="utf-8").read())
s = re.sub(r'<template id="(page-[^"]+)">(.*?)</template>', page, s, flags=re.S)

# 2. PARTS / TROUBLES / GLOSSARY (first <script>)
i0 = s.index("var PARTS ="); i1 = s.index("var TROUBLES="); i2 = s.index("var GLOSSARY="); i3 = s.index("</script>", i2)
parts, troubles = s[i0:i1], s[i1:i2]
translated = set(k for k, d in P.items() if d.get("translated"))
cur_part = [None]
def setkey(line, k, v):
    pat = r'\b%s:(?:"(?:[^"\\]|\\.)*"|\[[^\]]*\])' % k
    if v is None: return re.sub(r',?' + pat, '', line, count=1)
    if re.search(pat, line): return re.sub(pat, lambda _: k + ":" + J(v), line, count=1)
    return line
out = []
for line in parts.split("\n"):
    m = re.match(r'\s*\{id:"([^"]+)"', line)
    if m:
        i = m.group(1)
        if i in meta["parts"]:
            cur_part[0] = i
            for k, v in meta["parts"][i].items(): line = setkey(line, k, v)
        elif i in meta["groups"]:
            for k, v in meta["groups"][i].items(): line = setkey(line, k, v)
        elif i in meta["articles"]:
            a = meta["articles"][i]
            for k, v in a.items(): line = setkey(line, k, v)
            # Untranslated parts: hide the Japanese summary and outline, unless this
            # chapter already has its own English ones (genres are translated per genre).
            if cur_part[0] not in translated:
                if "summary" not in a: line = setkey(line, "summary", "")
                if "outline" not in a: line = setkey(line, "outline", None)
        else:
            errors.append("no English meta for " + i)
    out.append(line)
parts = "\n".join(out)
qs = re.findall(r'q:"[^"]*"', troubles)
if len(qs) != len(meta["troubles"]): errors.append("troubles count differs")
for q, e in zip(qs, meta["troubles"]): troubles = troubles.replace(q, "q:" + J(e), 1)
order = [m.group(1) for m in re.finditer(r'\n \{id:"([^"]+)"', parts)]
ents = []
for k in sorted(P, key=lambda k: order.index(k) if k in order else 99): ents += P[k].get("glossary", [])
gloss = "var GLOSSARY=[\n" + ",\n".join(" " + J(e) for e in ents) + "\n];\n"
s = s[:i0] + parts + troubles + gloss + s[i3:]

# 3. tooltip figures
for tid, pairs in tips.items():
    m = re.search(r'<template id="%s">.*?</template>' % tid, s, re.S)
    t = m.group(0)
    for a, b in pairs:
        if a not in t: errors.append("tipfig %s: not found: %s" % (tid, a))
        t = t.replace(a, b)
    s = s[:m.start()] + t + s[m.end():]

# 4. interface strings
for a, b in ui:
    if a not in s: errors.append("ui not found: " + a)
    s = s.replace(a, b)

# 5. language switch and asset paths
old = 'var LANG={cur:"ja",other:"en/"};'
if old not in s: errors.append("language switch not found")
s = s.replace(old, 'var LANG={cur:"en",other:"../"};')
for attr in ("src", "href", "poster"):
    s = s.replace(attr + '="img/', attr + '="../img/')

if errors:
    print("\n".join(errors)); sys.exit(1)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "src", "en.html")
open(out, "w", encoding="utf-8").write(s)
