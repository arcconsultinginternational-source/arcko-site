#!/usr/bin/env python3
"""Update the Arcko homepage Why section. Requires only Python 3."""
import argparse
import os
import re
import tempfile
from pathlib import Path

SECTION = '''<section id="about" class="wrap section arcko-why">
  <p class="eyebrow">WHY ARCKO?</p>
  <h2>Growing up creative in a world of AI</h2>
  <p>As technology changes, children need space to think for themselves, make things they care about, and understand how they feel.</p>
  <div class="arcko-why-icons">
    <details><summary>
      <svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="39" fill="#dceefe"/><path d="M16 19h48v33H38L24 64V52h-8z" fill="white" stroke="#3477be" stroke-width="3"/><text x="40" y="45" text-anchor="middle" font-size="28" fill="#3477be">?</text></svg>
      <strong>1. Thinking tools</strong><span>Ask good questions. Decide what to try next.</span><small>Classroom example</small>
    </summary><p>Before building a toy, a child asks who will play with it and sketches two ways it might work.</p></details>
    <details><summary>
      <svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="39" fill="#e6f2cd"/><g fill="white" stroke="#538216" stroke-width="3" stroke-linejoin="round"><path d="m17 29 23-13 23 13v25L40 67 17 54z"/><path d="m17 29 23 13 23-13M40 42v25" fill="none"/></g></svg>
      <strong>2. Tech as a skill</strong><span>Use technology to make an idea you can hold.</span><small>Classroom example</small>
    </summary><p>A child models a keychain on screen, prints it, and checks whether the loop fits their keys.</p></details>
    <details><summary>
      <svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="39" fill="#dceefe"/><g stroke="#3477be" stroke-width="3" stroke-linecap="round"><path fill="white" d="M40 63C-8 32 24 8 40 28 56 8 88 32 40 63Z"/><path fill="none" d="M30 36v3m20-3v3m-17 6q7 8 14 0"/></g></svg>
      <strong>3. Wellness</strong><span>Notice feelings and find ways to express them.</span><small>Classroom example</small>
    </summary><p>A child chooses a colour and a movement to show how excitement feels, then listens to a friend’s idea.</p></details>
  </div>
</section>'''

STYLE = '''<style id="arcko-why-style">
.arcko-why{text-align:center}
.arcko-why>p:not(.eyebrow){max-width:670px;margin:0 auto 32px}
.arcko-why-icons{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.arcko-why-icons summary{cursor:pointer;list-style:none;padding:10px}
.arcko-why-icons summary::-webkit-details-marker{display:none}
.arcko-why-icons summary:focus-visible{outline:3px solid #3477be;border-radius:15px}
.arcko-why-icons svg{width:104px;display:block;margin:0 auto 16px}
.arcko-why-icons strong{display:block;font:400 1.7rem/1.15 var(--heading,Jua),Arial,sans-serif}
.arcko-why-icons span{display:block;margin:8px 0}
.arcko-why-icons small{color:#285c90;text-decoration:underline}
.arcko-why-icons details p{padding:15px;background:#f2f8ea;border-radius:15px}
@media(max-width:680px){.arcko-why-icons{grid-template-columns:1fr}}
</style>'''

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.home() / "Desktop/arcko-site")
    page = parser.parse_args().repo / "index.html"
    source = page.read_bytes().decode("utf-8")
    if SECTION in source and STYLE in source:
        print("Why Arcko is already up to date.")
        return
    pattern = r"""<section\b[^>]*\sid=["']about["'][^>]*>(?:(?!<section\b).)*?</section\s*>"""
    matches = list(re.finditer(pattern, source, re.I | re.S))
    if len(matches) != 1 or "growing their curiosity" not in " ".join(matches[0][0].lower().split()):
        raise SystemExit("Expected the old Growing their curiosity section at #about. File untouched.")
    match = matches[0]
    updated = source[:match.start()] + SECTION + source[match.end():]
    if updated.lower().count("</head>") != 1:
        raise SystemExit("Could not identify the homepage head. File untouched.")
    updated = re.sub("</head>", lambda m: STYLE + "\n" + m[0], updated, count=1, flags=re.I)
    with tempfile.NamedTemporaryFile(dir=page.parent, delete=False) as tmp:
        tmp.write(updated.encode("utf-8"))
    staged = Path(tmp.name)
    try:
        staged.chmod(page.stat().st_mode & 0o777)
        os.replace(staged, page)
    finally:
        staged.unlink(missing_ok=True)
    print("Updated the Why Arcko section in", page)

if __name__ == "__main__":
    main()
