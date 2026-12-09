"""C. 홈 / — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase


def distinct(hrefs):
    return list(dict.fromkeys(hrefs))


class KeepCTests(KeepTestCase):
    def home(self):
        exp, act = self.screens("page-home")
        return exp.region("main"), act.region("main")

    # 히어로 영역에 배경 이미지(1920×600), 제목, 소개 문구, CTA 링크가 보이고, CTA를 누르면 `/about/`으로 간다 — `templates/base/home_page.html:7-21`
    def test_c1_hero_and_cta(self):
        exp, act = self.home()

        def hero(screen):
            return screen.images[:1], screen.lines[:3], screen.links[:1]

        self.assertEqual(hero(act), hero(exp))
        self.assertKeep(True, ["fill-1920x600" in exp.images[0][1]], "히어로 배경 1920×600")
        self.assertKeep(("Learn more about Wagtail", "/about/"), exp.links[:1], "CTA 링크")
        self.assertEqual(self.client.get(exp.links[0][1]).status_code, 200)

    # CTA 링크 대상이 비어 있으면 CTA 문구가 링크 없이 글자로만 나온다 — `templates/base/home_page.html:17-20`
    def test_c2_cta_without_link(self):
        exp, act = self.scenario_screens("c2-cta-without-link", "home")
        exp, act = exp.region("main"), act.region("main")

        def cta(screen):
            return [line for line in screen.lines if line == "Learn more about Wagtail"], \
                   [link for link in screen.links if link[0] == "Learn more about Wagtail"]

        self.assertEqual(cta(act), cta(exp))
        self.assertKeep((["Learn more about Wagtail"], []), [cta(exp)], "링크 없는 CTA 글자")

    # 프로모 영역에 이미지(200×200), 제목, 본문이 보인다 — `templates/base/home_page.html:31`
    def test_c3_promo(self):
        exp, act = self.home()

        def promo(screen):
            return screen.images[1:2], screen.after_heading("Our most excellent bread").lines

        self.assertEqual(promo(act), promo(exp))
        self.assertKeep(True, ["fill-200x200" in exp.images[1][1]], "프로모 이미지 200×200")

    # 추천 영역 1 "Breads"에 빵이 최대 4개 보인다 — `templates/base/home_page.html:43` (N-7 참고)
    def test_c4_featured_breads(self):
        exp, act = self.home()

        def breads(screen):
            part = screen.after_heading("Breads")
            return distinct(h for _, h in part.links if h.startswith("/breads/")), part.images

        self.assertEqual(breads(act), breads(exp))
        self.assertKeep(4, [len(breads(exp)[0])], "추천 빵 수(⚑ 원본 그대로: 관리 화면 도움말은 3개 — N-7)")

    # 추천 영역 2 "Locations"에 매장이 3개 보이고, 소개글이 15단어로 잘린다 — `templates/base/home_page.html:83`, `:92`
    def test_c5_featured_locations(self):
        exp, act = self.home()

        def locations(screen):
            part = screen.after_heading("Locations")
            return distinct(h for _, h in part.links if h.startswith("/locations/")), part.lines

        self.assertEqual(locations(act), locations(exp))
        hrefs, lines = locations(exp)
        intros = [i.text for i in exp.after_heading("Locations").items if i.kind == "line" and not i.level]
        self.assertKeep(3, [len(hrefs)], "추천 매장 수")
        self.assertKeep([15] * 3, [[len(t.rstrip(" …").split()) for t in intros]], "소개글 15단어")

    # 추천 영역 3 "Blog"에 글이 최대 6개 보인다 — `templates/base/home_page.html:108`
    def test_c6_featured_blog(self):
        exp, act = self.home()

        def posts(screen):
            part = screen.after_heading("Blog")
            return distinct(h for _, h in part.links if h.startswith("/blog/")), part.lines

        self.assertEqual(posts(act), posts(exp))
        self.assertKeep(6, [len(posts(exp)[0])], "추천 글 수")

    # 본문 블록(StreamField)이 보인다 (J 참고)
    def test_c7_body_blocks(self):
        exp, act = self.home()
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual(act.links, exp.links)
        self.assertKeep(True, [any(line.startswith("Bread is a staple food") for line in exp.lines)], "홈 본문 문단")
