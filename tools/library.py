"""Build the website library from the downloadable CSV. No network access."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import csv
import json

folder = Path(__file__).resolve().parents[1] / "docs" / "sources"
base = "https://thatsr4d.github.io/the-easy-parts/"
urls = set()
entries = []
with (folder / "sources.csv").open(encoding="utf-8", newline="") as file:
    header, *rows = csv.reader(file)
    assert header == ["collection", "topic", "title", "url", "discussion"]
    for kind, topic, title, url, note in rows:
        dest = urlsplit(url)
        assert dest.scheme == "https" and dest.hostname and not dest.username
        assert url not in urls, url
        urls.add(url)
        assert all(s and s.lstrip()[:1] not in "=+-@" for s in (kind, topic, title))
        item = [kind, topic, title, url]
        assert (kind == "Cited") == bool(note)
        if note:
            assert note.startswith(base)
            item.append("../" + note[len(base):])
        entries.append(json.dumps(item, ensure_ascii=False, separators=(",", ":")))
target = folder / "library.js"
result = "const library = [" + ",\n".join(entries) + "];\n"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
if parser.parse_args().check:
    if target.read_text(encoding="utf-8") != result:
        raise SystemExit("Run python3 tools/library.py to refresh the search index")
else:
    target.write_text(result, encoding="utf-8")
