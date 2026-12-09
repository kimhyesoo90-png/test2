"""L. 외부 연동 API와 외부 서비스 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/).

API 응답은 항목 이름(키)과 값을 정확히 견준다. 새 판이 키를 더해도 실패한다(N-4는 아직 정하지 않았다).
"""
import re

from tests.reading import KeepTestCase


def sitemap(body):
    text = body.decode("utf-8")
    return re.findall(r"<loc>([^<]*)</loc>\s*(?:<lastmod>([^<]*)</lastmod>)?", text)


class KeepLTests(KeepTestCase):
    # `/api/v2/pages/`가 `{"meta":{"total_count":30},"items":[…]}` 구조로 응답한다
    def test_l1_pages_listing_shape(self):
        exp, act = self.datas("api-pages")
        self.assertEqual(sorted(act), sorted(exp))
        self.assertEqual(act["meta"], exp["meta"])
        self.assertKeep({"meta": {"total_count": 30}}, [{"meta": exp["meta"]}], "목록 구조")

    # 각 항목에 `id`, `title`, `meta.type`(예: `breads.BreadPage`), `meta.detail_url`, `meta.html_url`, `meta.slug`, `meta.first_published_at`, `meta.locale`의 이름과 값이 그대로다 (N-3, N-4 참고)
    def test_l2_page_item_fields(self):
        exp, act = self.datas("api-pages")
        self.assertEqual(act["items"], exp["items"])
        item = exp["items"][0]
        self.assertKeep(["id", "meta", "title"], [sorted(item)], "항목 키")
        self.assertKeep(["detail_url", "first_published_at", "html_url", "locale", "slug", "type"],
                        [sorted(item["meta"])], "meta 키")
        # ⚑ 원본 그대로: 주소에 http://127.0.0.1:8000 이 들어간다(N-3)
        self.assertKeep("http://127.0.0.1:8000/", [item["meta"]["html_url"]], "html_url")

    # `?fields=*` 응답에 `show_in_menus`, `seo_title`, `search_description`, `alias_of`가 더 들어 있다
    def test_l3_all_fields(self):
        for name in ("api-pages-all-fields", "api-pages-all-fields-offset-20"):
            exp, act = self.datas(name)
            with self.subTest(name):
                self.assertEqual(act, exp)
        exp, _ = self.datas("api-pages-all-fields")
        extra = {"show_in_menus", "seo_title", "search_description", "alias_of"}
        self.assertKeep(True, [extra <= set(exp["items"][0]["meta"])], "fields=* 의 더 들어 있는 키")

    # 쿼리 파라미터 `?type=`, `?fields=`, `?search=`, `?limit=`, `?offset=`, `?child_of=`, `?locale=en`이 동작한다. 다국어 기능은 켜져 있고(en, de, ar), DB에 있는 언어는 en 하나다 — `settings/base.py:59`, `:189-191`
    def test_l4_query_parameters(self):
        for name in ("api-pages-type-blog", "api-pages-search-bread", "api-pages-child-of-61", "api-pages-locale-en",
                     "api-pages-offset-10-limit-5", "api-pages-limit-50"):
            expected, actual = self.pair(name)
            with self.subTest(name):
                self.assertEqual(actual["status"], expected["status"])
                self.assertEqual(actual["body"], expected["body"])
        expected, _ = self.pair("api-pages-limit-50")
        self.assertKeep(400, [expected["status"]], "limit 최대 20을 넘으면 400")

    # 페이지 하나를 조회하는 `/api/v2/pages/<id>/`(예: `/api/v2/pages/60/`)가 동작한다
    def test_l5_page_detail(self):
        exp, act = self.datas("api-page-60")
        self.assertEqual(act, exp)
        self.assertKeep(60, [exp["id"]], "페이지 60")

    # `/api/v2/pages/find/?html_path=/breads/anpan/`에 가면 302로 `/api/v2/pages/35/`에 넘어간다
    def test_l6_find_by_path(self):
        expected, actual = self.pair("api-pages-find-anpan")
        self.assertEqual((actual["status"], actual["location"]), (expected["status"], expected["location"]))
        self.assertKeep(302, [expected["status"]], "find 넘기기")
        self.assertKeep(True, [expected["location"].endswith("/api/v2/pages/35/")], "넘어가는 주소")

    # `/api/v2/images/`가 이미지 37개를 주고, 각 항목에 `meta.tags`와 `meta.download_url`(`/media/original_images/…`)이 들어 있다
    def test_l7_images(self):
        for name in ("api-images", "api-images-offset-20"):
            exp, act = self.datas(name)
            with self.subTest(name):
                self.assertEqual(act, exp)
        exp, _ = self.datas("api-images")
        self.assertKeep(37, [exp["meta"]["total_count"]], "이미지 수")
        self.assertKeep(True, [all("tags" in i["meta"] and i["meta"]["download_url"].startswith("/media/original_images/")
                                   for i in exp["items"])], "meta.tags · download_url")

    # 이미지 상세 `/api/v2/images/<id>/`에 `width`와 `height`가 들어 있다 (예: 8번 → 300 × 282)
    def test_l8_image_detail(self):
        exp, act = self.datas("api-image-8")
        self.assertEqual(act, exp)
        self.assertKeep((300, 282), [(exp["width"], exp["height"])], "8번 이미지 크기")

    # `/api/v2/documents/`가 응답한다 (지금은 0개)
    def test_l9_documents(self):
        exp, act = self.datas("api-documents")
        self.assertEqual(act, exp)
        self.assertKeep(0, [exp["meta"]["total_count"]], "문서 수")

    # `/sitemap.xml`에 공개 페이지가 모두 들어 있고, 각 항목에 `loc`(`http://127.0.0.1:8000/…`)과 `lastmod`(예: `2019-03-29`)가 있다 — `urls.py:22`
    def test_l10_sitemap(self):
        expected, actual = self.pair("sitemap")
        self.assertEqual(actual["status"], expected["status"])
        self.assertEqual(sitemap(actual["body"]), sitemap(expected["body"]))
        entries = sitemap(expected["body"])
        self.assertKeep(30, [len(entries)], "공개 페이지 수")
        self.assertKeep(("http://127.0.0.1:8000/", "2019-03-29"), entries, "loc · lastmod(⚑ 127.0.0.1 — N-3)")

    # 매장 상세의 Google Maps JS API가 `GOOGLE_MAP_API_KEY` 설정을 쓰고 `initMap` 콜백으로 지도를 띄운다 — `templates/locations/location_page.html:90`, `:109`, `settings/base.py:176`
    def test_l11_google_maps_script(self):
        def maps(screen):
            return [src for src in screen.scripts if "maps.googleapis.com" in src]

        for name in [n for n in self.page_names() if n.startswith("page-locations-")]:
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(maps(act), maps(exp))
        exp, _ = self.screens("page-locations-london")
        self.assertKeep(True, [bool(maps(exp)) and all("key=" in s and "callback=initMap" in s for s in maps(exp))],
                        "지도 JS 주소")

    # `/documents/<id>/<파일명>`으로 문서를 받을 수 있다 — `urls.py:18`
    def test_l13_document_download(self):
        expected, actual = self.scenario("l13-document")
        exp, act = expected["responses"]["document"], actual["responses"]["document"]
        self.assertEqual(actual["facts"], expected["facts"])
        self.assertEqual((act["status"], act["body"]), (exp["status"], exp["body"]))
        self.assertKeep((200, b"bakerydemo test document\n"), [(exp["status"], exp["body"])], "내려받은 문서")

    # `/media/` 아래의 이미지 원본과 렌디션(Wagtail이 크기별로 만든 이미지) URL이 그대로다
    def test_l14_media_urls(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.images, exp.images)
        exp, _ = self.screens("page-home")
        self.assertKeep(True, [all(src.startswith("/media/images/") for _, src in exp.images)], "렌디션 주소")
