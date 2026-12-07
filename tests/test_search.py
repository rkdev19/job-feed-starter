from jobfeed.feed import load, search, fresher_feed, dedupe
from app import app

JOBS = load()

def test_planted_duplicates_removed_but_distinct_posts_kept():
    # J301-J325 repeat earlier posts with ?utm_source=feed; nothing else is a duplicate.
    assert len(dedupe(JOBS)) == 300

def test_search_filters_city_alias_and_role_case_insensitive():
    res = search(JOBS, city="bangalore", role_contains="FRONTEND")
    assert res and all(j["city"] == "Bengaluru" and "frontend" in j["title"].lower() for j in res)

def test_search_is_newest_first_and_fresher_only_by_default():
    res = search(JOBS)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)
    assert len(res) == len(fresher_feed(JOBS))
    assert len(search(JOBS, fresher_only=False)) == 300

def test_endpoint():
    r = app.test_client().get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    body = r.get_json()
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
