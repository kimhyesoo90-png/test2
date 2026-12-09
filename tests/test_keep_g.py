"""G. 갤러리 /gallery/ — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests.reading import KeepTestCase


class KeepGTests(KeepTestCase):
    # 히어로와 소개가 보인다
    def test_g1_hero_and_intro(self):
        exp, act = self.screens("page-gallery")
        self.assertEqual(act.images[:1], exp.images[:1])
        self.assertEqual(act.region("main").lines[:2], exp.region("main").lines[:2])
        self.assertKeep(["Gallery", "Some of our best-baked images, from around the world."],
                        [exp.region("main").lines[:2]], "제목과 소개")

    # "Bakeries" 컬렉션의 이미지가 285×200 썸네일과 캡션(이미지 제목)으로 나온다 — `base/templatetags/gallery_tags.py`, `templates/tags/gallery.html:4`
    def test_g2_collection_images(self):
        exp, act = self.screens("page-gallery")
        exp, act = exp.region("main"), act.region("main")
        self.assertEqual(act.images, exp.images)
        self.assertEqual(act.lines, exp.lines)
        thumbs = [src for alt, src in exp.images if "fill-1920x600" not in src]  # 히어로 배경은 뺀다
        self.assertKeep(True, [bool(thumbs) and all("fill-285x200" in src for src in thumbs)], "썸네일 285×200")
        self.assertKeep("Breads 1", exp.lines, "캡션")
