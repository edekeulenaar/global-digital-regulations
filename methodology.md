# Queries and methodology

The Global Digital Regulation Dataset records laws, regulations and other government policies that regulate online content. The dataset was conceived by Ludvig Norman (Stockholm University), Daniëlle Flonk (John Cabot University), Faradj Koliev (Stockholm University) and Sandor Gorni (Stockholm University). Emillie de Keulenaar (University of Amsterdam) contributed the automated search. This page describes how the data are collected and coded.

## Unit of analysis

The main dataset has one row per piece of legislation or policy. An expanded version has one row per policy problem regulated within a piece of legislation, such as hate speech or disinformation, because a single law often covers several types of content. In the expanded version, the variables in the "types of content" section are combined into a single variable, `policy_cont`.

## Collection by research assistants

Research assistants (RAs) identify policies country by country. They use three kinds of sources:

- keyword searches in official government registries of legislation;
- prompts to AI tools;
- existing research repositories of regulations that cover parts of the period studied.

The search terms are mostly applied to the full texts of laws. Early searches entered one term at a time, without Boolean operators. A shared list of official legislative registries was compiled to make searches consistent across countries.

Since late 2026, RAs focus on collecting policy documents, and coding is done automatically (see Coding below).

## Registries of legislation

The list of official registries is compiled from three sources:

- **N-Lex** (European Union), which links to national legislation databases. Its "related links" page covers non-EU countries, and a separate search form covers EU member states.
- The **Guide to Law Online: Nations of the World** of the U.S. Law Library of Congress. Each country page has a "Legislative" section that links to collections of legislation and official bulletins.
- Additional registries identified by the RAs.

Some entries on the list lead directly to a legislative database. Others lead to general government websites, where the legislation is reached by navigating further.

## Automated search

An automated search was run to complement the RAs' work. It applies the same query to every registry, so that searches are uniform across countries. The aim is narrow and precise results, which RAs then expand as needed.

### Registry search

Each registry is searched with Google Search, limited to that registry's website with the `site:` operator (for example, `site:example.gov [query]`). The query is:

```
("digital" OR "online" OR "internet" OR "tech" OR "technology" OR "ICT"
 OR "information technology" OR "algorithmic" OR "online content"
 OR "online platform*" OR "social media" OR "digital service*"
 OR "online intermediar*" OR "search engine*")
AND
("law" OR "legislation" OR "act" OR "regulation" OR "directive" OR "policy"
 OR "statute" OR "bill" OR "order" OR "ordinance")
```

Terms about artificial intelligence and emerging technologies were removed from an earlier draft of the query to keep results focused on online content.

### Prompt

An earlier round used Google's Gemini model with search grounding, which lets the model use Google Search results. The model was given the following prompt for each country:

> List all laws, statutes, executive orders, ordinances, acts and government policies in [COUNTRY] that regulate online content. Include policies that address any of the following: disinformation, misinformation, fake news, hate speech, discriminatory content, terrorism, extremism, violent content, child sexual abuse material, defamation, national security, public order, government or state criticism, lèse-majesté, electoral integrity and political campaigning, religious morality and public decency, and protection of minors online. Also include policies that impose obligations on social media platforms, internet service providers (ISPs), streaming services, or messaging and VoIP applications — such as data retention, content reporting, service suspension, fines or corporate bans. For each policy found, return only its official name.

### Results

The automated search returns both relevant and irrelevant documents. The results were shared with the project team for checking. The team agreed to use policies already identified by the RAs as a benchmark for evaluating the automated results.

## Coding

Each policy is coded with a codebook of six sections:

1. **Policy metadata**: country, year and date of adoption, native and English names, policy number, URLs, entry into force, whether the policy is new or an amendment, repeal, fines (amount and turnover percentage), and any related supranational law.
2. **Type of legal instrument**: statute law; executive order or ordinance; soft law; international law or agreement.
3. **Types of content addressed**: disinformation; misinformation; government and state criticism; electoral integrity and campaigning; incitement to violence, threats and intimidation; public order; national security; hate speech and discriminatory content; religious and public morality; defamation; harmful content and protection of minors; terrorism; violent content; extremism; sexual abuse.
4. **Implementation instruments (techniques of control)**: individual liability of corporate representatives; corporate liability; extra-territorial jurisdiction; prison; suspension of services; data retention; reporting; naming and shaming; corporate ban.
5. **Entity targeted**: platform corporations; internet service providers; online publishers.
6. **Technology targeted**: social media platforms; streaming; messaging and Voice over Internet Protocol (VoIP) services; SSL/TLS encryption; VPNs.

Enforcement codes (section 4) and fines apply to the piece of legislation as a whole. They are not linked to specific types of content, because laws usually bundle several provisions with different penalties, and some penalties are set out in other laws such as the criminal code. Coding them at the provision level would require legal expertise in each country's jurisdiction.

### Manual and automated coding

RAs first coded policies manually in the qualitative-analysis programs NVivo and MAXQDA. The exports are merged into a master file with an R script that drops program-specific columns and orders the variables as in the codebook.

The project then moved to automated coding with Anthropic's Claude model, using the Claude Batch API. To test it, the model coded the law texts for 10 countries without seeing the human codes, and its codes were compared with the human coding. Before review, the two agreed on 86.2% of codes across 41 policies (Cohen's kappa = 0.68). RAs are reviewing the discrepancies to refine the coding instructions before the full dataset is coded.

