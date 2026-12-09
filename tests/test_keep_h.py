"""H. About /about/ — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase


class KeepHTests(KeepTestCase):
    # 히어로, 소개, 본문이 보인다 — `templates/base/standard_page.html`
    def test_h1_about_page(self):
        exp, act = self.screens("page-about")
        exp, act = exp.region("main"), act.region("main")
        self.assertEqual(act.lines, exp.lines)
        self.assertEqual(act.images, exp.images)
        self.assertEqual(act.links, exp.links)
        self.assertKeep("Welcome to the Wagtail Demo Site!", exp.lines, "본문")
