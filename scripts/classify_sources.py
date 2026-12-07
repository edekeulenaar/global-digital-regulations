"""Classify the source domain of every website entry as registry / official / blacklist / unlisted.

Run from the repository root:  python3 scripts/classify_sources.py
Then run scripts/flag_for_review.py, which turns `blacklist` into a review flag.

Order of rules (first match wins):
  1. registry  - domain appears in data/registries/registries.csv (any source, any country)
  2. blacklist - domain in data/registries/blacklist.txt, or matches BLACK_PATTERNS
  3. official  - domain in data/registries/whitelist.txt, matches OFFICIAL_PATTERNS, or (on a
                 regional-organisation page only) matches IGO_PATTERNS
  4. unlisted  - none of the above; needs a manual decision (add it to one of the lists)
A list entry also matches its subdomains. Writes `source_class` into each policy and a
summary of unlisted domains to data/registries/unlisted_domains.csv.
"""
import csv, json, os, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')
R = os.path.join(D, 'registries')

OFFICIAL_PATTERNS = re.compile(
    r'(\.(gov|gob|gouv|govt|gv|go|gub|mil|nic)\.[a-z]{2}$)|(\.(gov|gob|gouv|govt|gv|gub|mil)$)|'
    r'(^|\.)(gov|gob|gouv|govt|gv|gub)\.|\.admin\.ch$|\.public\.lu$|'
    r'(^|[.-])(parliament|parlament|parlamento|parlement|assemblee|asamblea|assembleia|senat|senado|'
    r'congreso|congresso|knesset|sejm|rada|duma|majlis|legislation|legislacion|legislatie|gazette|gaceta|'
    r'boletinoficial|journalofficiel|journal-officiel|diariooficial|imprenta|imprensa|zakon|pravo)',
    re.I)
IGO_PATTERNS = re.compile(
    r'(\.int$|europa\.eu$|(^|\.)un\.org$|asean\.org$|oas\.org$|caricom\.org$|eaeunion\.org$|e-cis\.info$|'
    r'sectsco\.org$|forumsec\.org$|saarc-sec\.org$|osce\.org$|apec\.org$|mercosur\.int$|alianzapacifico\.net$|'
    r'comunidadandina\.org$|ecowas\.int$|sadc\.int$|eac\.int$|norden\.org$|cbss\.org$|benelux\.int$|'
    r'seecp\.info$|rcc\.int$|cefta\.int$|visegradgroup\.eu$|aladi\.org$|oecs\.int$|acs-aec\.org$|'
    r'guam-organization\.org$|thecommonwealth\.org$|sica\.int$|lasportal\.org$|unodc\.org$|ohchr\.org$|'
    r'unesco\.org$|itu\.int$|wto\.org$)', re.I)
BLACK_PATTERNS = re.compile(
    r'(wikipedia\.org$|(^|\.)blog|blogspot\.|wordpress\.com$|medium\.com$|substack\.com$|'
    r'play\.google\.com$|apps\.apple\.com$|(\.edu|\.ac\.[a-z]{2}|\.edu\.[a-z]{2})$)', re.I)
LII = re.compile(r'(lii\.org$|lii\.edu|austlii|paclii|saflii|commonlii|worldlii)', re.I)

def load_list(name):
    out = set()
    for line in open(os.path.join(R, name), encoding='utf-8'):
        line = line.split('#', 1)[0].strip().lower()
        if line: out.add(line.removeprefix('www.'))
    return out

def in_set(domain, s):
    parts = domain.split('.')
    return any('.'.join(parts[i:]) in s for i in range(len(parts) - 1))

registry = {r['domain'] for r in csv.DictReader(open(os.path.join(R, 'registries.csv'), encoding='utf-8')) if r['domain']}
white, black = load_list('whitelist.txt'), load_list('blacklist.txt')

def classify(domain, regional):
    d = (domain or '').lower().removeprefix('www.')
    if not d: return 'unlisted'
    if in_set(d, registry): return 'registry'
    if in_set(d, black) or (BLACK_PATTERNS.search(d) and not LII.search(d)): return 'blacklist'
    if in_set(d, white) or OFFICIAL_PATTERNS.search(d): return 'official'
    if regional and IGO_PATTERNS.search(d): return 'official'
    return 'unlisted'

index = json.load(open(os.path.join(D, 'index.json'), encoding='utf-8'))
count, unl = collections.Counter(), collections.Counter()
conf = collections.Counter()
for c in index:
    path = os.path.join(D, 'countries', c['slug'] + '.json')
    d = json.load(open(path, encoding='utf-8'))
    for p in d['policies']:
        p['source_class'] = classify(p.get('domain'), c['regional'])
        key = 'confirmed' if p.get('confirmed') else 'automated'
        count[(key, p['source_class'])] += 1
        if p['source_class'] == 'unlisted' and not p.get('confirmed'):
            unl[(p.get('domain') or '').lower().removeprefix('www.')] += 1
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False)

with open(os.path.join(R, 'unlisted_domains.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['domain', 'entries', 'decision (whitelist/blacklist)'])
    for k, v in unl.most_common(): w.writerow([k, v, ''])

for key in ('automated', 'confirmed'):
    tot = sum(v for (k, _), v in count.items() if k == key)
    print(key, tot, {cls: count[(key, cls)] for cls in ('registry', 'official', 'blacklist', 'unlisted')})
print('distinct unlisted domains (automated entries):', len(unl))
