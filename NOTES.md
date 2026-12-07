# NOTES
- **Broke 1:** `min_years` took the *last* number, so "0-2 yrs" read as 2 and "1-3 years" as 3. Those freshers vanished. Now takes the smallest number.
- **Broke 2:** `normalize_city` looked up aliases case-sensitively ("bangalore" hit, "Bangalore" missed). Now lowercases before the lookup and collapses spaces.
- **Broke 3:** `dedupe` compared raw strings, so "DATA ANALYST"/"pune"/`?utm_source=feed` copies survived. Key is now lowercased company + title + normalized city + URL with utm_*/gclid/fbclid stripped.
- **Judgment call:** the URL is part of the key. In the data, J301–J325 are the only real repeats (same link + utm). 56 other company+title+city groups have different links and experience levels, so they're different posts and are kept. Result: 300 unique posts, fresher feed 132 → 206.
- **Added (backend track):** `search(jobs, city, role_contains, fresher_only=True)`: city matched via aliases, case-insensitive title match, newest first (id breaks ties). Flask `GET /jobs?city=&q=&fresher=` in `app.py`, deployed on Vercel (zero-config Flask). 4 new tests in `tests/test_search.py`. Original tests unchanged.
- **Threw away:** fuzzy title matching, pagination, and a database. Overkill for 325 rows, so it stays in memory. I also didn't try to guess which duplicate is "best". First one wins.
- **Limits:** "Navi Mumbai → Mumbai" alias kept as given, though they're arguably different cities. Experience text with no number and no fresher/intern word gives `None` and gets excluded. Dates assumed ISO `YYYY-MM-DD`.
