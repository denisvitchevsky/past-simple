"""Offline top-five smoke comparison. Run against an already reviewed upstream checkout."""
import json
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter

# Expected catalogue entry for the task. Cases exercise curated routes, not general recall.
CASES = [
    ('Pinsk','birth','1905','Jewish',546),
    ('Cherkasy','birth','1908','',419),
    ('Pinsk','memorial','1970','Jewish',539),
    ('Uzbekistan','evacuation','1942','',463),
    ('Penza','military','1916','',590),
    ('Lviv','birth','1899','Jewish',555),
]


def run(folder, args):
    start = perf_counter()
    body = subprocess.check_output([sys.executable,'-B',*args], cwd=folder,encoding='utf8')
    return body, round((perf_counter()-start)*1000)


if __name__ == '__main__':
    for place,event,year,community,target in CASES:
        terms = [t for t in (place,event,community) if t]
        old,t1 = run(sys.argv[1],['scripts/find_sources.py','--suggest','--year',year,'--limit','5',*terms])
        new,t2 = run(Path(__file__).resolve().parents[2],['scripts/sources.py','find','--limit','5',
            '--place',place,'--event',event,'--community',community,'--years',year])
        a = [int(t) for t in re.findall(r'^(\d+):',old,re.M)]
        b = [r['id'] for r in json.loads(new)['leads']]
        print(place,event,'target',target,'upstream',a,t1,'ms','candidate',b,t2,'ms')
