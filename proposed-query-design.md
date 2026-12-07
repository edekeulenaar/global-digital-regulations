# Proposed query design, December 2026

*Proposal for discussion. Not yet adopted.*

## Procedure

| Step | What it does | Files |
|---|---|---|
| 1. Google Search | Searches each official registry with `site:`, once in the country's legislative language and once in English | [registries.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/registries.csv), [queries_by_country.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/queries/queries_by_country.csv) |
| 2. Whitelist | Keeps results from official domains | [whitelist.txt](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/whitelist.txt), [classify_sources.py](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/scripts/classify_sources.py) |
| 3. Blacklist | Flags results and April–May 2026 entries from non-official domains | [blacklist.txt](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/blacklist.txt), [unlisted_domains.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/unlisted_domains.csv) |

## Step 1. Google Search

**Query (English).** Every country is searched with this query, and with its translation (Ludvig Norman, 23 April 2026):

```
("digital" OR "online" OR "internet" OR "tech" OR "technology" OR "ICT" OR "information technology" OR "algorithmic" OR "online content" OR "online platform" OR "social media" OR "digital service" OR "online intermediary" OR "search engine") AND ("law" OR "legislation" OR "act" OR "regulation" OR "directive" OR "policy" OR "statute" OR "bill" OR "order" OR "ordinance")
```

**Search string** = `site:<registry domain>` + query. One example for each registry source:

EU registry (from [N-Lex EU](https://n-lex.europa.eu/n-lex/index)), France, French:
```
site:legifrance.gouv.fr ("numérique" OR "en ligne" OR "internet" OR "tech" OR "technologie" OR "TIC" OR "technologies de l'information" OR "algorithmique" OR "contenu en ligne" OR "plateforme en ligne" OR "réseaux sociaux" OR "service numérique" OR "intermédiaire en ligne" OR "moteur de recherche") AND ("loi" OR "législation" OR "acte" OR "règlement" OR "directive" OR "politique" OR "statut" OR "projet de loi" OR "arrêté" OR "ordonnance")
```

Non-EU registry (from [N-Lex non-EU](https://n-lex.europa.eu/n-lex/related_links/related_links)), Kenya, English:
```
site:kenyalawreports.or.ke ("digital" OR "online" OR "internet" OR "tech" OR "technology" OR "ICT" OR "information technology" OR "algorithmic" OR "online content" OR "online platform" OR "social media" OR "digital service" OR "online intermediary" OR "search engine") AND ("law" OR "legislation" OR "act" OR "regulation" OR "directive" OR "policy" OR "statute" OR "bill" OR "order" OR "ordinance")
```

Registry added by the RAs, Brazil, Portuguese:
```
site:camara.leg.br ("digital" OR "online" OR "internet" OR "tecnologia" OR "TIC" OR "tecnologia da informação" OR "algorítmico" OR "conteúdo online" OR "plataforma online" OR "redes sociais" OR "serviço digital" OR "intermediário online" OR "motor de busca") AND ("lei" OR "legislação" OR "ato" OR "regulamento" OR "diretiva" OR "política" OR "estatuto" OR "projeto de lei" OR "portaria" OR "decreto")
```

- All 419 queries (250 countries and organizations, 68 languages): [queries_by_country.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/queries/queries_by_country.csv)
- All registries (185 countries and organizations): [registries.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/registries.csv)

## Step 2. Whitelist

A result is **kept** if its domain matches any of these:

| Rule | Example |
|---|---|
| Domain is a registry in [registries.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/registries.csv) | `legifrance.gouv.fr` |
| Domain is on [whitelist.txt](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/whitelist.txt) (70 domains) | `adilet.zan.kz` |
| Government domain: `.gov.xx`, `.gob.xx`, `.gouv.xx`, `.govt.xx`, `.go.xx`, `.gv.xx`, `.admin.ch` | `meity.gov.in` |
| Name contains parliament, parlamento, assemblee, senado, gazette, gaceta, diariooficial, legislation, etc. | `parlament.al` |

Sample of [whitelist.txt](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/whitelist.txt):
```
adilet.zan.kz            # Kazakhstan, Ministry of Justice legal database
legalinfo.mn             # Mongolia, unified legal information system
rmiparliament.org        # Marshall Islands parliament
grenadaparliament.gd     # Grenada parliament
gesetze.li               # Liechtenstein, official legal database
lrs.lt                   # Lithuania, Seimas
```

## Step 3. Blacklist

A result is **flagged** (not deleted) if its domain matches any of these. The same rules are applied to the April–May 2026 entries already on this site.

| Rule | Example |
|---|---|
| Domain is on [blacklist.txt](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/blacklist.txt) (108 domains: aggregators, commercial databases, NGOs, law firms, news, UN copies of national laws) | `dig.watch` |
| Wikipedia, blogs, WordPress, Medium, Substack, app stores | `en.wikipedia.org` |
| Academic hosts: `.edu`, `.ac.xx` (legal information institutes excepted) | `antislaverylaw.ac.uk` |

Sample of [blacklist.txt](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/blacklist.txt):
```
cis-legislation.com
dig.watch
cyberpolicyportal.org
cyrilla.org
wilmap.stanford.edu
dataguidance.com
bwcimplementation.org
vertic.org
```

Domains on neither list (887) need a decision: [unlisted_domains.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/registries/unlisted_domains.csv). Flagged entries: [flagged_entries.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/review/flagged_entries.csv).

Result on the 4,287 unconfirmed entries:

| Class | Entries |
|---|---|
| Official registry | 816 |
| Official (whitelist) | 1,526 |
| Non-official (blacklist) | 736 |
| Unverified (neither list) | 1,209 |

<details>
<summary><strong>Details</strong></summary>

**Registry sources (7 Dec 2026).** N-Lex EU: 26 links, 23 countries; Greece, Portugal, Slovenia, Sweden added by hand, to check. N-Lex non-EU: 65 countries. Law Library of Congress [Guide to Law Online](https://www.loc.gov/research-centers/law-library-of-congress/researcher-resources/guide-to-law-online/nations-of-the-world/): not collected, blocks automated access. RA registry list: 313 links, 180 countries, plus 93 websites from the RA-coded dataset.

**N-Lex search.** The [N-Lex aggregated search](https://n-lex.europa.eu/n-lex/aggregated-search) covers 20 EU countries and the UK and can be compared with Step 1 for those countries. Full words only.

**Queries.** Translations machine-drafted (Dec 2026), to be checked by a speaker or RA: [query_terms.tsv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/queries/query_terms.tsv), built by [build_queries.py](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/scripts/build_queries.py). Wildcards dropped. April 2026 language choices: [country_languages_april_2026.csv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/queries/country_languages_april_2026.csv). Gemini prompt with "acts" and "fines" (not used here): [prompt_templates.tsv](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/data/queries/prompt_templates.tsv).

**Collection.** RapidAPI `google-search116`; up to 100 results per query; 0.7 s between requests; resumable. Local scripts: `search_registries.py`, `google_search_collector.py`, then `download_policies.py`, `check_urls.py`.

**After cleaning.** [flag_for_review.py](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/scripts/flag_for_review.py) flags duplicates, dead links and pre-1980 laws; [merge_ra_dataset.py](https://github.com/global-digital-regulations/global-digital-regulations.github.io/blob/main/scripts/merge_ra_dataset.py) matches results to the RA-confirmed laws.

</details>
