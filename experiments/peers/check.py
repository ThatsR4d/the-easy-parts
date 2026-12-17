"""Cross-check small assignments and consistency of the saved large aggregates."""
import itertools, json
from pathlib import Path
data = json.loads(Path(__file__).with_name('results.json').read_text())
assert set(data['tests'])==set('AFO')
for group in data['tests'].values():
    assert len(group)==4
    for row in group:
        case=row['case']
        edges=set(map(tuple,case['edges']))
        scores=[]
        for plan in itertools.permutations(range(case['m']),case['n']):
            if all(x in edges for x in enumerate(plan)):
                moved=[i for i,j in enumerate(plan) if i!=j]
                scores.append([len(moved),sum(case['prior'][i]=='1' for i in moved)])
        assert row['truth']['T']==min(scores,default=None)
        assert row['truth']['R']==min(scores,key=lambda x:x[::-1],default=None)
assert len(data['large'])==10
for case in data['large']:
    solutions=case['solutions']
    assert len({tuple(v['counts']) for v in solutions.values()})==1
    for answer in solutions.values():
        cert=answer['certificate']
        assert cert['primal']==cert['dual']
        first,second=answer['counts'][::1 if case['mode']=='T' else -1]
        assert cert['primal']==100001*first+second
    for delta in case['different_members'].values():
        assert delta%2==0 and 0<=delta<=2*solutions['A']['counts'][0]
print('24 small queries enumerated. All 10 large records internally consistent.')
