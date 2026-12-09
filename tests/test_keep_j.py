"""J. 본문 블록 — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase


class KeepJTests(KeepTestCase):
    # 제목 블록이 고른 크기(H2, H3, H4)로 나온다
    def test_j1_heading_block_sizes(self):
        exp, act = self.scenario_screens("j1-heading-sizes", "wild-yeast")
        def sizes(screen):
            return [h for h in screen.region("main").headings if h[1].startswith("Heading size")]
        self.assertEqual(sizes(act), sizes(exp))
        self.assertKeep([(2, "Heading size h2"), (3, "Heading size h3"), (4, "Heading size h4")], [sizes(exp)],
                        "H2 · H3 · H4")
        for name in ("page-locations-london", "page-locations-new-york", "page-locations-wellington"):
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("main").headings, exp.region("main").headings)

    # 문단 블록(리치텍스트)이 나온다
    def test_j2_paragraph_block(self):
        for name in [n for n in self.page_names() if n.startswith("page-blog-")]:
            exp, act = self.screens(name)
            with self.subTest(name):
                self.assertEqual(act.region("main").lines, exp.region("main").lines)
                self.assertEqual(act.region("main").links, exp.region("main").links)
        exp, _ = self.screens("page-blog-wild-yeast")
        self.assertKeep(True, [any(l.startswith("Yeasts are eukaryotic") for l in exp.region("main").lines)], "문단")

    # 이미지 블록이 600×600 이미지와 "캡션 - 출처"로 나온다 — `templates/blocks/image_block.html:4-5`
    def test_j3_image_block(self):
        exp, act = self.screens("page-blog-wild-yeast")

        def block_images(screen):
            return [image for image in screen.region("main").images if "fill-600x600" in image[1]]

        self.assertEqual(block_images(act), block_images(exp))
        self.assertKeep(1, [len(block_images(exp))], "600×600 이미지")
        self.assertKeep("Raised Yummy - Creative Commons", act.region("main").lines, "캡션 - 출처")
        self.assertKeep("Raised Yummy - Creative Commons", exp.region("main").lines, "캡션 - 출처")

    # 인용 블록이 인용문과 출처로 나온다
    def test_j4_quote_block(self):
        exp, act = self.screens("page-blog-sliced-bread")
        quote = "Vegetables are a must on a diet. I suggest carrot cake, zucchini bread, and pumpkin pie."

        def around(screen):
            lines = screen.region("main").lines
            return lines[lines.index(quote):lines.index(quote) + 2] if quote in lines else []

        self.assertEqual(around(act), around(exp))
        self.assertKeep([quote, "Jim Davis"], [around(exp)], "인용문과 출처")
