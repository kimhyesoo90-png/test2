"""테스트 틀 점검: 지킬 기능을 지키는 테스트가 아니라, 틀이 데이터를 셋업과 같게 넣는지만 본다."""
import json

from tests import support


class FrameTests(support.SiteTestCase):
    # 틀 점검: 셋업과 같은 데이터(페이지 30 · 이미지 37)가 들어간다
    def test_frame_loads_site_data(self):
        pages = json.loads(self.client.get("/api/v2/pages/").content)
        images = json.loads(self.client.get("/api/v2/images/").content)
        self.assertEqual(pages["meta"]["total_count"], 30)
        self.assertEqual(images["meta"]["total_count"], 37)

    # 틀 점검: 매장 영업 상태가 고정 시각(월요일 10:00) 기준으로 나온다
    def test_frame_freezes_now(self):
        response = self.client.get("/locations/london/")
        self.assertContains(response, "This location is currently open")