## Linked data

The dataset has been merged with country-level data from the Varieties of Democracy (V-Dem) project, including its Digital Society indicators, and with V-Party data on governing parties.

## Entries on this website

The website combines two sets of entries.

- Entries marked **✓ Confirmed (RA)** were found and coded by the RAs.
- Greyed-out entries come from an automated collection made in April and May 2026. In that collection, Gemini with search grounding was asked for each country's policies (prompt above), and each answer was returned as a policy name and a URL. Each URL was then checked: unreachable pages were marked inactive, and pages whose title did not match the policy name were marked inaccurate. The linked document was downloaded and converted to text. These entries have not been confirmed.

Each entry's source website is classed as an **official registry** (listed in the registry list), an **official source** (a government, parliament, official-gazette or regulator website), a **non-official source** (aggregators, commercial databases, encyclopedias, NGOs, law firms, news and academic sites), or an **unverified source** (not yet classified). The lists are in `data/registries/`. Entries may also carry review flags, such as duplicate or inactive URLs, which are explained in the repository's `CLEANING.md`. The "Confirmed regulations only" option in the sidebar hides all unconfirmed entries.

## Proposed query design, December 2026

*This section describes a proposed design. It has not yet been carried out.*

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

The search uses the query under "Registry search" on this page. That query is Ludvig Norman's revision of 23 April 2026, the latest version in the project correspondence. It removed the terms on artificial intelligence and emerging technologies and "gatekeeper", and added "online content", "order" and "ordinance".

The query translations made in April 2026 came from the earlier draft and still contained the removed terms. They have been replaced as follows:

- `data/queries/query_terms.tsv` holds the revised terms in 68 languages and scripts. The translations were drafted by Claude in December 2026 and are to be checked by a speaker or an RA before use.
- `scripts/build_queries.py` combines them into one query per country and language, in `data/queries/queries_by_country.csv`. That gives 419 queries for 250 countries and organizations.
- Each country is searched in its main legislative language and in English.
- Where the April 2026 choice was not a language in which laws are published, the language was changed. Abkhazia, South Ossetia and Transnistria use Russian, Burkina Faso and Niger use French, and Vanuatu uses French alongside English. Countries that publish laws in several languages are searched in each of them, for example Belgium, Switzerland and the Central Asian republics.
- Wildcards (`*`) are dropped because the search API ignores them.

The Gemini prompt (under "Prompt") also received Ludvig Norman's additions ("acts" and "fines"). The April 2026 translated prompts predate those additions and would need updating if the prompt is used again. The proposed design does not use it.

### Cleaning the May 2026 entries

A whitelist and a blacklist of website domains are used to clean both the existing automated entries and the results of new searches. They are in `data/registries/whitelist.txt` and `data/registries/blacklist.txt`, and are applied by `scripts/classify_sources.py`. The first matching rule decides an entry's class:

1. **Official registry**: the domain is in the registry list.
2. **Non-official source**: the domain is on the blacklist. This covers aggregators, commercial legal databases, encyclopedias, NGOs, law firms, news and academic sites. It also covers UN-system databases that host copies of national laws (such as FAOLEX, NATLEX and WIPO Lex). Those databases still count as official for an organization's own instruments on regional pages.
3. **Official source**: the domain is on the whitelist or matches a government pattern (for example `.gov.xx`, `.gob.xx`, `.gouv.xx`, or names containing "parliament" or "gazette"). On regional-organization pages, the organization's own websites also count.
4. **Unverified source**: everything else. These domains are listed with their entry counts in `data/registries/unlisted_domains.csv`, so that each one can be added to the whitelist or the blacklist.

Applied to the 4,287 unconfirmed entries, the rules classed 816 as official registries, 1,526 as official sources, 736 as non-official sources and 1,209 as unverified (887 distinct domains). Entries from non-official sources are flagged for review rather than removed, because many describe relevant laws. For those, the official URL should be found.

## Planned collection protocol

*This section describes a planned protocol based on scripts already used in the project. It has not yet been carried out.*

Searches are run through a Google Search API offered on RapidAPI (`google-search116`). The protocol follows `search_registries.py`, which was used for an April 2026 trial (9,262 results from 174 registry sites in 129 countries), and `google_search_collector.py`.

1. **Input.** One row per country and registry from `data/registries/registries.csv`, joined with that country's queries in `data/queries/queries_by_country.csv`.
2. **Query.** `site:<registry> <query>` is sent once for each of the country's queries (its legislative languages and English). Wildcards (`*`) are removed because the API does not support them. Each request sets the country (`gl`) and interface language (`hl`).
3. **Pagination.** Results are requested 10 at a time, up to 100 per query. Collection stops early when a page returns fewer than 10 results.
4. **Rate and resumption.** Requests are spaced about 0.7 seconds apart. Completed (country, registry, language) searches are recorded, so an interrupted run resumes where it stopped. Output is saved every 25 searches.
5. **Output.** One row per result: country, language, registry, query, query language, result URL, title and snippet. Duplicate URLs are removed.
6. **Cleaning.** Each result's domain is classed with the whitelist and blacklist. Results are compared with the RA-confirmed entries, which serve as the benchmark the project team agreed on.
7. **Documents.** Retained results are downloaded and converted to text, as for the May 2026 collection (`download_policies.py`, `check_urls.py`).

