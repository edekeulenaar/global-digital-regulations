# Review flags

`scripts/flag_for_review.py` adds two fields to every policy in `data/countries/*.json`. It does **not** delete anything. Each flag is a reason to look at an entry, not a decision.

- `year`: the last four-digit year (1940–2029) found in the native or translated title, or `null` if there isn't one.
- `review_flags`: a list made of the flags below.

| Flag | Rule | Typical action |
|---|---|---|
| `duplicate_url` | Same normalized URL (host + path) as an earlier entry for the same country or organization | Remove one, or fix the URL if two different laws point to the same page |
| `duplicate_title` | Same normalized English title as an earlier entry (checked only if the URL differs) | Remove the duplicate |
| `regional_copy_of_national` | A regional-organization page lists a title that also appears under a country | Remove from the regional page unless the organization itself adopted it |
| `secondary_source` | Domain is an aggregator, encyclopedia, law-firm or NGO site, or a UN/WIPO/FAO/ILO database (list in the script) | Replace with the official registry or gazette URL |
| `url_inactive` / `url_inaccurate` | Taken from the existing `url_status` | Find a working official URL |
| `no_text` | `has_text` is false | Fetch the text or remove |
| `non_legal_document` | Title is a strategy, report, action plan, roadmap or code of conduct. Also news, article, study or guide when the title has no legal-instrument word | Keep only if in scope (soft law), otherwise remove |
| `off_topic_candidate` | The English title has none of the digital or online-content keywords in `TOPIC` (only checked for translated Latin-script titles) | Check the text. General criminal codes and constitutions are often still relevant |
| `before_1980` | Parsed `year` is before 1980 (scope decision, 7 Dec 2026) | Keep if amended after 1980 or still in force and relevant, otherwise remove |

The script also sets `regional: false` in `data/index.json` for four countries that were listed as regional organizations: Central African Republic, Sahrawi Arab Democratic Republic, Saudi Arabia and United Arab Emirates.

`data/review/flagged_entries.csv` lists every flagged entry with empty `decision (keep/remove/fix)` and `reviewer_note` columns, for the review itself. The site shows flags as ⚑ tags, and a country page has a "Hide entries flagged for review" box.

Re-run after editing data: `python3 scripts/flag_for_review.py` (no dependencies; safe to run more than once).
