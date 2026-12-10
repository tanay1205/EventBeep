from jobfeed.feed import load, search, fresher_feed, is_fresher

JOBS = load("data/jobs.json")


def test_search_city_alias_and_query():
    res = search(JOBS, city="pune", role_contains="ANALYST")
    assert res and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in res)
    assert all(is_fresher(j) for j in res)


def test_search_sorted_newest_first():
    dates = [j["posted_on"] for j in search(JOBS)]
    assert dates == sorted(dates, reverse=True)


def test_search_bangalore_matches_bengaluru():
    assert search(JOBS, city="Bangalore") == search(JOBS, city="bengaluru")


def test_fresher_only_false_includes_senior_posts():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))


def test_no_duplicate_urls_in_feed():
    urls = [j["url"].split("?")[0] for j in fresher_feed(JOBS)]
    assert len(urls) == len(set(urls))


def test_senior_duplicate_does_not_hide_fresher_post():
    ids = {j["id"] for j in fresher_feed(JOBS)}
    assert "J125" in ids  # listed after a '2+ years' post with same company/title/city
