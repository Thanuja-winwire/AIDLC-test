def test_US2_AC1_lists_only_published_courses(client, make_course):
    make_course("Intro to Python", "Learn basics", "Programming", "published")
    make_course("Secret Draft", "Not ready", "Programming", "draft")

    res = client.get("/api/courses")

    assert res.status_code == 200
    titles = [c["title"] for c in res.json()]
    assert titles == ["Intro to Python"]
    assert res.json()[0]["instructor_name"] == "Ida Instructor"


def test_US2_AC2_keyword_search_matches_title_or_description(client, make_course):
    make_course("Python for Beginners", "Start coding", "Programming")
    make_course("Data Analysis", "Uses PYTHON and pandas", "Data")
    make_course("Cooking 101", "Pasta and sauces", "Lifestyle")

    res = client.get("/api/courses", params={"q": "python"})

    assert res.status_code == 200
    assert {c["title"] for c in res.json()} == {"Python for Beginners", "Data Analysis"}


def test_US2_AC3_category_filter(client, make_course):
    make_course("Python for Beginners", "Start coding", "Programming")
    make_course("Data Analysis", "pandas", "Data")

    res = client.get("/api/courses", params={"category": "data"})

    assert [c["title"] for c in res.json()] == ["Data Analysis"]


def test_US2_AC3_keyword_and_category_combine(client, make_course):
    make_course("Python Data Science", "", "Data")
    make_course("Python Basics", "", "Programming")

    res = client.get("/api/courses", params={"q": "python", "category": "Data"})

    assert [c["title"] for c in res.json()] == ["Python Data Science"]


def test_US2_AC4_no_matches_returns_empty_list(client, make_course):
    make_course("Python Basics", "", "Programming")

    res = client.get("/api/courses", params={"q": "zzz-nothing"})

    assert res.status_code == 200
    assert res.json() == []
