"""Public read-only GitHub release census. Python 3, no access token."""
import csv, json, time, urllib.request as u
from pathlib import Path
from datetime import date, timedelta
root=Path(__file__).resolve().parent
repos=['openai/codex','anomalyco/opencode','github/gh-aw','superset-sh/superset',
       'wezterm/wezterm','zed-industries/zed','anthropic-experimental/sandbox-runtime',
       'daytonaio/daytona','UKGovernmentBEIS/inspect_ai','promptfoo/promptfoo',
       'langfuse/langfuse','oraios/serena','ast-grep/ast-grep']
end=date(2026,12,12)
def get(url):
    for attempt in range(3):
        try:
            with u.urlopen(url,timeout=35) as r: return json.load(r)
        except Exception:
            if attempt==2: raise
            time.sleep(2)
rows=[]
for repo in repos:
    counts=[0,0]; releases=[]
    for page in range(1,12):
        api=f'https://api.github.com/repos/{repo}/releases?per_page=100&page={page}'
        rr=get(api)
        for r in rr:
            if r['draft'] or r['prerelease'] or not r['published_at']: continue
            days=(end-date.fromisoformat(r['published_at'][:10])).days
            if 1<=days<=56:
                counts[int(days<=28)]+=1
                releases.append([repo,r['published_at'],r['tag_name'],r['html_url']])
        if len(rr)<100 or max(i['published_at'] for i in rr[-10:]) < str(end-timedelta(days=60)): break
    else: raise RuntimeError(repo)
    print(repo,*counts,flush=True)
    rows.extend(releases)
with (root/'releases.csv').open('w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['repo','published_utc','tag','url']); w.writerows(sorted(rows))
