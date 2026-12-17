"""Recalculate Vals v1.1 CLI threshold counts from the frozen field notes.

python3 threshold.py                      # from two published distributions
python3 threshold.py --live > later.tsv  # pull a new public snapshot
"""
import csv
import html
import json
from pathlib import Path
import re
import statistics
import sys

URL = "https://www.vals.ai/benchmarks/code-migration-v1-1"
MODELS = ["openai/gpt-6.3-astra", "anthropic/claude-sonnet-5-5"]
HEADERS = ["date", "model", "effort", "mean_cli_pct", "sorted_cli_pass_rates_pct"]


def fetch():
    import requests
    response = requests.get(URL, timeout=30)
    response.raise_for_status()
    page = response.content.decode("utf-8")
    pattern = r'component-url="[^"]*?/_astro/([^.]+)[^"]*"[^>]*?props="([^"]+)"'
    props = [json.loads(html.unescape(data)) for component, data in re.findall(pattern, page)
             if component in ("PassRateDistribution", "ScatterGraph")]
    date = next(v["graphDate"][1] for v in props if "graphDate" in v)
    scores = next(v["data"][1] for v in props if "data" in v)
    summary = next(v["benchmarkView"][1]["tasks"][1]["cli"][1] for v in props
                   if "benchmarkView" in v and "cli" in v["benchmarkView"][1]["tasks"][1])
    for model in MODELS:
        row = summary[model][1]
        effort = row["reasoning_effort"][1] or row["compute_effort"][1]
        dist = [v for _, v in scores[model][1]["cli"][1]]
        assert abs(statistics.mean(dist) - row["accuracy"][1]) < .001
        yield (date, model, effort, row["accuracy"][1], json.dumps(dist, separators=(",", ":")))


def tabulate():
    with Path(__file__).with_name("vals.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            scores = json.loads(row[HEADERS[-1]])
            assert len(scores) == 120 and all(0 <= x <= 100 for x in scores)
            assert abs(statistics.mean(scores) - float(row["mean_cli_pct"])) < .001
            for cutoff in range(0, 101):
                count = sum(score >= cutoff for score in scores)
                yield (row["model"], cutoff, count, len(scores))


if __name__ == "__main__":
    out = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    if sys.argv[1:] == ["--live"]:
        out.writerow(HEADERS)
        out.writerows(fetch())
    else:
        out.writerow(["model", "required_hidden_pass_pct", "reaching_threshold", "cli_migrations"])
        out.writerows(tabulate())
