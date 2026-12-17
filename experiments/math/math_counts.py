"""Recount the public Binder series or check the preserved aggregate offline."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys
from urllib.request import urlopen

URL = 'https://defensesindepth.bio/quantifying-the-mathocalypse/interactive/'
ROOT = Path(__file__).resolve().parent
FIELDS = ['year','ranked','accepted','accepted_ai','machine','machine_ai','claimed','claimed_ai','accepted_ai_over_50']


def recount():
    # Match Binder's start-of-year ranking, resolution year and display states.
    with urlopen(URL, timeout=25) as response:
        page = response.read().decode()
    data, _ = json.JSONDecoder().raw_decode(page.split('window.RANKINGS = ', 1)[1])
    assert data['years'] == [1975, 2026]
    for year in range(1975, 2027):
        top = data['top'][str(year)][:300]
        assert len(set(i for i, _ in top)) == len(top)
        counts = Counter(year=year, ranked=len(top))
        for i, _ in top:
            problem = data['problems'][i]
            is_open = problem['status'] == 'O'
            date = (problem.get('claim') or {}).get('year') if is_open else problem.get('resolved')
            if date != year:
                continue
            level = problem.get('level') or ('claim' if is_open else 'settled')
            group = {'settled':'accepted', 'lean':'machine', 'claim':'claimed'}[level]
            counts[group] += 1
            if problem.get('by') in {'AI','centaur'}:
                counts[group+'_ai'] += 1
                if group == 'accepted' and year - problem['posed'] > 50:
                    counts['accepted_ai_over_50'] += 1
        yield {field: counts[field] for field in FIELDS}


def check(live=False):
    with (ROOT/'math.csv').open() as f:
        rows = [{key:int(v) for key,v in row.items()} for row in csv.DictReader(f)]
    if live:
        assert list(recount()) == rows, 'Public data differ from the December snapshot. Review before updating.'
    assert [r['year'] for r in rows] == list(range(1975, 2027))
    history, current = rows[:-1], rows[-1]
    assert all(r['machine'] == r['claimed'] == 0 for r in history)
    assert sum(r['accepted'] for r in history) == 177
    assert max((r['accepted'],r['year']) for r in history) == (8, 2008)
    full = [r for r in history if r['ranked'] == 300]
    assert (len(full), sum(r['accepted'] for r in full)) == (43,151)
    assert list(current.values()) == [2026,300,14,13,39,38,42,37,7]
    print('Binder counts confirmed for 1975 through 2026.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    if sys.argv[1:] == ['--print-public']:
        csvout = csv.DictWriter(sys.stdout, FIELDS, lineterminator='\n')
        csvout.writeheader()
        csvout.writerows(recount())
    elif sys.argv[1:] in ([],['--live']):
        check('--live' in sys.argv)
    else:
        raise SystemExit('Use --live to check the public source or --print-public to print new counts')
