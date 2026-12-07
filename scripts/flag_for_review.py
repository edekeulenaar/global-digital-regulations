"""Add review flags and a parsed year to every policy entry, without deleting anything.

Run from the repository root:  python3 scripts/flag_for_review.py
Writes: data/countries/<slug>.json (adds `year`, `review_flags`), data/index.json
(fixes `regional` for misclassified countries), data/review/flagged_entries.csv.
Rules are documented in CLEANING.md. Re-running is idempotent.
"""
import csv, json, os, re, collections
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')

# Countries wrongly marked as regional organisations in index.json
NOT_REGIONAL = {'central-african-republic', 'sahrawi-arab-democratic-republic',
                'saudi-arabia', 'united-arab-emirates'}

SECONDARY = re.compile(r'(wikipedia|dig\.watch|testbook|dataguidance|cyrilla|cyberpolicyportal|'
    r'wilmap|steptoe|lexology|scribd|academia\.edu|researchgate|blog|medium\.com|womenlobby|'
    r'hrlibrary|refworld|unhcr|faolex|natlex|wipo|onlinelawconnect|artificialintelligenceact|'
    r'placng|cis-legislation|legal-tools|globalcyberalliance|ohchr|article19|freedomhouse)', re.I)
LEGAL = re.compile(r'\b(act|law|loi|ley|lei|gesetz|decree|décret|decreto|code|código|regulation|'
    r'rules|ordinance|order|directive|statute|proclamation|bill|resolution|decision|convention|'
    r'protocol|treaty|agreement|constitution)\b', re.I)
# Strong markers flag on their own; weak markers only when the title has no legal-instrument word.
NON_LEGAL_STRONG = re.compile(r'\b(strategy|strategies|report|action plan|white paper|green paper|'
    r'policy paper|press release|thesis|roadmap|code of conduct|code of ethics|charter of ethics)\b', re.I)
NON_LEGAL_WEAK = re.compile(r'\b(news|article|study|handbook|presentation|guide)\b', re.I)
TOPIC = re.compile(r'(internet|online|digital|electronic|cyber|informati|media|press|journalis|'
    r'telecom|communicat|broadcast|data|computer|platform|social|ict\b|privacy|speech|expression|'
    r'extrem|terror|hate|defam|libel|slander|insult|disinfo|false|fake|rumou?r|criminal|p[eé]nal|'
    r'crime|security|child|minor|obscen|porn|election|electoral|censor|publication|publishing|'
    r'network|radio|television|audiovisual|film|cinemat|signature|transactions|artificial|'
    r'algorithm|secret|espionage|sedition|blasphem|religio|moral|discriminat|racis|violen|'
    r'emergenc|public order|lèse|majest|national honou?r|state symbol)', re.I)
YEAR = re.compile(r'\b(19[4-9]\d|20[0-2]\d)\b')

def norm_title(s):
    return re.sub(r'[^\w]+', ' ', (s or '').lower()).strip()

def norm_url(u):
    if not u: return ''
    p = urlsplit(u.strip())
    return (p.netloc.lower().removeprefix('www.') + p.path.rstrip('/')).lower()

idx_path = os.path.join(D, 'index.json')
index = json.load(open(idx_path, encoding='utf-8'))
for c in index:
    if c['slug'] in NOT_REGIONAL:
        c['regional'] = False

data = {c['slug']: json.load(open(os.path.join(D, 'countries', c['slug'] + '.json'), encoding='utf-8'))
        for c in index}
national_titles = {norm_title(p.get('translated') or p.get('policy'))
                   for c in index if not c['regional'] for p in data[c['slug']]['policies']}

report = []
for c in index:
    d = data[c['slug']]
    seen_url, seen_title = set(), set()
    for p in d['policies']:
        title_en = p.get('translated') or p.get('policy') or ''
        both = f"{p.get('policy') or ''} {p.get('translated') or ''}"
        flags = []
        nu, nt = norm_url(p.get('url')), norm_title(title_en)
        if nu and nu in seen_url: flags.append('duplicate_url')
        elif nt and nt in seen_title: flags.append('duplicate_title')
        seen_url.add(nu); seen_title.add(nt)
        if c['regional'] and nt in national_titles: flags.append('regional_copy_of_national')
        # RA-confirmed entries are in scope by definition: only data-quality flags apply.
        conf = bool(p.get('confirmed'))
        if SECONDARY.search(p.get('domain') or ''): flags.append('secondary_source')
        if p.get('url_status') in ('INACTIVE', 'INACCURATE'): flags.append('url_' + p['url_status'].lower())
        if not p.get('has_text') and not conf: flags.append('no_text')
        if not conf and (NON_LEGAL_STRONG.search(title_en) or (NON_LEGAL_WEAK.search(title_en) and not LEGAL.search(title_en))):
            flags.append('non_legal_document')
        # Only judge topic from a Latin-script English title; untranslated titles are left alone.
        if (not conf and p.get('translated') and p['translated'] != p.get('policy') and title_en.isascii()
                and not TOPIC.search(both)):
            flags.append('off_topic_candidate')
        ys = YEAR.findall(both)
        if not (conf and p.get('year')):  # keep the RA-coded year of adoption
            p['year'] = int(ys[-1]) if ys else None
        if p['year'] and p['year'] < 1980 and not conf: flags.append('before_1980')
        p['review_flags'] = flags
        if flags:
            report.append({'slug': c['slug'], 'country': d['country'], 'regional': c['regional'],
                           'id': p['id'], 'confirmed': conf, 'title_en': title_en, 'domain': p.get('domain', ''),
                           'url': p.get('url', ''), 'year': p['year'] or '', 'flags': ';'.join(flags),
                           'decision (keep/remove/fix)': '', 'reviewer_note': ''})
    with open(os.path.join(D, 'countries', c['slug'] + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False)

with open(idx_path, 'w', encoding='utf-8') as f:
    json.dump(index, f, ensure_ascii=False, indent=2)

os.makedirs(os.path.join(D, 'review'), exist_ok=True)
with open(os.path.join(D, 'review', 'flagged_entries.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(report[0].keys()))
    w.writeheader(); w.writerows(report)

total = sum(len(v['policies']) for v in data.values())
cnt = collections.Counter(fl for r in report for fl in r['flags'].split(';'))
print(f'entries {total}; flagged {len(report)}')
for k, v in cnt.most_common(): print(f'  {k}: {v}')
