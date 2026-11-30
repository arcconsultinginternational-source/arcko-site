#!/usr/bin/env python3
"""Replace Arcko's homepage programme and journey sections. No Git writes."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import argparse
import os
import re
import subprocess
import tempfile

class HomepageSections(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.source = source
        self.line_starts = [0] + [m.end() for m in re.finditer("\n", source)]
        self.open_sections = []
        self.sections = []
        self.feed(source)
        self.close()

    def source_position(self):
        line, column = self.getpos()
        return self.line_starts[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if tag == "section":
            self.open_sections.append((self.source_position(), dict(attrs)))

    def handle_endtag(self, tag):
        if tag == "section" and self.open_sections:
            start, attrs = self.open_sections.pop()
            end = self.source.index(">", self.source_position()) + 1
            self.sections.append((start, end, attrs))

    def locate(self, label):
        matches = []
        for start, end, attrs in self.sections:
            words = re.sub("<[^>]*>", " ", self.source[start:end])
            if label in " ".join(words.upper().split()):
                matches.append((start, end, attrs))
        if not matches:
            raise SystemExit(f"Could not locate {label!r}. No edit made.")
        return min(matches, key=lambda item: item[1] - item[0])

COURSES = [
    ("3D Printing", "Design an object on screen, then hold the printed piece in your hand.",
     "A keychain of my own", "Draw its shape, add a hole for the ring, and print it. Does the ring fit where you planned?",
     '<path fill="#ddecaf" d="m6 18 24-13 25 13-25 14z"/><path fill="#80be2c" d="m6 18 24 14v25L6 44z"/><path fill="#bde0ff" d="m30 32 25-14v26L30 57z"/>'),
    ("Interactive Paper-Maker", "Fold, cut, and connect a circuit to bring a paper toy to life.",
     "A firefly that lights up", "Make a pair of paper wings. Where should the switch go so a friend can make the firefly glow?",
     '<path fill="#bde0ff" d="M29 41 3 12l24 7z"/><path fill="#ddecaf" d="m33 41 25-31-24 9z"/><ellipse fill="#80be2c" cx="31" cy="32" rx="6" ry="15"/><circle fill="#ffdf76" cx="31" cy="45" r="6"/>'),
    ("Digital Arts", "Draw characters on a tablet and use colour and expression to tell their stories.",
     "One character, two moods", "Draw a character who has found a surprise. Change the eyebrows and mouth. How does the story change?",
     '<rect fill="#bde0ff" x="4" y="12" width="43" height="37" rx="6"/><path fill="none" d="M11 38q6-17 11-7t11-5"/><path fill="#ddecaf" d="m35 35 16-26 6 4-16 26-9 5z"/>')
]

CSS = """
.ap-programme h2{color:#3477be}
.ap-core{padding:clamp(18px,3vw,32px);background:var(--blue,#489cf0);border-radius:30px 30px 12px 30px}
.ap-core .eyebrow{margin-bottom:8px}
.ap-programme h3{margin:0 0 4px}
.ap-cards,.ap-more{display:grid;gap:16px}
.ap-cards{grid-template-columns:repeat(3,minmax(0,1fr));align-items:start}
.ap-card,.ap-more article{padding:20px;background:white;border-radius:20px}
.ap-card h4{font:400 1.55rem/1.12 var(--heading,Jua),Arial,sans-serif;margin:8px 0}
.ap-card p,.ap-more p{margin:8px 0}
.ap-card summary{color:#285f94;font-weight:bold;cursor:pointer;padding:10px 0}
.ap-card summary:focus-visible{outline:3px solid #3477be;outline-offset:2px}
.ap-more{grid-template-columns:1fr 1fr;margin-top:18px}
.ap-more article{border:2px solid var(--green,#80be2c)}
.ap-more article+article{border-color:var(--blue,#489cf0)}
.ap-more ul{padding-left:21px;margin:8px 0 0}
@media(max-width:740px){.ap-cards,.ap-more{grid-template-columns:1fr}}
"""

def programme(section_id):
    cards = []
    for title, intro, project, activity, icon in COURSES:
        cards.append(f"""<article class="ap-card">
<svg aria-hidden="true" width="62" height="62" viewBox="0 0 62 62"><g stroke="#223225" stroke-width="2" stroke-linejoin="round">{icon}</g></svg>
<h4>{escape(title)}</h4><p>{escape(intro)}</p>
<details><summary>See a project</summary><p><strong>{escape(project)}</strong><br>{escape(activity)}</p></details>
</article>""")
    return f"""<section id="{escape(section_id, quote=True)}" class="wrap section ap-programme">
<h2>Our Programme</h2>
<p>A creative and design studio for ages 4–14. Start with what your child loves to do.</p>
<div class="ap-core"><p class="eyebrow">OUR CORE PROGRAMME</p>
<h3>Design &amp; Technology</h3><p>90-minute classes</p>
<div class="ap-cards">{''.join(cards)}</div></div>
<div class="ap-more">
<article><h3>Wellness for Kids</h3><p>60-minute classes</p>
<p>Give a feeling a colour, a voice, or a movement.</p>
<ul><li>Mindfulness arts</li><li>Storytelling and movement</li></ul></article>
<article><h3>Think &amp; Play</h3><p>60-minute classes</p>
<p>Plan the next move, make a choice, or get messy trying something new.</p>
<ul><li>Chess</li><li>Finance for kids</li><li>Craft club</li><li>Slime-making</li></ul></article>
</div></section>"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.home() / "Desktop/arcko-site")
    args = parser.parse_args()
    repo = args.repo.expanduser().resolve()
    page = repo / "index.html"
    if not page.is_file():
        raise SystemExit(f"Homepage missing: {page}")
    if subprocess.check_output(["git", "-C", str(repo), "status", "--porcelain", "--", "index.html"]).strip():
        raise SystemExit("index.html already has local edits. Review those before running this script.")
    src = page.read_bytes().decode("utf-8")
    if 'id="arcko-programme-styles"' in src:
        print("Programme update already applied.")
        return
    sections = HomepageSections(src)
    old = sections.locate("MANY WAYS TO GROW")
    journey = sections.locate("A JOURNEY WITH ARCKO")
    if max(old[0], journey[0]) < min(old[1], journey[1]):
        raise SystemExit("Unexpected overlapping sections. No edit made.")
    pid = old[2].get("id") or "programmes"
    jid = journey[2].get("id") or "learning-journey"
    for (start, end, _), replacement in sorted(
        [(old, programme(pid)), (journey, "")], key=lambda item: -item[0][0]
    ):
        src = src[:start] + replacement + src[end:]
    pattern = re.compile(r'''(<a\b[^>]*?\bhref\s*=\s*)(["'])#''' + re.escape(jid)
                         + r'''\2([^>]*>).*?</a>''', re.I | re.S)
    src = pattern.sub(lambda m: m[1] + '"#' + escape(pid, quote=True) + '"' + m[3]
                      + "Our Programme</a>", src)
    src, count = re.subn(r"</head\s*>", lambda m: '<style id="arcko-programme-styles">\n'
                         + CSS + "</style>\n" + m[0], src, count=1, flags=re.I)
    if count != 1 or src.count('class="ap-card"') != 3:
        raise SystemExit("Homepage validation failed. No edit made.")
    with tempfile.NamedTemporaryFile(dir=repo, delete=False) as temp:
        staging = Path(temp.name)
        temp.write(src.encode("utf-8"))
    try:
        staging.chmod(page.stat().st_mode & 0o777)
        os.replace(staging, page)
    finally:
        staging.unlink(missing_ok=True)
    print(f"Updated {page}. Review with: git -C '{repo}' diff -- index.html")

if __name__ == "__main__":
    main()
