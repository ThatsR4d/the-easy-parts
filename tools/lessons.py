"""Keep the repo reading copy and the interactive edition in sync."""
import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import urljoin

root = Path(__file__).resolve().parents[1]
site = root / "docs"
base = "https://thatsr4d.github.io/the-easy-parts/"
data = (site / "playbook.js").read_text(encoding="utf-8")
lessons = json.loads(data.split("const lessons = ", 1)[1].split(";\n  const byId", 1)[0])
traits = (site / "index.html").read_text(encoding="utf-8").split('id="traits"', 1)[1].split("</section>", 1)[0]
lines = [
    "# Lessons from working with agents", "",
    f"Nick Brueggeman · December 2026 · [Search the lessons]({base}#playbook) · [One-page PDF]({base}the-easy-parts.pdf)", "",
    "These are working judgments. The examples illustrate where I’d apply them and where I’d want more evidence. The transcript links lead to related passages in the talk.", "",
    "## Traits I value in engineers", "",
]
for p in re.findall(r"<p>(.*?)</p>", traits):
    lines.extend([html.unescape(p), ""])
for term, desc in re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", traits):
    lines.append(f"* **{term}**. {html.unescape(desc)}")
lines.append("")
for i, (_, title, cue, use, limit, label, target) in enumerate(lessons, 1):
    url = urljoin(base, target)
    lines.extend([f"## {i}. {title}", "", use, "", limit, "",
                  f"[{label}]({url}) · [Related passage]({base}recording/#{cue})", ""])
dest = root / "LESSONS.md"
result = "\n".join(lines)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
if parser.parse_args().check:
    if dest.read_text(encoding="utf-8") != result:
        raise SystemExit("Run python3 tools/lessons.py to refresh LESSONS.md")
else:
    dest.write_text(result, encoding="utf-8")
