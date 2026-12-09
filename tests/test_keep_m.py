"""M. 데이터와 오류 화면 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase

MENU = "navigation:Primary site navigation"


class KeepMTests(KeepTestCase):
    # DB의 페이지 30개와 이미지 37개가 올린 뒤에도 그대로다 — `notes/request.md:13`
    def test_m1_site_data_counts(self):
        # 테스트 DB(셋업과 같은 예제 데이터)의 수다. 실제 DB(bakerydemodb)는 CONTRACT C6에서 사람이 본다
        pages, act_pages = self.datas("api-pages")
        images, act_images = self.datas("api-images")
        self.assertEqual((act_pages["meta"]["total_count"], act_images["meta"]["total_count"]),
                         (pages["meta"]["total_count"], images["meta"]["total_count"]))
        self.assertKeep((30, 37), [(pages["meta"]["total_count"], images["meta"]["total_count"])], "페이지 · 이미지 수")

    # 없는 주소에 가면 404와 함께 "Page not found" 화면이 나온다 (공통 머리말과 바닥글 포함) — `templates/404.html:3`, `:8`
    def test_m2_not_found(self):
        exp, act = self.screens("not-found")
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertEqual(act.region(MENU).links, exp.region(MENU).links)
        self.assertEqual(act.region("contentinfo").lines, exp.region("contentinfo").lines)
        self.assertKeep("Page not found", exp.region("main").lines, "404 화면")
        self.assertKeep(True, [bool(exp.region(MENU).links) and bool(exp.region("contentinfo").lines)],
                        "공통 머리말과 바닥글")

    # 500 템플릿이 그대로 있다 — `templates/500.html`
    def test_m3_server_error_page(self):
        exp, act = self.scenario_screens("m3-server-error", "server-error")
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual(act.title, exp.title)
        self.assertKeep("Internal server error", exp.lines, "500 화면")
