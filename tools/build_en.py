#!/usr/bin/env python3
"""Build en/index.html from index.html plus the English sources in i18n/en/.

Translated chapters: i18n/en/bodies/<id>.html. In them, <div class="frame"></div>
is filled with the matching video frame from the Japanese chapter (in order), and
href="@IMG" with the matching embedded image. Chapters without a translation show
a note linking to the Japanese chapter.
Run: python3 tools/build_en.py
"""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = os.path.join(ROOT, "i18n", "en")
s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
meta = json.load(open(os.path.join(I, "meta.json"), encoding="utf-8"))
ui = json.load(open(os.path.join(I, "ui.json"), encoding="utf-8"))
tips = json.load(open(os.path.join(I, "tipfigs.json"), encoding="utf-8"))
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
    imgs = re.findall(r'href="(data:image/[^"]+)"', ja)
    if en.count('href="@IMG"') != len(imgs): errors.append("%s: image count differs" % aid)
    for im in imgs: en = en.replace('href="@IMG"', 'href="%s"' % im, 1)
    return '<template id="%s">%s</template>' % (tid, en)
s = re.sub(r'<template id="(body-[^"]+)">(.*?)</template>', body, s, flags=re.S)

# 2. PARTS / TROUBLES / GLOSSARY (first <script>)
i0 = s.index("var PARTS ="); i1 = s.index("var TROUBLES="); i2 = s.index("var GLOSSARY="); i3 = s.index("</script>", i2)
parts, troubles = s[i0:i1], s[i1:i2]
translated = set(meta["translated_parts"])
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
            if cur_part[0] not in translated:
                line = setkey(line, "summary", "")
                line = setkey(line, "outline", None)
        else:
            errors.append("no English meta for " + i)
    out.append(line)
parts = "\n".join(out)
qs = re.findall(r'q:"[^"]*"', troubles)
if len(qs) != len(meta["troubles"]): errors.append("troubles count differs")
for q, e in zip(qs, meta["troubles"]): troubles = troubles.replace(q, "q:" + J(e), 1)
gloss = open(os.path.join(I, "glossary.js"), encoding="utf-8").read().strip() + "\n"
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
s = s.replace('<a class="lang" href="en/" hreflang="en" onclick="this.href=\'en/\'+location.hash">English</a>',
              '<a class="lang" href="../" hreflang="ja" lang="ja" onclick="this.href=\'../\'+location.hash">日本語</a>')
for attr in ("src", "href", "poster"):
    s = s.replace(attr + '="img/', attr + '="../img/')

if errors:
    print("\n".join(errors)); sys.exit(1)
os.makedirs(os.path.join(ROOT, "en"), exist_ok=True)
open(os.path.join(ROOT, "en", "index.html"), "w", encoding="utf-8").write(s)
print("wrote en/index.html (%d bytes)" % len(s.encode()))
