"""Mark website entries confirmed by the RA-coded dataset and add RA laws the site lacks.

Run from the repository root:  python3 scripts/merge_ra_dataset.py [path/to/ra.csv]
Default input: data/ra/content_data_2026-09-30.csv (';'-separated, UTF-8; the Sep 30 2026
file shared by Ludvig Norman, re-encoded from mixed UTF-8/cp1252).

For every RA law it looks, within the same country, for the website entry with the same
normalised URL or the most similar English title (difflib ratio >= 0.75). If found, the
entry gets `confirmed: true` and an `ra` block with the RA coding. Otherwise a new entry
(id `ra-<row>`) is added. Previous RA merges are undone first, so re-running is safe.
Run scripts/flag_for_review.py afterwards.
"""
import csv, difflib, json, os, re, sys
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'ra', 'content_data_2026-09-30.csv')

COUNTRY_MAP = {  # RA country_name -> website country name
    'Kingdom of Bahrain': 'Bahrain', 'Republic of Cape Verde': 'Cape Verde',
    'Republic of Costa Rica': 'Costa Rica', 'Czechia': 'Czech Republic',
    'Arab Republic of Egypt': 'Egypt', 'State of Qatar': 'Qatar',
    'Kingdom of Saudi Arabia': 'Saudi Arabia', 'Kingdom of Spain': 'Spain',
    'Syrian Arab Republic': 'Syria', 'United States of America': 'United States',
    'Venezuela (Bolivarian Republic of Venezuela)': 'Venezuela'}

LABELS = {  # codebook sections 2-6 (column -> label), order as in the codebook
 'instrument': {'statute_law': 'Statute law', 'exec_order': 'Executive order/ordinance',
                'soft_law': 'Soft law', 'int_law': 'International law/agreement'},
 'content': {'disinfo': 'Disinformation', 'misinfo': 'Misinformation',
             'gov_state_critic': 'Government/state criticism', 'elect_integ': 'Electoral integrity',
             'incite': 'Incitement', 'publ_order': 'Public order', 'nat_sec': 'National security',
             'hate_disc': 'Hate speech/discrimination', 'relig_moral': 'Religious/public morality',
             'defam': 'Defamation', 'harmful_minors': 'Harmful content/minors', 'terror': 'Terrorism',
             'violent_cont': 'Violent content', 'extremism': 'Extremism', 'sex_abuse': 'Sexual abuse'},
 'enforcement': {'indiv_liab_corporate': 'Individual liability of corporate reps',
                 'corp_liab': 'Corporate liability', 'ext_territory': 'Extra-territorial jurisdiction',
                 'prison': 'Prison', 'susp_of_serv': 'Suspension of services', 'data_ret': 'Data retention',
                 'reporting': 'Reporting', 'name_shame': 'Naming and shaming', 'corp_ban': 'Corporate ban'},
 'entity': {'platform_corp': 'Platform corporation', 'isp': 'ISPs', 'online_publ': 'Online publisher'},
 'technology': {'soc_med_platf': 'Social media', 'streaming': 'Streaming',
                'mess_voips': 'Messaging/VoIP', 'ssl_tsl_encrypt': 'SSL/TLS encryption', 'vpn': 'VPN'}}
META = ['year', 'policy_no', 'adopt_date', 'entry_into_force', 'new_policy', 'amend',
        'name_amend_policy', 'repealed', 'date_repeal', 'replaced_by', 'fines', 'fines_amount',
        'fines_percent', 'name_supranat_law', 'url_en']
EMPTY = {'', 'not applicable', 'n/a', 'na', 'none'}

def clean(v):
    v = (v or '').strip()
    return None if v.lower() in EMPTY else v

def norm_url(u):
    if not u or not u.startswith('http'): return ''
    p = urlsplit(u.strip())
    return (p.netloc.lower().removeprefix('www.') + p.path.rstrip('/')).lower()

def norm_title(s):
    return re.sub(r'[^\w]+', ' ', (s or '').lower()).strip()

NUM = re.compile(r'\d+')

