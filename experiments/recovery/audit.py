"""Independent forward simulation. Do not import a cutoff formula."""
from itertools import product
from collections import Counter
from plan import decide
import csv, sys
def check():
    now=125
    rows=[]
    for state,age,life,limit in product(('pending','retry','uncertain'),[*range(41),None],range(1,41),[*range(21),None]):
        # Sample a pre-window acceptance when there is no lower bound.
        # Include a sufficiently long delay when there is no upper bound.
        first=None if age is None else now-age
        history=[None] # never accepted
        if state!='pending':history.extend(range(now-41 if age is None else first,now+1))
        action=decide(dict(state=state,first=first,ttl=life,delay=limit),now)
        assert action in ('SEND','HOLD')
        witnesses=worlds=0
        for prior in history:
            memory={} if prior is None or state=='uncertain' else {'BADGE7':life}
            # Advance to the snapshot, ticking one second at a time.
            for _ in range(now-prior if prior is not None else 0):
                if 'BADGE7' in memory:
                    memory['BADGE7']-=1
                    if not memory['BADGE7']:memory.clear()
            for wait in range((41 if limit is None else limit)+1):
                # Counterfactual probe once at each delay. The probe leaves
                # the next possible history untouched.
                worlds+=1
                witnesses+=int(prior is not None and 'BADGE7' not in memory)
                if memory:
                    memory['BADGE7']-=1
                    if not memory['BADGE7']:memory.clear()
        expected='HOLD' if witnesses else 'SEND'
        rows.append([state,now,first,life,limit,action,expected,worlds,witnesses])
    with open(sys.argv[1],'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('state now first ttl delay decision expected histories duplicate_histories_if_sent'.split())
        w.writerows(rows)
    print(len(rows),'rows',sum(x[-2] for x in rows),'histories',Counter((x[0],x[5],x[6]) for x in rows))
    print([x for x in rows if x[0]=='retry' and x[2:4]==[100,30] and x[4] in (4,5)])
if __name__=='__main__':check()
