"""Recompute econ-selection.csv from frozen public Harbor trials. See README.md."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
with (ROOT / 'econ-trials.csv').open(encoding='utf8') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len(set(x['id'] for x in rows)) == 330
assert sum(x['hub_usd'] == '' for x in rows) == 40
assert sum(Decimal(x['hub_usd'] or '0') for x in rows) == Decimal('1330.2580684')
assert [sum(int(x[k]) for x in rows) for k in ('input_tokens', 'cached_tokens', 'output_tokens')] == [1457192300,1414927256,16340286]
tasks = defaultdict(list)
for x in rows:
    x['reward'] = int(x['reward'])
    x['out'] = int(x['output_tokens'])
    x['elapsed'] = (datetime.fromisoformat(x['finished_utc']) - datetime.fromisoformat(x['started_utc'])).total_seconds()
    tasks[x['task']].append(x)
assert len(tasks) == 66 and all(len(t) == 5 for t in tasks.values())
assert Counter(sum(x['reward'] for x in t) for t in tasks.values()) == {0:17,1:1,2:2,3:3,4:4,5:39}

def attempts_to_pass(sequence):
    return next((i for i,x in enumerate(sequence,1) if x['reward']), len(sequence))

def evaluate(group, k):
    # Uniform subset of k observed trials. Choose one only after the full batch.
    subsets = list(combinations(group,k))
    def avg(fn):
        return mean(fn(s) for s in subsets)
    def pick(key, op):
        return avg(lambda s: op(s, key=lambda x: (x[key],x['id']))['reward'])
    return [
        avg(lambda s: max(x['reward'] for x in s)),
        mean(x['reward'] for x in group),
        pick('elapsed',min), pick('elapsed',max), pick('out',min), pick('out',max),
        avg(lambda s: sum(x['elapsed'] for x in s)/3600),
        # Separate hypothetical sequential policy, with instant perfect grades.
        mean(attempts_to_pass(p) for p in permutations(group,k))
    ]

with (ROOT / 'econ-selection.csv').open('w', encoding='utf8') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['k','batch_attempts','any_pass_tasks','random_tasks','shortest_tasks','longest_tasks','fewest_output_tasks','most_output_tasks','batch_sum_trial_hours','sequential_perfect_expected_attempts','batch_attempts_per_added_oracle_task','batch_estimated_token_usd','batch_estimated_token_usd_per_added_oracle_task'])
    previous = 0
    for k in range(1,6):
        metrics = [round(sum(col),5) for col in zip(*(evaluate(g,k) for g in tasks.values()))]
        out.writerow([k,66*k,*metrics,round(66/(metrics[0]-previous),5),round(k*1653.02/5,3),round((1653.02/5)/(metrics[0]-previous),2)])
        previous = metrics[0]
