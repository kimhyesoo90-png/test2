"""E. 블로그 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase, Screen


def titles(screen):
    return [text for level, text in screen.region("main").headings if level == 2]


def tag_links(screen):
    return [link for link in screen.region("main").links if link[1].startswith("/blog/tags/")]


class KeepETests(KeepTestCase):
    # `/blog/` 목록이 발행일(`date_published`) 최신순으로 나온다 — `blog/models.py:172-174`
    def test_e1_list_order(self):
        exp, act = self.screens("page-blog")
        self.assertEqual(titles(act), titles(exp))
        self.assertKeep("The Great Icelandic Baking Show", titles(exp)[:1], "가장 최근 글이 먼저(March 21, 2019)")

    # 목록 각 항목에 사진, 제목, 15단어 요약, "날짜 by 저자1, 저자2"가 보인다 — `templates/blog/blog_index_page.html:39`
    def test_e2_list_items(self):
        exp, act = self.screens("page-blog")
        exp, act = exp.region("main"), act.region("main")
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual(act.images, exp.images)
        self.assertEqual([h for _, h in act.links], [h for _, h in exp.links])
        self.assertKeep("March 21, 2019 by Lightnin' Hopkins", exp.lines, "날짜 by 저자")
        self.assertKeep("Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson", exp.lines, "저자 둘")

    # 목록 위에 태그 8개(baking, dessert, fermentation, fire, grain, sandwich, soda, yeast)가 중복 없이 알파벳순으로 보인다 — `blog/models.py:218`
    def test_e3_tag_list(self):
        exp, act = self.screens("page-blog")
        self.assertEqual(tag_links(act), tag_links(exp))
        self.assertKeep(["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"],
                        [[text for text, _ in tag_links(exp)]], "태그 8개")

    # 태그를 누르면(예: `/blog/tags/baking/`) 그 태그의 글만 남고 "Viewing all blog posts by baking" 문구가 나온다 — `blog/models.py:182`, `templates/blog/blog_index_page.html:11`
    def test_e4_tag_filter(self):
        exp, act = self.screens("blog-tags-baking")
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertEqual(titles(act), titles(exp))
        self.assertKeep("Viewing all blog posts by baking", exp.region("main").lines, "태그 화면 문구")

    # 태그 화면의 글 순서는 발행일순이 아니라 정렬 없음(페이지 트리 순서)이다 — `blog/models.py:206-210` (N-8 참고)
    def test_e5_tag_page_order(self):
        exp, act = self.screens("blog-tags-baking")
        # ⚑ 원본 그대로: 태그 화면은 발행일순 정렬이 없다(N-8). 예제 데이터의 baking 태그는
        # 우연히 목록과 같은 순서라 차이가 화면에 드러나지 않는다. 원본이 낸 순서를 그대로 지킨다
        self.assertEqual(titles(act), titles(exp))
        self.assertKeep(["The Greatest Thing Since Sliced Bread"], [titles(exp)[:1]], "태그 화면 첫 글")

    # `/blog/tags/`에 가면 302로 `/blog/`에 돌아간다 — `blog/models.py:181`, `:191`
    def test_e6_tags_root_redirects(self):
        expected, actual = self.pair("blog-tags")
        self.assertEqual((actual["status"], actual["location"]), (expected["status"], expected["location"]))
        self.assertKeep((302, "/blog/"), [(expected["status"], expected["location"])], "/blog/tags/")

    # 없는 태그로 가면 302로 `/blog/`에 돌아가고 "There are no blog posts tagged with …" 안내가 뜬다 — `blog/models.py:190-191`
    def test_e7_unknown_tag(self):
        (exp_first, act_first), (exp_follow, act_follow) = self.tag_not_found()
        self.assertEqual((act_first["status"], act_first["location"]), (exp_first["status"], exp_first["location"]))
        self.assertKeep((302, "/blog/"), [(exp_first["status"], exp_first["location"])], "없는 태그")

        def notes(body):
            return [line for line in Screen(body).lines if line.startswith("There are no blog posts tagged with")]

        self.assertEqual(notes(act_follow["body"]), notes(exp_follow["body"]))
        self.assertKeep('There are no blog posts tagged with "nope"', notes(exp_follow["body"]), "안내 문구")

    # 글이 하나도 없으면 "Oh, snap. …" 문구가 나온다 — `templates/blog/blog_index_page.html:50`
    def test_e8_no_posts(self):
        exp, act = self.scenario_screens("e8-blog-without-posts", "blog")
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertKeep(True, [any(line.startswith("Oh, snap.") for line in exp.region("main").lines)], "글 없음 문구")

    # 상세 화면(예: `/blog/wild-yeast/`)에 히어로, 부제, 소개, 저자 사진(50×50)과 이름, 발행일, 본문이 보인다 — `templates/blog/blog_page.html:20`, `:28`
    def test_e9_post_detail(self):
        exp, act = self.screens("page-blog-wild-yeast")
        exp, act = exp.region("main"), act.region("main")
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual(act.images, exp.images)
        self.assertKeep("Jan. 12, 2019", exp.lines, "발행일")
        self.assertKeep("Roberta Johnson", exp.lines, "저자 이름")
        self.assertKeep(True, [any("fill-50x50" in src for _, src in exp.images)], "저자 사진 50×50")
        self.assertKeep(True, [any("fill-1920x600" in src for _, src in exp.images)], "히어로")

    # 상세 화면에 "Tagged with" 태그 단추가 있고, 누르면 그 태그 목록으로 간다 — `templates/blog/blog_page.html:36`, `blog/models.py:118`
    def test_e10_tagged_with(self):
        for name in [n for n in self.page_names() if n.startswith("page-blog-")]:
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(tag_links(act), tag_links(exp))
        exp, _ = self.screens("page-blog-wild-yeast")
        self.assertKeep("Tagged with:", exp.region("main").lines, "Tagged with")
        self.assertKeep(("yeast", "/blog/tags/yeast"), tag_links(exp), "태그 단추")
        page = Screen(self.client.get("/blog/tags/yeast", follow=True).content)  # 누르면 그 태그 목록
        self.assertIn("Viewing all blog posts by yeast", page.region("main").lines)
