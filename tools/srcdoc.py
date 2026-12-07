"""Read the Japanese source: src/index.html with each chapter body taken from src/chapters/<id>.html.

src/index.html holds the head, styles, scripts, glossary figures and site pages; every chapter is
a placeholder <template id="body-<id>" data-src="chapters/<id>.html"></template>.
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_ja():
    s = open(os.path.join(ROOT, "src", "index.html"), encoding="utf-8").read()

    def fill(m):
        f = os.path.join(ROOT, "src", m.group(2))
        if not os.path.exists(f):
            raise SystemExit("missing chapter file: src/" + m.group(2))
        return '<template id="%s">\n%s</template>' % (m.group(1), open(f, encoding="utf-8").read())
    return re.sub(r'<template id="([^"]+)" data-src="([^"]+)"></template>', fill, s)
