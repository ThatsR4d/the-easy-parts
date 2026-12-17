"""Compare CLI batches. Fixed data. Rotate order to distribute warmup."""
import json,subprocess,time,hashlib,statistics
from pathlib import Path
def sample(file):
    with open('out/labels.'+file,'rb') as f:
        return b''.join(row for i,row in enumerate(f) if i%337==0 and i//337<1024)
inp,out=sample('in'),sample('ref')
assert inp.count(b'\n')==1024
cmd={'ref':['./box','--ro-bind',str(Path('src').resolve()),'/src','--chdir','/src','/runtime/bin/python3','baseline.py']}
for k in 'ABC':
    cmd[k]=['./box','--ro-bind',str(Path('build'+k).resolve()),'/build','/build/qr']
times={k:[] for k in cmd}
order=list(cmd)
for i in range(len(order)):
    for k in order[i:]+order[:i]:
        start=time.perf_counter()
        got=subprocess.run(cmd[k],input=inp,capture_output=True,check=True,timeout=120)
        elapsed=time.perf_counter()-start
        assert got.stdout==out
        times[k].append(round(elapsed,6))
        print(k,elapsed,flush=True)
med={k:statistics.median(t) for k,t in times.items()}
result=dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),sample_sha256=hashlib.sha256(inp).hexdigest(),
            rows=1024,seconds=times,median_seconds=med,ratio_to_python={k:med['ref']/t for k,t in med.items()})
Path('out/times.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
