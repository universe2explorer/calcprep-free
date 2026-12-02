#!/usr/bin/env python3
"""Verify the generated site in dist/.

1. Counts generated HTML pages.
2. Re-runs a sample of every generator template through sympy (via
   generators.recompute_answer) and confirms the answers embedded in the
   practice pages match.
3. Checks every internal link (href/src) resolves to a generated file.

Exit code 0 = all checks pass.
"""
import json
import os
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generators  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")
SAMPLE_PER_TEMPLATE = 3


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.questions = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("href", "src"):
            if key in a:
                self.links.append(a[key])
        if tag == "div" and "data-template" in a:
            self.questions.append(a)


def collect_pages():
    pages = []
    for root, _, files in os.walk(DIST):
        for fn in files:
            if fn.endswith(".html"):
                pages.append(os.path.join(root, fn))
    return sorted(pages)


def main():
    if not os.path.isdir(DIST):
        print("dist/ not found — run build.py first")
        return 1
    pages = collect_pages()
    print(f"pages: {len(pages)} HTML files")

    # ---- link check + question harvest
    broken = []
    by_template = {}
    total_questions = 0
    for page in pages:
        parser = PageParser()
        with open(page, encoding="utf-8") as f:
            parser.feed(f.read())
        page_dir = os.path.dirname(page)
        for link in parser.links:
            if link.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = link.split("#")[0].split("?")[0]
            if not target:
                continue
            resolved = os.path.normpath(os.path.join(page_dir, target))
            if os.path.isdir(resolved):
                resolved = os.path.join(resolved, "index.html")
            if not os.path.isfile(resolved):
                broken.append(f"{os.path.relpath(page, DIST)} -> {link}")
        for q in parser.questions:
            total_questions += 1
            tpl = q["data-template"]
            by_template.setdefault(tpl, []).append(
                (page, json.loads(q["data-params"]), q["data-answer"],
                 q.get("data-correct"), q))
    print(f"questions embedded: {total_questions} across {len(by_template)} generator templates")
    print(f"broken internal links: {len(broken)}")
    for b in broken[:20]:
        print("  BROKEN:", b)

    # ---- answer re-verification (sample per template, all templates covered)
    checked = 0
    mismatches = []
    for tpl, items in sorted(by_template.items()):
        for page, params, embedded, _correct, _attrs in items[:SAMPLE_PER_TEMPLATE]:
            want = generators.recompute_answer(tpl, params)
            checked += 1
            if want != embedded:
                mismatches.append(
                    f"{tpl} {params}: page={os.path.relpath(page, DIST)} "
                    f"embedded={embedded!r} sympy={want!r}")
    print(f"answers re-verified against sympy: {checked} sampled "
          f"({SAMPLE_PER_TEMPLATE} per template x {len(by_template)} templates)")
    for m in mismatches[:20]:
        print("  MISMATCH:", m)

    # ---- MCQ integrity over ALL questions in the rendered HTML:
    # the choice at data-correct must be exactly the embedded answer.
    import re
    mcq_checked = 0
    mcq_bad = []
    label_re = re.compile(r'<label><input type="radio"[^>]*>\s*<span class="math">(.*?)</span></label>')
    for page in pages:
        with open(page, encoding="utf-8") as f:
            text = f.read()
        for chunk in text.split('<div class="q"')[1:]:
            m = re.search(r'data-correct="(\d+)"', chunk)
            if not m:
                continue
            ans = re.search(r'data-answer="([^"]*)"', chunk).group(1)
            labels = label_re.findall(chunk)
            mcq_checked += 1
            ci = int(m.group(1))
            if ci >= len(labels) or labels[ci] != ans:
                mcq_bad.append(f"{os.path.relpath(page, DIST)}: correct-index choice "
                               f"{labels[ci] if ci < len(labels) else '??'!r} != answer {ans!r}")
    print(f"MCQ rendered-choice integrity: {mcq_checked} checked, {len(mcq_bad)} bad")
    for b in mcq_bad[:10]:
        print("  MCQ BAD:", b)

    ok = not broken and not mismatches and not mcq_bad
    print("RESULT:", "ALL PASS" if ok else "FAILURES FOUND")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
