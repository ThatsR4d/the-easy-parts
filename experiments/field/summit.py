"""Count transcripts containing a term, once per session and case-insensitively.
Run python3 summit.py > later.tsv. Only fetches public conference material."""
import csv
import re
import sys
import time
import requests

BASE = "https://ai.engineer"
TERMS = {
    "context": r"contexts?",
    "review": r"reviews?|reviewed|reviewing|reviewers?",
    "test": r"tests?|tested|testing",
    "verify": r"verif(?:y|ied|ying|ies|ication|iable|ier|iers)",
    "harness": r"harness(?:es)?",
    "eval": r"evals?|evaluations?",
    "factory": r"factor(?:y|ies)",
    "judgment": r"judg[e]?ments?",
    "rollback": r"roll[ -]?back|reverts?|reverted|reverting",
    "shadow": r"shadows?|shadowing|shadowed",
    "differential testing": r"differential test(?:s|ing)?",
    "mutation testing": r"mutation test(?:s|ing)?",
    "cooldown": r"cool[ -]?downs?",
}

def read(path):
    response = requests.get(BASE + path, timeout=30)
    response.raise_for_status()
    return response.content.decode('utf-8')

program = read("/code/2026")
paths = list(dict.fromkeys(re.findall(r'href="(/code/2026/talks/[a-z0-9-]+)"', program)))
assert paths
out = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
out.writerow(["talk", "subtitles"] + list(TERMS))
for path in paths:
    time.sleep(.65)
    srt = f"/api/code/reading-download/transcripts/{path.split('/')[-1]}.srt"
    text = read(srt)
    assert "-->" in text
    words = " ".join(line.strip() for line in text.splitlines()
                     if line.strip() and "-->" not in line and not line.isdigit())
    row = [int(bool(re.search(r"\b(?:" + term + r")\b", words, re.I))) for term in TERMS.values()]
    out.writerow([BASE + path, BASE + srt] + row)
