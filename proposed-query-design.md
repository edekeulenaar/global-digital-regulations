# Proposed query design, December 2026

*Proposal for discussion. It has not been adopted or carried out. For the methods used so far, see "Queries & methodology". Files marked "local" are in the project folder and not yet in this repository.*

## Workflow

### Step 1. Build the list of registries

One row per country, source and registry URL.

| Source | Status (7 Dec 2026) |
|---|---|
| N-Lex, EU countries ([n-lex.europa.eu/n-lex/index](https://n-lex.europa.eu/n-lex/index)) | 26 links, 23 countries. Greece, Portugal, Slovenia and Sweden added by hand, to check |
| N-Lex, non-EU countries ([related links](https://n-lex.europa.eu/n-lex/related_links/related_links)) | 65 countries (April 2026) |
| Law Library of Congress, [Guide to Law Online](https://www.loc.gov/research-centers/law-library-of-congress/researcher-resources/guide-to-law-online/nations-of-the-world/) | Not collected. Blocks automated access, so links must be gathered by hand |
| Registries identified by the RAs, plus websites of laws in the RA-coded dataset | 313 links for 180 countries, plus 93 websites for 54 countries |

- Output: [`data/registries/registries.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/registries.csv) (185 countries and organizations)
- Inputs (local): `Official registries - Country Status.csv`, `nlex_scraped.csv`, `scrape_nlex.py`

### Step 2. Build the queries

Ludvig Norman's query of 23 April 2026, in each country's legislative language(s) and in English. Wildcards are dropped.

- Terms in 68 languages: [`data/queries/query_terms.tsv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/queries/query_terms.tsv) (machine-drafted, to be checked by a speaker or RA)
- Script: [`scripts/build_queries.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/build_queries.py)
- Output: [`data/queries/queries_by_country.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/queries/queries_by_country.csv) (419 queries, 250 countries and organizations)
- April 2026 language choices, for comparison: [`data/queries/country_languages_april_2026.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/queries/country_languages_april_2026.csv)

### Step 3. Google Search on the registries

`site:<registry> <query>` for every registry in Step 1 and every query in Step 2, through the RapidAPI Google Search API (`google-search116`).

- Up to 100 results per query (10 per page), about 0.7 s between requests, resumable, saved every 25 searches
- Output: one row per result (country, language, registry, query, URL, title, snippet), duplicate URLs removed
- Scripts (local): `search_registries.py` (April 2026 trial: 9,262 results from 174 registries in 129 countries), `google_search_collector.py`

### Step 4. N-Lex multi-country search (EU only)

The same terms through the [N-Lex aggregated search](https://n-lex.europa.eu/n-lex/aggregated-search), which covers 20 member states and the UK. Results are compared with Step 3 for those countries. Full words only (no truncation).

### Step 5. Whitelist: keep results from official sources

A result is kept as official when its domain is a registry from Step 1, is on the whitelist, or matches a government pattern (`.gov.xx`, `.gob.xx`, `.gouv.xx`, "parliament", "gazette").

- List: [`data/registries/whitelist.txt`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/whitelist.txt)
- Script: [`scripts/classify_sources.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/classify_sources.py)

### Step 6. Blacklist: clean the earlier (April and May 2026) entries

The same script classes the existing automated entries. Domains on the blacklist (aggregators, commercial databases, encyclopedias, NGOs, law firms, news, academic sites, UN copies of national laws) are flagged. Domains on neither list go to a review list, to be added to one or the other.

- List: [`data/registries/blacklist.txt`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/blacklist.txt)
- Domains to decide: [`data/registries/unlisted_domains.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/unlisted_domains.csv) (887 domains)
- Result on 4,287 unconfirmed entries: 816 registry, 1,526 official, 736 non-official, 1,209 unverified

### Step 7. Flag entries for review

Duplicates, regional copies of national laws, blacklisted sources, dead links, missing text, non-legal documents, off-topic candidates and laws before 1980 are flagged, not deleted.

- Script: [`scripts/flag_for_review.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/flag_for_review.py)
- Output: [`data/review/flagged_entries.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/review/flagged_entries.csv) (keep/remove decisions)

### Step 8. Compare with the RA-confirmed laws

Results are matched to the RA-coded dataset, the agreed benchmark. Matches are marked confirmed; RA laws not found are added.

- Script: [`scripts/merge_ra_dataset.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/merge_ra_dataset.py)

### Step 9. Download and check documents

Retained results are downloaded, converted to text and checked for dead links.

- Scripts (local): `download_policies.py`, `check_urls.py`

### Step 10. Publish

Country files are updated in [`data/countries/`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/countries) and [`data/index.json`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/index.json). Run order: Step 2 → 3 → 5–6 → 8 → 7.

## Files

| File | Step | What it is |
|---|---|---|
| [`data/registries/registries.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/registries.csv) | 1, 3, 5 | Registry list |
| [`data/queries/query_terms.tsv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/queries/query_terms.tsv) | 2 | Query terms by language |
| [`data/queries/queries_by_country.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/queries/queries_by_country.csv) | 2, 3 | Queries by country |
| [`data/queries/prompt_templates.tsv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/queries/prompt_templates.tsv) | (not used) | Gemini prompt with Ludvig's "acts" and "fines", 58 languages, machine-drafted |
| [`data/registries/whitelist.txt`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/whitelist.txt) | 5 | Official domains |
| [`data/registries/blacklist.txt`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/blacklist.txt) | 6 | Non-official domains |
| [`data/registries/unlisted_domains.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/registries/unlisted_domains.csv) | 6 | Domains to decide |
| [`data/review/flagged_entries.csv`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/data/review/flagged_entries.csv) | 7 | Entries to review |
| [`scripts/build_queries.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/build_queries.py) | 2 | Builds queries |
| [`scripts/classify_sources.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/classify_sources.py) | 5, 6 | Applies whitelist and blacklist |
| [`scripts/flag_for_review.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/flag_for_review.py) | 7 | Flags entries |
| [`scripts/merge_ra_dataset.py`](https://github.com/edekeulenaar/global-digital-regulations/blob/main/scripts/merge_ra_dataset.py) | 8 | Matches RA dataset |
