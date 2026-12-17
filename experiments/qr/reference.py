"""Public dataset + deterministic byte-mode boundary probes. Run in scratch."""
import csv,hashlib,os,sys
from multiprocessing import Pool
from pathlib import Path
from qrcodegen import QrCode as Q
levels = dict(zip("LMQH", (Q.Ecc.LOW,Q.Ecc.MEDIUM,Q.Ecc.QUARTILE,Q.Ecc.HIGH)))
def airports():
    with open("airports.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            for l in levels:
                yield l,(r['ident']+'|'+r['name']).encode()
def edges():
    for l,e in levels.items():
        yield l,b''
        for v in range(1,41):
            cap = (8*Q._get_num_data_codewords(v,e)-4-(8 if v<10 else 16))//8
            for n in (cap-1,cap,cap+1):
                yield l,hashlib.shake_256(f'{l}:{v}:{n}'.encode()).digest(n)
def reference(item):
    l,p = item
    try:
        code = Q.encode_binary(p,levels[l])
        result = b''.join(bytes(row) for row in code._modules).translate(TABLE)
    except ValueError:
        if len(p) <= (8*Q._get_num_data_codewords(40,levels[l])-20)//8: raise
        result = b'ERR'
    return l.encode()+b':'+p.hex().encode(),result
TABLE = bytes.maketrans(b'\0\1',b'01')
if __name__=="__main__":
    with Pool(int(os.environ.get("JOBS","18"))) as pool:
        for name,inputs in [('edges',edges()),('labels',airports())]:
            with open('/out/'+name+'.in','wb') as inp,open('/out/'+name+'.ref','wb') as out:
                for i,(req,ans) in enumerate(pool.imap(reference,inputs,32),1):
                    inp.write(req+b'\n')
                    out.write(ans+b'\n')
                    if i%50000==0:print(name,i,flush=True)
                print(name,i,flush=True)
