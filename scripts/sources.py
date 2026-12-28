"""Rank local finding aids. No network, updates or automatic journal writes."""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata

CATALOGUE = Path(__file__).resolve().parents[1]/'assets/ex-ussr/catalogue.json'
# Place aliases are search hints. Confirm identity and boundaries before use.
PLACES = {
    'Pinsk|Пинск|Пінск|Pińsk|פינסק': ('Belarus / Polesie', [342,382,400], [479]),
    'Belarus|Беларусь|Белоруссия': ('Belarus', [342,400,382,383], []),
    'Ukraine|Україна|Украина': ('Ukraine', [343,363,164], []),
    'Kyiv|Kiev|Київ|Киев': ('Kyiv city or province', [417,363,343], [418]),
    'Cherkasy|Черкаси|Черкассы|Horodyshche, Cherkasy': ('Cherkasy / check former district', [419,417,363,343], []),
    'Lviv|Lwów|Lvov|Львів|Львов|Lemberg': ('Lviv / Galicia', [362,478,479,343], []),
    'Poland|Polska|Польша|Польща': ('Poland', [479,478], []),
    'Russia|Россия': ('Russia', [39], []),
    'Moldova|Молдова': ('Moldova', [388,390,391], []),
    'Latvia|Latvija|Латвия': ('Latvia', [427], []),
    'Lithuania|Lietuva|Литва': ('Lithuania', [433,431], []),
    'Estonia|Eesti|Эстония': ('Estonia', [436], []),
    'Georgia (country)|საქართველო|Грузия': ('Georgia', [451,454], []),
    'Armenia|Հայաստան|Армения': ('Armenia', [452,454], []),
    'Azerbaijan|Azərbaycan|Азербайджан': ('Azerbaijan', [456,454], []),
    'Kazakhstan|Казахстан|Қазақстан': ('Kazakhstan', [457,56], []),
    'Kyrgyzstan|Кыргызстан': ('Kyrgyzstan', [458], []),
    'Tajikistan|Таджикистан': ('Tajikistan', [459], []),
    'Turkmenistan|Туркменистан': ('Turkmenistan', [460], []),
    'Uzbekistan|Узбекистан': ('Uzbekistan', [461,464], []),
    'Penza|Пенза': ('Penza', [159], []),
}
EVENTS = {
    'birth': [], 'marriage': [], 'death': [], 'residence': [164],
    'press': [354], 'military': [590,574,576],
    'holocaust': [545,674,662,539,543], 'evacuation': [547,674,662],
    'memorial': [539,540,541,542,543], 'burial': [549],
}
# Broad discovery windows for conflicts. Never claim holdings from these dates.
WINDOWS = {590:(1914,1918), 574:(1939,1945), 576:(1939,1945)}


def fold(value):
    return ''.join(c for c in unicodedata.normalize('NFD', value.casefold())
                   if not unicodedata.combining(c)).strip()


def period(value):
    if not re.fullmatch(r'\d{4}([-–]\d{4})?', value):
        raise argparse.ArgumentTypeError('Use YYYY or YYYY-YYYY')
    bounds = int(value[:4]), int(value[-4:])
    if bounds[0] > bounds[1]:
        raise argparse.ArgumentTypeError('Reversed years')
    return bounds


def route(place, years, community, event):
    start, end = years or (0,9999)
    for aliases, (area, local, later) in PLACES.items():
        if fold(place) in map(fold, aliases.split('|')):
            break
    else:
        return None, []
    jewish = fold(community) in ('jewish','jews','евреи','євреї','יהודי')
    special = list(EVENTS.get(event, []))
    if event == 'press':
        special = ([536,537] if jewish else []) + ([354] if local[0] in (343,417,419,362) else [])
    if event == 'burial' and not jewish:
        special = []
    if event == 'evacuation' and end < 1933:
        special = [547,589] if start <= 1918 and end >= 1914 else [547]
    if event == 'evacuation' and area == 'Uzbekistan' and start <= 1945 and end >= 1941:
        special.insert(0,463)
    if event == 'holocaust' and 'Belarus' in area:
        special.insert(2,409)
    if event == 'military' and years:
        special = [i for i in special if start <= WINDOWS[i][1] and end >= WINDOWS[i][0]]
    if area == 'Kyiv city or province' and event != 'birth':
        later = []
    if start <= 1939 and end >= 1919:
        local = local[:1] + later + local[1:]
    if jewish:
        if area == 'Lithuania':
            local = [554] + local
        if local[0] == 362:
            local = [555] + local
        if local[0] in (342,479,555,362) and start <= 1939:
            local = local[:1] + [544] + local[1:]
        if area in ('Belarus / Polesie','Belarus','Ukraine','Kyiv city or province',
                    'Cherkasy / check former district','Lviv / Galicia','Poland','Lithuania','Moldova','Russia'):
            local = [546] + local
        local = local + [538]
    return (aliases,area), list(dict.fromkeys(special + local + [164]))


