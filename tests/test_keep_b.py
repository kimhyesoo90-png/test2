"""B. 날짜와 시간 표기 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
import re

from tests.reading import KeepTestCase

# 화면에 보이는 날짜 글자(예: March 21, 2019 · Feb. 24, 2019). 표기가 바뀌면 찾는 글자가 달라진다
DATE = re.compile(r"\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? \d{1,2}, \d{4}")


class KeepBTests(KeepTestCase):
    # 블로그 날짜가 "March 21, 2019", "Feb. 24, 2019" 꼴로 나온다 — `templates/blog/blog_index_page.html:39`, `templates/blog/blog_page.html:28`
    def test_b1_blog_date_format(self):
        names = ["page-blog", "blog-tags-baking"] + [n for n in self.page_names() if n.startswith("page-blog-")]
        for name in names:
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(DATE.findall(act.text), DATE.findall(exp.text))
        exp, _ = self.screens("page-blog")
        self.assertKeep("March 21, 2019", DATE.findall(exp.text), "블로그 목록 날짜")
        self.assertKeep("Feb. 24, 2019", DATE.findall(exp.text), "블로그 목록 날짜")

    # 영업시간이 "6 a.m. - 8 p.m." 꼴로 나온다 — `templates/locations/location_page.html:52`, `:55`
    def test_b2_opening_hours_format(self):
        for name in [n for n in self.page_names() if n.startswith("page-locations-")]:
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("main").after_heading("Opening hours").lines,
                                 exp.region("main").after_heading("Opening hours").lines)
        exp, _ = self.screens("page-locations-london")
        self.assertKeep("MON: 6 a.m. - 8 p.m.", exp.region("main").after_heading("Opening hours").lines, "영업시간")
