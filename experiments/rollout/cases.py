"""Synthetic cases, all counts are assignments, never actual patient records."""
import itertools,random


def wire(c):
    n,m,e,want=c
    return (f'{n} {m} {len(e)}\n'+''.join(f'{i} {j}\n' for i,j in e)).encode()


def decision(c,answer):
    n,m,e,target=c
    if answer.strip()=='IMPOSSIBLE':
        return target is None
    if target is None:
        return False
    p=list(map(int,answer.split()))
    if len(p)!=n or len(set(p))!=n or sum(x!=i for i,x in enumerate(p))!=target:
        return False
    allowed=set(e)
    return all((i,x) in allowed for i,x in enumerate(p))


def public():
    return [(3,4,[(0,1),(1,1),(1,3),(2,2),(2,3)],2),
            (2,3,[(0,1),(0,2),(1,1)],1),(2,2,[(0,1),(1,1)],None)]


def exhaust():
    for n,m in [(1,1),(2,2),(3,3),(4,4),(2,3),(3,4)]:
        whole=list(itertools.product(range(n),range(m)))
        tests=sorted((sum(i!=x for i,x in enumerate(p)),sum(1<<(i*m+x) for i,x in enumerate(p)))
                     for p in itertools.permutations(range(m),n))
        for mask in range(1<<(n*m)):
            result=next((val for val,t in tests if t&mask==t),None)
            yield n,m,[edge for k,edge in enumerate(whole) if mask>>k&1],result


def sample(seed,count,larger=False):
    import reference
    rng=random.Random(seed)
    for i in range(count):
        n=rng.randint(9,75) if larger else rng.randint(3,15)
        m=n+rng.randint(1,7)
        p=rng.uniform(.01,.4)
        e=[(a,b) for a in range(n) for b in range(m) if rng.random()<p]
        rng.shuffle(e)
        result=reference.solve(n,m,e)
        yield n,m,e,None if result is None else sum(j!=k for j,k in enumerate(result))


def layered(width=10000,depth=10,lost=200,seed=13):
    # Random relabeling of all original people and their identically numbered slots.
    n=width*depth
    rng=random.Random(seed)
    ids=list(range(n))
    rng.shuffle(ids)
    ids+=list(range(n,n+lost))
    e=[]
    for i in range(n):
        level,x=divmod(i,width)
        for j in range(7):
            t=level*width+(x+j)%width
            if t>=lost:
                e.append((ids[i],ids[t]))
        if level+1<depth:
            for j in [0,11,71]:
                t=(level+1)*width+(x+j)%width
                e.append((ids[i],ids[t]))
        else:
            e.append((ids[i],n+x%lost))
    rng.shuffle(e)
    return (n,n+lost,e,depth*lost),[(ids[i],n+i) for i in range(lost)]


def reserve():
    (n,m,e,_),extra=layered()
    return (n,m,e+extra,len(extra))


def chain(n=100000):
    return n,n+1,[(i,i+1) for i in range(n)]+[(i,i) for i in range(1,n)],n


def holdouts():
    yield 'alternative',layered(2000,50,100,91)[0]
    yield 'chain',chain()
    yield 'reserve',reserve()
