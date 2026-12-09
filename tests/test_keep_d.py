"""D. 빵 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase, Screen


def titles(screen):
    return [text for level, text in screen.region("main").headings if level == 2]


def pager(screen):
    """쪽 이동 부분: 빵 카드 링크(/breads/…)가 아닌 본문 링크."""
    return [link for link in screen.region("main").links if not link[1].startswith("/breads/")]


class KeepDTests(KeepTestCase):
    # `/breads/` 목록에 빵이 최근 발행순으로 한 페이지에 12개씩 나온다 — `breads/models.py:184`, `:197`
    def test_d1_list_order_and_page_size(self):
        exp, act = self.screens("page-breads")
        self.assertEqual(titles(act), titles(exp))
        self.assertKeep(11, [len(titles(exp))], "예제 데이터의 빵 수(한 쪽)")
        expected, actual = self.scenario("d1-more-breads")
        for response in ("breads", "breads-page-2"):
            exp, act = Screen(expected["responses"][response]["body"]), Screen(actual["responses"][response]["body"])
            with self.subTest(response):
                self.assertEqual(titles(act), titles(exp))
        first = titles(Screen(expected["responses"]["breads"]["body"]))
        self.assertKeep(12, [len(first)], "한 쪽에 12개(빵 16개일 때)")
        self.assertKeep("Test bread 5", first[:1], "최근 발행순: 가장 늦게 발행한 빵이 먼저")

    # 목록 각 항목에 사진(180×180), 이름, Origin, Type이 보인다 — `templates/breads/breads_index_page.html:28`, `:31`
    def test_d2_list_items(self):
        exp, act = self.screens("page-breads")
        exp, act = exp.region("main"), act.region("main")
        self.assertEqual(act.images, exp.images)
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual([h for _, h in act.links], [h for _, h in exp.links])
        self.assertKeep("Origin Japan", exp.lines, "Origin")
        self.assertKeep("Type Sweet bun", exp.lines, "Type")
        self.assertKeep(True, [all("fill-180x180" in src for _, src in exp.images)], "사진 180×180")

    # 페이지 이동이 동작한다: `?page=N`, previous/next. 숫자가 아니면 1쪽, 범위를 벗어나면 마지막 쪽이 나온다 — `breads/models.py:200-203`, `templates/includes/pagination.html`
    def test_d3_paging(self):
        for name in ("page-breads", "breads-page-2", "breads-page-abc", "breads-page-99"):
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(titles(act), titles(exp))
                self.assertEqual(pager(act), pager(exp))
        expected, actual = self.scenario("d1-more-breads")
        screens = {}
        for response in ("breads", "breads-page-2", "breads-page-abc", "breads-page-99"):
            exp, act = Screen(expected["responses"][response]["body"]), Screen(actual["responses"][response]["body"])
            screens[response] = exp
            with self.subTest(response):
                self.assertEqual(titles(act), titles(exp))
                self.assertEqual(pager(act), pager(exp))
        self.assertKeep(titles(screens["breads"]), [titles(screens["breads-page-abc"])], "숫자가 아니면 1쪽")
        self.assertKeep(titles(screens["breads-page-2"]), [titles(screens["breads-page-99"])], "범위 밖이면 마지막 쪽")
        # ⚑ 원본 그대로: 쪽 이동 링크가 ?page=&page=2 모양이다(N-5)
        self.assertKeep(("2", "?page=&page=2"), pager(screens["breads"]), "쪽 이동 링크")

    # 상세 화면(예: `/breads/anpan/`)에 제목, 사진(가로 500), 소개, 본문, Origin, Type, Ingredients 목록이 보인다 — `templates/breads/bread_page.html:34`, `:40`, `:47`
    def test_d4_bread_detail(self):
        exp, act = self.screens("page-breads-anpan")
        exp, act = exp.region("main"), act.region("main")
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual(act.images, exp.images)
        self.assertKeep(["Origin", "Type"], [[t for _, t in exp.headings if t in ("Origin", "Type")]], "Origin · Type")
        self.assertKeep(True, [all("width-500" in src for _, src in exp.images)], "사진 가로 500")
        exp, act = self.scenario_screens("d4-bread-ingredients", "anpan")
        self.assertEqual(act.region("main").after_heading("Ingredients").lines,
                         exp.region("main").after_heading("Ingredients").lines)
        self.assertKeep(5, [len(exp.region("main").after_heading("Ingredients").lines)], "재료 목록")
