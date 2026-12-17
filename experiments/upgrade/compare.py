#!/usr/bin/env python3
"""Turn two saved lists of results into a review queue. No model or external calls."""
from pathlib import Path
import csv,sys
def compare(folder):
    notes=[];ids=set()
    for group in ('trusted','parked'):
        with (folder/(group+'.csv')).open(encoding='utf-8-sig',newline='') as stream:
            for row in csv.DictReader(stream):
                key=row['case'].strip()
                if not key or key in ids:raise ValueError('Blank or repeated case')
                ids.add(key)
                before,after,n=[int(row[k]) for k in ('before','after','tries_each')]
                if not 0<=before<=n or not 0<=after<=n or n<=0:raise ValueError(key+' inconsistent counts')
                if not row['reason'].strip():raise ValueError(key+' missing review reason')
                if group=='trusted':
                    label='Investigate new misses' if after<before else 'Confirm scope'
                else:
                    label='Inspect improvement' if after>before else 'Still parked'
                notes.append((label,key,f'{before}/{n} to {after}/{n}',row['reason']))
    return notes
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Usage: python3 compare.py DIRECTORY')
    for row in sorted(compare(Path(sys.argv[1]))):print(' | '.join(row))
