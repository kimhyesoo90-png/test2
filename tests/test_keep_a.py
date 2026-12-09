"""A. 모든 화면 공통 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase, Screen

MENU = "navigation:Primary site navigation"
CRUMB = "navigation:breadcrumb"


class KeepATests(KeepTestCase):
    # 로고 "The Wagtail Bakery"를 누르면 홈 `/`로 간다 — `templates/includes/header.html:7`
    def test_a1_logo_goes_home(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("banner").links[:1], exp.region("banner").links[:1])
        exp, _ = self.screens("page-home")
        self.assertKeep(("The Wagtail Bakery", "/"), exp.region("banner").links, "로고 링크")

    # 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About이 보이고 각 화면으로 간다. 공개 상태이고 "메뉴에 표시"인 페이지만 나온다 — `base/templatetags/navigation_tags.py:42`, `templates/tags/top_menu.html`
    def test_a2_top_menu(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region(MENU).links, exp.region(MENU).links)
        exp, _ = self.screens("page-home")
        menu = [text for text, _ in exp.region(MENU).links]
        self.assertKeep(["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"], [menu], "메뉴 순서")
        for text, href in exp.region(MENU).links:  # 메뉴를 누르면 그 화면이 열린다
            with self.subTest(href):
                self.assertEqual(self.client.get(href).status_code, 200)

    # 지금 보고 있는 메뉴 항목이 강조된다(`active`) — `base/templatetags/navigation_tags.py:47`, `templates/tags/top_menu.html:5`
    def test_a3_current_menu_marked(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region(MENU).links_with_class("active"),
                                 exp.region(MENU).links_with_class("active"))
        exp, _ = self.screens("page-breads")
        self.assertKeep(("Breads", "/breads/"), exp.region(MENU).links_with_class("active"), "강조된 메뉴")

    # 메뉴 항목 아래에 "메뉴에 표시"인 하위 페이지가 있으면 드롭다운이 생긴다. 지금 데이터에는 그런 하위 페이지가 없다 — `base/templatetags/navigation_tags.py:44`, `:59-70`, `templates/tags/top_menu.html:6-8`
    def test_a4_menu_dropdown(self):
        exp, act = self.scenario_screens("a4-menu-dropdown", "breads")
        self.assertEqual(act.region(MENU).links, exp.region(MENU).links)
        self.assertKeep(("Anpan", "/breads/anpan/"), exp.region(MENU).links, "드롭다운 항목")

    # 머리말 검색창에 입력하고 엔터를 누르면 `/search?q=…`로 갔다가 301로 `/search/?q=…`에 넘어간다 — `templates/includes/header.html:15`
    def test_a6_header_search(self):
        expected, actual = self.pair("search-no-slash")
        self.assertEqual((actual["status"], actual["location"]), (expected["status"], expected["location"]))
        self.assertKeep((301, "/search/?q=bread"), [(expected["status"], expected["location"])], "검색 넘기기")
        exp, act = self.screens("page-home")  # 머리말 검색창이 보내는 칸 이름
        self.assertEqual([f["name"] for f in act.fields], [f["name"] for f in exp.fields])
        self.assertKeep("q", [f["name"] for f in exp.fields], "검색창 칸 이름")

    # 브레드크럼이 홈 아이콘 › 상위 페이지 › 현재 페이지로 보인다. 홈에서는 보이지 않는다 — `base/templatetags/navigation_tags.py` `breadcrumbs`, `templates/tags/breadcrumbs.html`
    def test_a7_breadcrumbs(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region(CRUMB).links, exp.region(CRUMB).links)
                self.assertEqual(act.region(CRUMB).lines, exp.region(CRUMB).lines)
        exp, _ = self.screens("page-home")
        self.assertKeep([], [exp.region(CRUMB).lines], "홈의 브레드크럼")
        exp, _ = self.screens("page-blog-wild-yeast")
        self.assertKeep(["Home", "Blog", "Tracking Wild Yeast"], [exp.region(CRUMB).lines], "브레드크럼")

    # 알림 메시지 영역이 모든 화면 위쪽에 있다 — `templates/base.html:19`, `templates/includes/messages.html:1-9`
    def test_a8_messages_on_top(self):
        def message_and_place(screen):
            lines = [i for i in screen.items if i.kind == "line"]
            notes = [n for n, i in enumerate(lines) if i.text.startswith("There are no blog posts tagged with")]
            main = [n for n, i in enumerate(lines) if "main" in i.regions]
            return [lines[n].text for n in notes], bool(notes) and notes[0] < main[0]

        _, (expected, actual) = self.tag_not_found()
        exp, act = Screen(expected["body"]), Screen(actual["body"])
        self.assertEqual(message_and_place(act), message_and_place(exp))
        self.assertKeep(True, [message_and_place(exp)[1]], "본문 위의 알림 문구")

    # 바닥글에 GitHub · Twitter · wagtail.org 아이콘 링크와 FooterText 문구가 보인다 — `templates/includes/footer.html:8-32`
    def test_a9_footer(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("contentinfo").links, exp.region("contentinfo").links)
                self.assertEqual(act.region("contentinfo").lines, exp.region("contentinfo").lines)
        exp, _ = self.screens("page-home")
        hrefs = [href for _, href in exp.region("contentinfo").links]
        self.assertKeep(["https://github.com/wagtail/wagtail", "https://twitter.com/wagtailcms", "https://wagtail.org/"],
                        [hrefs], "바닥글 링크")

    # 브라우저 탭 제목이 "Wagtail demo bakery + 페이지 제목"이다. SEO 제목이 있으면 그것을 쓴다 — `templates/includes/head.html:16-17`
    def test_a10_tab_title(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.title, exp.title)
        exp, _ = self.screens("page-blog")  # 블로그 목록은 SEO 제목을 쓴다
        self.assertKeep("Wagtail demo bakery Wagtail Bakeries Blog", [exp.title], "SEO 제목")
        exp, _ = self.screens("page-breads")
        self.assertKeep("Wagtail demo bakery Breads", [exp.title], "탭 제목")

    # 페이지의 meta description이 그대로 나온다 — `templates/includes/head.html:23`
    def test_a11_meta_description(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.meta.get("description"), exp.meta.get("description"))

    # Font Awesome 아이콘과 웹폰트(Alegreya, Lato, Lora, Open Sans)가 그대로 나온다 — `templates/includes/head.html`
    def test_a12_icon_and_web_fonts(self):
        # 파일 위치는 바뀌어도 된다(P-05). 아이콘 글꼴과 웹폰트 4종을 불러오는지만 본다
        def fonts(screen):
            names = " ".join(screen.stylesheets).lower().replace("-", "").replace("_", "")
            return [font for font in ("fontawesome", "alegreya", "lato", "lora", "opensans") if font in names]

        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(fonts(act), fonts(exp))
        exp, _ = self.screens("page-home")
        self.assertKeep(["fontawesome", "alegreya", "lato", "lora", "opensans"], [fonts(exp)], "불러오는 글꼴")

    # `<body>`에 페이지 종류별 class(`template-location-page` 등)가 붙고 CSS가 이 class를 쓴다 — `templates/base.html:7`, `static/css/main.css:522`
    def test_a13_body_class(self):
        for name in self.page_names():
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.body_classes, exp.body_classes)
        exp, _ = self.screens("page-locations-london")
        self.assertKeep("template-location-page", exp.body_classes, "body class")

    # 이미지가 없는 페이지는 히어로 배경 없이 제목과 부제만 나온다 — `templates/base/include/header-hero.html:3`, `:18`
    def test_a14_hero_without_image(self):
        exp, act = self.scenario_screens("a14-hero-without-image", "contact-us")
        self.assertEqual(act.region("main").images, exp.region("main").images)
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertKeep([], [[src for _, src in exp.images if "fill-1920x600" in src]], "히어로 배경")

    # 공개하지 않은(초안) 페이지는 메뉴, 목록, 홈 추천 영역, 검색 어디에도 나오지 않는다. 지금 DB에는 초안이 없어서 하나 만들어 확인한다 — `base/templatetags/navigation_tags.py:42`, `:62`, `blog/models.py:173`, `:207`, `breads/models.py:183`, `locations/models.py:117`, `search/views.py:21-36`
    def test_a15_drafts_hidden(self):
        expected, actual = self.scenario("a15-drafts")
        for response in ("home", "breads", "blog", "search-anpan", "search-yeast"):
            exp, act = Screen(expected["responses"][response]["body"]), Screen(actual["responses"][response]["body"])
            with self.subTest(response):
                self.assertEqual(act.links, exp.links)
                hrefs = [href for _, href in exp.links]
                self.assertKeep(False, [any(h in hrefs for h in ("/breads/anpan/", "/blog/wild-yeast/", "/gallery/"))],
                                f"초안 링크({response})")

    # 관리자가 등록한 옛 주소로 들어오면 새 주소로 넘어간다 (Redirect 미들웨어). 지금 등록된 것은 0건이다 — `settings/base.py:87`
    def test_a16_redirect(self):
        expected, actual = self.scenario("a16-redirect")
        for response in ("old-breads", "old-breads-slash"):
            exp, act = expected["responses"][response], actual["responses"][response]
            with self.subTest(response):
                self.assertEqual((act["status"], act["location"]), (exp["status"], exp["location"]))
        last = expected["responses"]["old-breads-slash"]
        self.assertKeep((301, "/breads/"), [(last["status"], last["location"])], "옛 주소 넘기기")

    # 편집자로 로그인하면 공개 화면에 Wagtail 사용자 바(편집 단추)가 보인다 — `templates/base.html:8`
    def test_a17_editor_userbar(self):
        expected, actual = self.scenario("a17-editor-userbar")
        edit = f"/admin/pages/{expected['facts']['page_id']}/edit/"

        def edit_links(body):
            return [href for _, href in Screen(body, include_templates=True).links if href == edit]

        self.assertEqual(actual["facts"], expected["facts"])
        self.assertKeep([edit], [edit_links(expected["responses"]["anpan"]["body"])], "편집 단추")
        self.assertEqual(edit_links(actual["responses"]["anpan"]["body"]), [edit])
