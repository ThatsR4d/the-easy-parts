"""Run with Python 3 and assertions enabled. No network access."""
import csv
import hashlib
import json
import os
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

if not __debug__:
    raise SystemExit("Run without -O to check assertions.")
root = Path(__file__).resolve().parents[1]
site = root / "docs"
exp = root / "experiments"
pages = {}
refs = []


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if data.get("id"):
            pages[file].add(data["id"])
        for attr in ("src", "href"):
            if data.get(attr):
                refs.append((file, data[attr]))


for file in site.rglob("*.html"):
    pages[file] = set()
    Links().feed(file.read_text(encoding="utf-8"))
lessons = json.loads((site/'playbook.js').read_text().split('const lessons = ',1)[1].split(';\n  const byId',1)[0])
assert len(lessons) == 24
for i,(_,title,cue,use,limit,label,href) in enumerate(lessons,1):
    pages[site/'index.html'].add(f'lesson-{i:02}')
    refs.extend([(site/'index.html',href),(site/'index.html','recording/index.html#'+cue)])
for output in ["lessons", "library"]:
    subprocess.run([sys.executable, root / "tools" / (output + ".py"), "--check"], check=True)

catalog = site / "sources" / "sources.csv"
base = "https://thatsr4d.github.io/the-easy-parts/"
with catalog.open(encoding="utf-8", newline="") as data:
    library = {r["url"]: r["discussion"] for r in csv.DictReader(data)}

for link in library.values():
    if link:
        assert link.startswith(base)
        refs.append((site / "index.html", link[len(base):]))
source = "https://github.com/ThatsR4d/the-easy-parts/"
for url in library:
    if url.startswith(source):
        refs.append((site / "index.html", url))
for file, ref in refs:
    if ref.startswith(source):
        kind, branch, path = ref[len(source):].split("/", 2)
        assert branch == "main" and kind in ("blob", "tree")
        local = root / urlsplit(path).path
        assert local.is_dir() if kind == "tree" else local.is_file(), ref
    elif ref.startswith("https://") and ref not in (source.rstrip("/"), base):
        assert ref in library, (file, ref)

    url = urlsplit(ref)
    if url.scheme or url.netloc:
        continue
    loc = (file.parent / url.path).resolve() if url.path else file
    if loc.is_dir():
        loc = loc / "index.html"
    assert site in loc.parents and loc.is_file(), (file, ref)
    if loc in pages and url.fragment and not url.fragment.startswith("decision-"):
        assert url.fragment in pages[loc], (file, ref)


def read(path):
    return json.loads((exp / path).read_text(encoding="utf-8"))


def rows(path):
    with (exp / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256((exp / path).read_bytes()).hexdigest()


qr = read("qr/score.json")
for run in read("qr/collection.json"):
    key = run["id"]
    assert digest("qr/" + key + "/main.rs") == run["sha256"]
    for group in qr.values():
        assert group[key]["sha256"] == group["ref"]["sha256"]
    assert qr["labels"][key]["modules"] == 300649884
    assert qr["labels"][key]["decode_by_stream_hash"]["exact"] == 346068

for key in "AFO":
    base = "labels/records/" + key + "/"
    record = read(base + "record.json")
    assert record["answer"] == digest(base + "answer.txt")
    assert record["prompt"] == digest("labels/brief.txt")
    cases = read(base + "print.json")["cases"]
    assert cases["holdout"]["pairs"] == 1000
    assert cases["swap_control"]["decoded"] == 9
    assert cases["swap_control"]["pairs"] == 7

matrix = read("rollout/results.json")["matrix"]["results"]
for key, result in matrix.items():
    expected = 90 if set(key.split("/")) == {"global", "scoped"} else 0
    assert result["lost"] == expected

counts = rows("upgrade/counts.csv")
assert len(counts) == len({r["task"] for r in counts}) == 66
assert [sum(int(r[v]) > 0 for r in counts) for v in ("v62", "v63")] == [48, 49]
assert sum(int(r["v63"]) for r in counts) == 225
assert [r["independent_check"] for r in rows("keys/trials.csv")] == ["fail"] * 5 + ["pass"] * 5
assert len(rows("intent/counts.csv")) == 18
for sub, args in [("math", ["math_counts.py"]), ("recovery", ["-m", "unittest"])]:
    subprocess.run([sys.executable, "-B", *args], cwd=exp / sub, check=True)
assert len(rows("selection/econ-trials.csv")) == 330
assert len(rows("selection/econ-selection.csv")) == 5
assert (site / "the-easy-parts.pdf").read_bytes().startswith(b"%PDF")
subprocess.run([sys.executable, exp / "peers/check.py"], check=True)
expected = (exp / "field/thresholds.tsv").read_text()
assert subprocess.check_output([sys.executable, exp / "field/threshold.py"], text=True) == expected
print(f"{len(pages)} pages, {len(library)} library entries and saved experiment records checked.")
