"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"gclid", "fbclid", "ref", "source"}  # plus anything starting with utm_
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(path="data/jobs.json"):
    # Fall back to the repo copy so the loader works from any working directory.
    if not os.path.isabs(path) and not os.path.exists(path):
        path = os.path.join(_REPO_ROOT, path)
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())  # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _clean_url(url):
    """Same link with tracking params (utm_*, gclid...) and #fragment removed."""
    if not url:
        return ""
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))

def _key(job):
    return (" ".join(job["company"].split()).lower(),
            " ".join(job["title"].split()).lower(),
            normalize_city(job["city"]),
            _clean_url(job.get("url")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring case and tracking params."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean feed filtered by city (alias/case-insensitive) and a title substring, newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        needle = " ".join(role_contains.split()).lower()
        pool = [j for j in pool if needle in " ".join(j["title"].split()).lower()]
    # ISO dates sort correctly as strings; id breaks ties so output is stable.
    return sorted(pool, key=lambda j: (j.get("posted_on", ""), j.get("id", "")), reverse=True)