def title_score(a, b):
    """Title similarity, set to 0 when the titles name different numbers/years or only one is an amendment."""
    na, nb = norm_title(a), norm_title(b)
    xa, xb = set(NUM.findall(na)), set(NUM.findall(nb))
    if xa and xb and not (xa <= xb or xb <= xa): return 0.0
    if ('amend' in na) != ('amend' in nb): return 0.0
    return difflib.SequenceMatcher(None, na, nb).ratio()

index = json.load(open(os.path.join(D, 'index.json'), encoding='utf-8'))
by_name = {c['name']: c for c in index}
data = {c['slug']: json.load(open(os.path.join(D, 'countries', c['slug'] + '.json'), encoding='utf-8'))
        for c in index}
for d in data.values():  # undo a previous merge
    d['policies'] = [p for p in d['policies'] if not str(p['id']).startswith('ra-')]
    for p in d['policies']:
        p.pop('confirmed', None); p.pop('ra', None)

rows = list(csv.DictReader(open(SRC, encoding='utf-8'), delimiter=';'))
matched = added = 0
unmapped = set()
for i, r in enumerate(rows, 1):
    cname = COUNTRY_MAP.get(r['country_name'], r['country_name'])
    c = by_name.get(cname)
    if not c:
        unmapped.add(r['country_name']); continue
    pol = data[c['slug']]['policies']
    ra = {k: clean(r.get(k)) for k in META}
    ra['row'] = i
    for grp, cols in LABELS.items():
        ra[grp] = [lab for col, lab in cols.items() if r.get(col, '').strip() == '1']
    title_en, url = clean(r['policy_name_en']) or '', clean(r['url_native']) or ''
    best, score = None, 0.0
    for p in pol:
        if p.get('confirmed'): continue
        sc = title_score(title_en, p.get('translated') or p.get('policy'))
        if sc >= 0.5 and url and norm_url(url) == norm_url(p.get('url')):
            sc += 0.15  # same document URL backs up a partial title match
        if sc > score: best, score = p, sc
    if best is not None and score >= 0.8:
        best['confirmed'] = True; best['ra'] = ra
        if ra['year'] and ra['year'].isdigit(): best['year'] = int(ra['year'])
        matched += 1
    else:
        pol.append({'id': f'ra-{i}', 'policy': clean(r['policy_name_nat']) or title_en,
                    'translated': title_en, 'language': '', 'url': url,
                    'url_status': '', 'url_source': 'ra', 'domain': urlsplit(url).netloc if url else '',
                    'has_text': False, 'garbled': False, 'source_type': '', 'pdf_url': '',
                    'year': int(ra['year']) if ra['year'] and ra['year'].isdigit() else None,
                    'confirmed': True, 'ra': ra})
        added += 1

for c in index:
    d = data[c['slug']]
    d['policies'].sort(key=lambda p: not p.get('confirmed'))  # confirmed first, stable otherwise
    c['count'] = len(d['policies'])
    c['confirmed'] = sum(1 for p in d['policies'] if p.get('confirmed'))
    with open(os.path.join(D, 'countries', c['slug'] + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False)
with open(os.path.join(D, 'index.json'), 'w', encoding='utf-8') as f:
    json.dump(index, f, ensure_ascii=False, indent=2)

# search index: drop old RA rows, add new ones, carry the confirmed flag
sp = os.path.join(D, 'search.json')
search = [s for s in json.load(open(sp, encoding='utf-8')) if not str(s['id']).startswith('ra-')]
conf = {p['id'] for d in data.values() for p in d['policies'] if p.get('confirmed')}
for s in search: s['confirmed'] = s['id'] in conf
for c in index:
    for p in data[c['slug']]['policies']:
        if str(p['id']).startswith('ra-'):
            search.append({'id': p['id'], 'country': data[c['slug']]['country'], 'slug': c['slug'],
                           'policy': p['policy'], 'translated': p['translated'], 'language': '',
                           'snippet': '', 'confirmed': True})
with open(sp, 'w', encoding='utf-8') as f:
    json.dump(search, f, ensure_ascii=False)

print(f'RA laws {len(rows)}: matched to existing entries {matched}, added {added}, unmapped countries {sorted(unmapped)}')