def inventories(place, year, record):
    """Adapted from archive_routes.py, see assets/ex-ussr/LICENSE."""
    tokens = re.findall(r'[^\W\d_]+', place.casefold().replace('ё','е').replace('ѣ','е').replace('ъ',''))
    data = CATALOGUE.with_name('jurisdictions.tsv').read_text(encoding='utf8')
    found = []
    best = {}
    for line in data.splitlines()[1:]:
        area, level, start, end, kind, prefixes, office, url = line.split('\t')
        if kind != record or not int(start) <= year <= int(end):
            continue
        groups = [tuple(part.split('|')) for part in prefixes.split()]
        if not any(all(tokens[i+j].startswith(group) for j,group in enumerate(groups))
                   for i in range(len(tokens)-len(groups)+1)):
            continue
        best[area] = max(best.get(area,0), int(level))
        found.append((area,int(level),dict(area=area, office=office, years=[int(start),int(end)], aid=url)))
    return [row for area,level,row in found if level == best[area]]


def prior_tasks():
    from store import Journal
    journal = Journal(Path.cwd()/'genealogy-journal')
    try:
        result = {}
        for task in journal.all('tasks'):
            for key in set(re.findall(r'\[eu852519c-(\d+)\]', task['query'])):
                result.setdefault(int(key), []).append([task['lead'], task['id'], task['state']])
        return result
    finally:
        journal.db.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['find'])
    pick = p.add_mutually_exclusive_group(required=True)
    pick.add_argument('--place')
    pick.add_argument('--district', help='historical unit name including unit type')
    p.add_argument('--record', choices=['civil','revision','parish'])
    pick.add_argument('--term', help='literal discovery across the catalogue')
    pick.add_argument('--detail', type=int, help='entry number with upstream caveats')
    p.add_argument('--years', type=period)
    p.add_argument('--event', choices=EVENTS)
    p.add_argument('--community', default='')
    p.add_argument('--history', action='store_true', help='include tagged tasks in this private project')
    p.add_argument('--limit', type=int, default=6)
    p.add_argument('--offset', type=int, default=0)
    args = p.parse_args()
    if not 1 <= args.limit <= 20 or args.offset < 0:
        p.error('Use limit 1–20 and nonnegative offset')
    if args.district is not None:
        if not (args.record and args.years and args.years[0] == args.years[1]):
            p.error('Supply --record and a single year with --years')
        if args.history or args.event or args.community:
            p.error('Use --place for event and community routes, or --term for tagged history')
        aids = inventories(args.district, args.years[0], args.record)
        print(json.dumps(dict(total=len(aids), inventories=aids[args.offset:args.offset+args.limit],
             caution='Inventory hints only. Check the exact settlement, denomination and surviving years.'),
             ensure_ascii=False))
        return
    if args.record:
        p.error('--record requires --district')
    if not args.place and (args.years or args.community or args.event):
        p.error('Use --place for routing filters')
    rows = {r['id']:r for r in json.loads(CATALOGUE.read_text(encoding='utf8'))}
    info = None
    if args.detail is not None:
        if args.detail not in rows:
            p.error('Unknown entry')
        ids = [args.detail]
    elif args.term is not None:
        term = fold(args.term)
        if not term:
            p.error('Empty term')
        ids = [i for i,r in rows.items() if term in fold(r['title']+' '+r['note'])]
        ids.sort(key=lambda i: term not in fold(rows[i]['title']))
    else:
        info, ids = route(args.place, args.years, args.community, args.event)
    history = prior_tasks() if args.history else {}
    result = []
    for i in ids[args.offset:args.offset+args.limit]:
        row = rows[i].copy()
        if args.detail is None:
            del row['note']
        row['tag'] = f'[eu852519c-{i}]'
        if i in history:
            row['prior_count'] = len(history[i])
            row['recent_tasks'] = history[i][-3:]
        result.append(row)
    print(json.dumps(dict(place_hint=info, total=len(ids), leads=result,
        caution='Verify jurisdiction, holdings, access and dates. See --detail ID. No hit does not exhaust a route.'),
        ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
