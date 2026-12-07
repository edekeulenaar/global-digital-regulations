"""Build one Google Search query per country and language from the translated query terms.

Run from the repository root:  python3 scripts/build_queries.py
Inputs:  data/queries/query_terms.tsv  (December 2026 query terms in each language)
         data/queries/country_languages_april_2026.csv  (language chosen per country, April 2026)
Output:  data/queries/queries_by_country.csv  (country, language, query)

Every country also gets the English query, as in the April 2026 registry search.
LANGUAGE_FIXES replaces or adds languages where legislation is published in another
official language than the one chosen in April.
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, 'data', 'queries')

LANGUAGE_FIXES = {  # country -> languages to use instead of the April choice
    'Abkhazia': ['Russian'], 'South Ossetia': ['Russian'], 'Transnistria': ['Russian'],
    'Burkina Faso': ['French'], 'Niger': ['French'], 'Vanuatu': ['French'],
    'China': ['Chinese (Simplified)'], 'Taiwan': ['Chinese (Traditional)'],
    'Hong Kong': ['Chinese (Traditional)'], 'Macau': ['Chinese (Traditional)', 'Portuguese'],
    'Kazakhstan': ['Kazakh', 'Russian'], 'Kyrgyzstan': ['Kyrgyz', 'Russian'],
    'Tajikistan': ['Tajik', 'Russian'], 'Turkmenistan': ['Turkmen', 'Russian'],
    'Uzbekistan': ['Uzbek', 'Russian'], 'Belarus': ['Belarusian', 'Russian'],
    'Somalia': ['Somali', 'Arabic'], 'Kosovo': ['Albanian', 'Serbian'],
    'Belgium': ['French', 'Dutch'], 'Switzerland': ['German', 'French', 'Italian'],
    'Luxembourg': ['French', 'German'], 'Cyprus': ['Greek', 'Turkish'],
}

terms = {}
for line in open(os.path.join(Q, 'query_terms.tsv'), encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    lang, rest = line.rstrip('\n').split('\t')
    a, b = rest.split('||')
    terms[lang] = (a.split('|'), b.split('|'))

def build(lang):
    def group(ts):
        seen, out = set(), []
        for t in ts:
            t = t.strip()
            if t and t.lower() not in seen:
                seen.add(t.lower()); out.append(f'"{t}"')
        return '(' + ' OR '.join(out) + ')'
    a, b = terms[lang]
    return f'{group(a)} AND {group(b)}'

rows, missing = [], set()
for r in csv.DictReader(open(os.path.join(Q, 'country_languages_april_2026.csv'), encoding='utf-8')):
    c = r['country']
    langs = LANGUAGE_FIXES.get(c, [r['chosen_language_april_2026']])
    langs = [{'Mandarin Chinese': 'Chinese (Simplified)', 'Cantonese': 'Chinese (Traditional)'}.get(l, l) for l in langs]
    for l in dict.fromkeys(langs + ['English']):
        if l not in terms: missing.add(l); continue
        rows.append((c, l, build(l)))
with open(os.path.join(Q, 'queries_by_country.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['country', 'language', 'query']); w.writerows(rows)
print(f'{len(rows)} queries for {len({r[0] for r in rows})} countries; languages without terms: {sorted(missing)}')
