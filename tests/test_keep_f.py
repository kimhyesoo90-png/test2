"""F. 매장 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/). 시각은 2022-04-11(월) 10:00으로 고정."""
from tests.reading import KeepTestCase

STATUS = ("This location is currently open", "Sorry, this location is currently closed")


class KeepFTests(KeepTestCase):
    def locations(self):
        return [n for n in self.page_names() if n.startswith("page-locations-")]

    # `/locations/` 목록이 이름순으로 나온다 — `locations/models.py:117`
    def test_f1_list_order(self):
        exp, act = self.screens("page-locations")
        names = [h for level, h in exp.region("main").headings if level > 1]  # 화면 제목(h1)은 뺀다
        self.assertEqual([h for level, h in act.region("main").headings if level > 1], names)
        self.assertKeep(sorted(names), [names], "이름순")

    # 목록 각 항목에 사진(660×270), 이름, 주소, Google 지도로 가는 "Map" 단추(`https://google.com/maps/?q=위도,경도`)가 있다 — `templates/locations/locations_index_page.html:28`
    def test_f2_list_items(self):
        exp, act = self.screens("page-locations")
        exp, act = exp.region("main"), act.region("main")
        self.assertEqual(act.images, exp.images)
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual(act.links, exp.links)
        maps = [link for link in exp.links if link[0] == "Map"]
        self.assertKeep(True, [bool(maps) and all(h.startswith("https://google.com/maps/?q=") for _, h in maps)],
                        "Map 단추")
        self.assertKeep(True, [all("fill-660x270" in src for _, src in exp.images)], "사진 660×270")

    # 상세 화면(예: `/locations/london/`)에 "This location is currently open" 또는 "Sorry, this location is currently closed" 문구가 보인다 — `templates/locations/location_page.html:23`, `:25` (N-1, N-2 참고)
    def test_f3_open_status(self):
        for name in self.locations():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual([l for l in act.lines if l in STATUS], [l for l in exp.lines if l in STATUS])
        exp, _ = self.screens("page-locations-london")
        # ⚑ 원본 그대로: 화 · 목은 늘 닫힘으로 판단하고, 서버 시각 기준이다(N-1, N-2). 고정 시각은 월요일이다
        self.assertKeep("This location is currently open", exp.lines, "영업 상태")

    # 상세 화면에 요일별 영업시간이 보이고, 쉬는 날은 "Closed"로 나온다 — `templates/locations/location_page.html:43`, `:49`
    def test_f4_opening_hours(self):
        for name in self.locations():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("main").after_heading("Opening hours").lines,
                                 exp.region("main").after_heading("Opening hours").lines)
        exp, _ = self.screens("page-locations-london")
        self.assertKeep("FRI: Closed", exp.region("main").after_heading("Opening hours").lines, "쉬는 날")

    # 영업시간마다 `<time itemprop="openingHours" datetime="MON: 08:00 - 18:00 UTC">` 형태의 기계가 읽는 표기가 붙는다. 화면에는 보이지 않는다 — `templates/locations/location_page.html:45`
    def test_f5_machine_readable_hours(self):
        for name in self.locations():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual([t["datetime"] for t in act.times], [t["datetime"] for t in exp.times])
        exp, _ = self.screens("page-locations-new-york")
        self.assertKeep("MON: 08:00 - 18:00 UTC", [t["datetime"] for t in exp.times], "<time datetime>")

    # 상세 화면에 주소와 본문이 보인다
    def test_f6_address_and_body(self):
        for name in self.locations():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("main").lines, exp.region("main").lines)
        exp, _ = self.screens("page-locations-london")
        self.assertKeep("Klettsvegi 1,", exp.region("main").after_heading("Address").lines, "주소")
