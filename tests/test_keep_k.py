"""K. 검색 /search/ — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase, Screen


def results(screen):
    """결과 한 줄마다 (라벨이 붙은 제목, 링크)."""
    main = screen.region("main")
    return [text for level, text in main.headings if level == 4], [link for link in main.links]


class KeepKTests(KeepTestCase):
    # `?q=bread`로 검색하면 블로그 글, 빵, 매장 중 맞는 것이 나온다 (DB 검색 백엔드) — `search/views.py:26-36`, `settings/base.py:179`
    def test_k1_search_results(self):
        for name in ("search-bread", "search-yeast", "search-london"):
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(results(act), results(exp))
        exp, _ = self.screens("search-bread")
        hrefs = [href for _, href in results(exp)[1]]
        self.assertKeep(True, [any(h.startswith("/breads/") for h in hrefs) and any(h.startswith("/blog/") for h in hrefs)],
                        "빵과 블로그 글")

    # 결과 앞에 "Blog post:", "Location:", "Bread" 라벨이 붙는다 — `templates/search/search_results.html:21-25`
    def test_k2_result_labels(self):
        exp, act = self.screens("search-bread")
        self.assertEqual(results(act)[0], results(exp)[0])
        self.assertKeep("Blog post: Bread and Circuses", results(exp)[0], "블로그 라벨")
        self.assertKeep("Bread Bagel", results(exp)[0], "빵 라벨(⚑ 원본 그대로: 콜론이 없다 — N-9)")
        exp, act = self.scenario_screens("k2-location-label", "search-vik")
        self.assertEqual(results(act), results(exp))
        self.assertKeep("Location: Vik", results(exp)[0], "매장 라벨")

    # 결과마다 페이지의 검색 설명(search_description)이 함께 나온다 — `templates/search/search_results.html:29`
    def test_k3_search_description(self):
        exp, act = self.scenario_screens("k3-search-description", "search-yeast")
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertKeep("All about wild yeast and sourdough.", exp.region("main").lines, "검색 설명")

    # 한 페이지에 10개씩 나오고 `?page=N`으로 넘긴다 — `search/views.py:48-54`
    def test_k4_ten_per_page(self):
        expected, actual = self.scenario("d1-more-breads")
        counts = []
        for response in ("search-bread", "search-bread-page-2"):
            exp, act = Screen(expected["responses"][response]["body"]), Screen(actual["responses"][response]["body"])
            counts.append(len(results(exp)[0]))
            with self.subTest(response):
                self.assertEqual(results(act), results(exp))
        self.assertKeep([10, 1], [counts], "한 쪽에 10개, 2쪽에 나머지")

    # 검색어가 없으면 "You didn't search for anything!", 결과가 없으면 "No results found"가 나온다 — `templates/search/search_results.html:34`, `:36`
    def test_k5_empty_and_no_results(self):
        for name in ("search-empty", "search-zzz"):
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("main").lines, exp.region("main").lines)
        exp, _ = self.screens("search-empty")
        # 원본 글자는 굽은 따옴표(’)다. keep.md는 곧은 따옴표(')로 적었다
        self.assertKeep("You didn’t search for anything!", exp.region("main").lines, "검색어 없음")
        exp, _ = self.screens("search-zzz")
        self.assertKeep("No results found", exp.region("main").lines, "결과 없음")

    # 검색할 때마다 검색어 조회수가 기록된다 (검색 프로모션 기능이 쓴다) — `search/views.py:38-41`
    def test_k6_search_hits_recorded(self):
        expected, actual = self.scenario("k6-search-hits")
        self.assertEqual(actual["facts"], expected["facts"])
        self.assertKeep(2, [expected["facts"]["bread_hits_added"]], "두 번 검색하면 조회수 2")
