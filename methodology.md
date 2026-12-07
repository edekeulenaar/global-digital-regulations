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

A proposed new query design is described on a separate page, "Proposed query design, December 2026".
