# Review flags

`scripts/flag_for_review.py` adds two fields to every policy in `data/countries/*.json`. It does **not** delete anything. Each flag is a reason to look at an entry, not a decision.

- `year`: the last four-digit year (1940–2029) found in the native or translated title, or `null` if there isn't one.
- `review_flags`: a list made of the flags below.

| Flag | Rule | Typical action |
|---|---|---|
| `duplicate_url` | Same normalized URL (host + path) as an earlier entry for the same country or organization | Remove one, or fix the URL if two different laws point to the same page |
| `duplicate_title` | Same normalized English title as an earlier entry (checked only if the URL differs) | Remove the duplicate |
| `regional_copy_of_national` | A regional-organization page lists a title that also appears under a country | Remove from the regional page unless the organization itself adopted it |
| `blacklisted_source` | `source_class` is `blacklist` (see Source classes below) | Replace with the official registry or gazette URL |
| `url_inactive` / `url_inaccurate` | Taken from the existing `url_status` | Find a working official URL |
| `no_text` | `has_text` is false | Fetch the text or remove |
| `non_legal_document` | Title is a strategy, report, action plan, roadmap or code of conduct. Also news, article, study or guide when the title has no legal-instrument word | Keep only if in scope (soft law), otherwise remove |
| `off_topic_candidate` | The English title has none of the digital or online-content keywords in `TOPIC` (only checked for translated Latin-script titles) | Check the text. General criminal codes and constitutions are often still relevant |
| `before_1980` | Parsed `year` is before 1980 (scope decision, 7 Dec 2026) | Keep if amended after 1980 or still in force and relevant, otherwise remove |

The script also sets `regional: false` in `data/index.json` for four countries that were listed as regional organizations: Central African Republic, Sahrawi Arab Democratic Republic, Saudi Arabia and United Arab Emirates.

`data/review/flagged_entries.csv` lists every flagged entry with empty `decision (keep/remove/fix)` and `reviewer_note` columns, for the review itself. The site shows flags as ⚑ tags, and a country page has a "Hide entries flagged for review" box.

Re-run after editing data: `python3 scripts/flag_for_review.py` (no dependencies; safe to run more than once).

# RA-confirmed entries

`scripts/merge_ra_dataset.py` reads the RA-coded dataset (`data/ra/content_data_2026-09-30.csv`: 241 laws, 55 countries, received 30 Sep 2026). For each law it looks for an existing entry in the same country:

- A match is the most similar English title, with difflib ratio ≥ 0.8. A shared URL adds 0.15 when the title ratio is at least 0.5.
- There is no match when the titles cite numbers that don't fit together, or when only one of the two titles is an amendment.

A matched entry gets `confirmed: true` and an `ra` block with the RA coding (year, dates, legal instrument, content addressed, enforcement, entity and technology targeted). An RA law with no match is added as a new entry with id `ra-<row>` and no stored text.

On the site, confirmed entries are listed first with a "✓ Confirmed (RA)" tag and their content codes. Entries from the automated search are greyed out. The sidebar shows how many entries in each country are confirmed.

Confirmed entries only get data-quality flags (duplicate, URL, secondary source). They are never flagged as off-topic, non-legal or before 1980.

The order to run after new RA data arrives: `python3 scripts/merge_ra_dataset.py path/to/new.csv && python3 scripts/flag_for_review.py`.

# Source classes

`scripts/classify_sources.py` sets `source_class` on every entry. The four classes are `registry`, `official`, `blacklist` and `unlisted`. They are built from `data/registries/registries.csv`, `whitelist.txt`, `blacklist.txt` and the patterns in the script. Domains not yet classified are listed in `data/registries/unlisted_domains.csv`, so they can be added to one of the lists.

The full order to run after any data change:

```
python3 scripts/merge_ra_dataset.py      # if the RA data changed
python3 scripts/classify_sources.py
python3 scripts/flag_for_review.py
```
