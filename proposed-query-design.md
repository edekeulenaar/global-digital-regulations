# Proposed query design, December 2026

*This page describes a proposal for discussion within the project. It has not been adopted or carried out. For the methods used so far, see "Queries & methodology".*

## Overview

The proposed design replaces open web searches with searches limited to official registries of legislation. Most registries are searched through Google Search with the `site:` operator, using the query in the official language or languages of the country. EU legislation databases can also be searched directly through N-Lex. The registries come from four sources:

| Step | Registries searched | Source of the registry list | Status of the list (7 December 2026) |
|---|---|---|---|
| 1 | National legislation databases of EU member states | N-Lex, EU countries ([n-lex.europa.eu/n-lex/index](https://n-lex.europa.eu/n-lex/index)), which links to each member state's national database page | 26 links for 23 countries collected. The N-Lex pages for Greece, Portugal, Slovenia and Sweden had no link, so their official journals were added and still need checking |
| 1b | The same databases, searched directly | N-Lex multi-country search ([n-lex.europa.eu/n-lex/aggregated-search](https://n-lex.europa.eu/n-lex/aggregated-search)) | Available for 20 countries (see below) |
| 2 | Legislative websites of non-EU countries | N-Lex, non-EU countries ([n-lex.europa.eu/n-lex/related_links/related_links](https://n-lex.europa.eu/n-lex/related_links/related_links)) | 65 countries collected (April 2026) |
| 3 | "Legislative" links for each country | Law Library of Congress, [*Guide to Law Online: Nations of the World*](https://www.loc.gov/research-centers/law-library-of-congress/researcher-resources/guide-to-law-online/nations-of-the-world/) | Not yet collected. The site blocks automated access, so the links have to be gathered by hand |
| 4 | Additional registries identified by the RAs | The RAs' registry list (April 2026), plus the websites of the laws in the RA-coded dataset | 313 links for 180 countries in the RA list, and 93 websites for 54 countries in the RA-coded dataset |

The combined list of registry links is in `data/registries/registries.csv`, with one row per country, source and URL. It currently covers 185 countries and organizations. The N-Lex pages themselves are search forms, so they are used to find the registries rather than searched with `site:`.

### N-Lex multi-country search

N-Lex has its own search engine, which searches several national law websites at the same time. On 7 December 2026 it covered Austria, Bulgaria, Croatia, the Czech Republic, Denmark, Estonia, Finland, France, Germany, Hungary, Ireland, Italy, Latvia, the Netherlands, Poland, Portugal, Romania, Slovenia, Spain and Sweden. It also covered the United Kingdom, an EU member until 31 January 2020.

Search terms are entered in one language and matched against the EUROVOC thesaurus. Terms not in the thesaurus are machine-translated into the language of each national database. National search forms on N-Lex do not support truncation, so full words are needed. Results from this search can be compared with the `site:` results for the same countries.

### Queries

The search uses the query given under "Registry search" on the "Queries & methodology" page. That query is Ludvig Norman's revision of 23 April 2026, the latest version in the project correspondence. It removed the terms on artificial intelligence and emerging technologies and "gatekeeper", and added "online content", "order" and "ordinance".

The query translations made in April 2026 came from the earlier draft and still contained the removed terms. They have been replaced as follows:

- `data/queries/query_terms.tsv` holds the revised terms in 68 languages and scripts. The translations were drafted by Claude in December 2026 and are to be checked by a speaker or an RA before use.
- `scripts/build_queries.py` combines them into one query per country and language, in `data/queries/queries_by_country.csv`. That gives 419 queries for 250 countries and organizations.
- Each country is searched in its main legislative language and in English.
- Where the April 2026 choice was not a language in which laws are published, the language was changed. Abkhazia, South Ossetia and Transnistria use Russian, Burkina Faso and Niger use French, and Vanuatu uses French alongside English. Countries that publish laws in several languages are searched in each of them, for example Belgium, Switzerland and the Central Asian republics.
- Wildcards (`*`) are dropped because the search API ignores them.

The Gemini prompt (under "Prompt" on the "Queries & methodology" page) also received Ludvig Norman's additions ("acts" and "fines"). The April 2026 translated prompts predate those additions and would need updating if the prompt is used again. The proposed design does not use it.

### Cleaning the May 2026 entries

A whitelist and a blacklist of website domains are used to clean both the existing automated entries and the results of new searches. They are in `data/registries/whitelist.txt` and `data/registries/blacklist.txt`, and are applied by `scripts/classify_sources.py`. The first matching rule decides an entry's class:

1. **Official registry**: the domain is in the registry list.
2. **Non-official source**: the domain is on the blacklist. This covers aggregators, commercial legal databases, encyclopedias, NGOs, law firms, news and academic sites. It also covers UN-system databases that host copies of national laws (such as FAOLEX, NATLEX and WIPO Lex). Those databases still count as official for an organization's own instruments on regional pages.
3. **Official source**: the domain is on the whitelist or matches a government pattern (for example `.gov.xx`, `.gob.xx`, `.gouv.xx`, or names containing "parliament" or "gazette"). On regional-organization pages, the organization's own websites also count.
4. **Unverified source**: everything else. These domains are listed with their entry counts in `data/registries/unlisted_domains.csv`, so that each one can be added to the whitelist or the blacklist.

Applied to the 4,287 unconfirmed entries, the rules classed 816 as official registries, 1,526 as official sources, 736 as non-official sources and 1,209 as unverified (887 distinct domains). Entries from non-official sources are flagged for review rather than removed, because many describe relevant laws. For those, the official URL should be found.

## Planned collection protocol

The protocol is based on scripts already used in the project.

Searches are run through a Google Search API offered on RapidAPI (`google-search116`). The protocol follows `search_registries.py`, which was used for an April 2026 trial (9,262 results from 174 registry sites in 129 countries), and `google_search_collector.py`.

1. **Input.** One row per country and registry from `data/registries/registries.csv`, joined with that country's queries in `data/queries/queries_by_country.csv`.
2. **Query.** `site:<registry> <query>` is sent once for each of the country's queries (its legislative languages and English). Wildcards (`*`) are removed because the API does not support them. Each request sets the country (`gl`) and interface language (`hl`).
3. **Pagination.** Results are requested 10 at a time, up to 100 per query. Collection stops early when a page returns fewer than 10 results.
4. **Rate and resumption.** Requests are spaced about 0.7 seconds apart. Completed (country, registry, language) searches are recorded, so an interrupted run resumes where it stopped. Output is saved every 25 searches.
5. **Output.** One row per result: country, language, registry, query, query language, result URL, title and snippet. Duplicate URLs are removed.
6. **Cleaning.** Each result's domain is classed with the whitelist and blacklist. Results are compared with the RA-confirmed entries, which serve as the benchmark the project team agreed on.
7. **Documents.** Retained results are downloaded and converted to text, as for the May 2026 collection (`download_policies.py`, `check_urls.py`).

