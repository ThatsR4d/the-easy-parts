from pathlib import Path
import json, csv, urllib.request as u
rows=[]
for name in ['@openai/codex','@anthropic-ai/claude-code','opencode-ai','@anthropic-ai/sandbox-runtime','@ast-grep/cli','promptfoo','langfuse']:
    url=f'https://api.npmjs.org/downloads/range/2026-10-15:2026-12-09/{name}'
    with u.urlopen(url,timeout=30) as r: data=json.load(r)['downloads']
    assert len(data)==56
    sums=[sum(d['downloads'] for d in a) for a in (data[:28],data[28:])]
    print(name,*sums,round((sums[1]/sums[0]-1)*100,1),flush=True)
    rows.extend([[name,r['day'],r['downloads']] for r in data])
with Path(__file__).with_name('downloads.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['package','day','downloads']);w.writerows(rows)
