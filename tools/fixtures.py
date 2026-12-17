"""Compact, offline browser inputs from the same data the Python checks read."""
import csv, json
from pathlib import Path
from datetime import datetime
root=Path(__file__).resolve().parents[1]
def rows(name):
    with (root/'experiments'/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
def dataset(name,value):
    (root/'docs/labs'/f'{name}.data.js').write_text('// Rebuild with tools/fixtures.py\nconst '+name+'Data='+json.dumps(value,separators=(',',':'))+';\n')
groups={}
for r in sorted(rows('selection/econ-trials.csv'), key=lambda r:r['id']):
    duration=datetime.fromisoformat(r['finished_utc'])-datetime.fromisoformat(r['started_utc'])
    groups.setdefault(r['task'],[]).append([int(r['reward']),round(duration.total_seconds()*1000),int(r['output_tokens'])])
dataset('selection', groups)
dataset('intent',{'books':json.loads((root/'experiments/intent/rows.json').read_text()), 'runs':rows('intent/counts.csv')})
dataset('math',[{k:int(v) for k,v in r.items()} for r in rows('math/math.csv')])
peers=json.loads((root/'experiments/peers/results.json').read_text())
dataset('peers',{'large':peers['large'],'tests':peers['tests']})
def tabs(filename):
    with (root/'experiments/field'/filename).open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter='\t'))
dataset('migration',[json.loads(r['sorted_cli_pass_rates_pct']) for r in tabs('vals.tsv')])
import ast
collector=ast.parse((root/'experiments/activity/release_activity.py').read_text())
repos=next(ast.literal_eval(n.value) for n in collector.body if isinstance(n,ast.Assign) and n.targets[0].id=='repos')
dataset('activity',dict(repos=repos, releases=rows('activity/releases.csv'), downloads=rows('activity/downloads.csv'),talks=tabs('code.tsv')))
