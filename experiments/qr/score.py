"""Check streams exactly. Independently scan every clean archival label."""
import hashlib,json,math,os,sys
from pathlib import Path
from multiprocessing import Pool
from collections import Counter
import numpy as np
import zxingcpp as zx
root=Path('/out')
def decode(arg):
    data,row=arg
    d=math.isqrt(len(row))
    assert d*d==len(row)
    grid=np.frombuffer(row,dtype=np.uint8).reshape(d,d)
    pixels=np.where(grid==49,0,255).astype(np.uint8)
    image=np.pad(pixels,4,constant_values=255).repeat(5,0).repeat(5,1)
    result=zx.read_barcode(image,formats=zx.BarcodeFormat.QRCode)
    return 'miss' if result is None else 'exact' if result.bytes==data else 'wrong'
def pairs(batch,suffix):
    with (root/(batch+'.in')).open('rb') as f,(root/(batch+'.'+suffix)).open('rb') as g:
        for req,grid in zip(f,g,strict=True):
            yield bytes.fromhex(req[2:].decode()),grid.rstrip(b'\n')
def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def score(batch,pool):
    result={'request_sha256':digest(root/(batch+'.in'))}
    scans={}
    for tag in ['ref','A','B','C']:
        path=root/(batch+'.'+tag)
        sha=digest(path)
        wrong=[]
        with path.open('rb') as f,(root/(batch+'.ref')).open('rb') as g:
            for i,(a,b) in enumerate(zip(f,g,strict=True),1):
                if a!=b: wrong.append(i)
        lengths=Counter(len(x) if x!=b'ERR' else 0 for _,x in pairs(batch,tag))
        res={'sha256':sha,'rows':i,'different':len(wrong),'first_differences':wrong[:10],
             'modules':sum(n*k for n,k in lengths.items()),'ERR':lengths[0]}
        if batch=='labels':
            if sha not in scans:
                scans[sha]=dict(Counter(pool.imap(decode,pairs(batch,tag),chunksize=96)))
            res['decode_by_stream_hash']=scans[sha]
        result[tag]=res
        print(batch,tag,res,flush=True)
    return result
if __name__=='__main__':
    with Pool(int(os.environ['JOBS'])) as pool:
        (root/'score.json').write_text(json.dumps({b:score(b,pool) for b in ('edges','labels')},indent=2)+'\n')
