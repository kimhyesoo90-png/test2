"""테스트 공용 틀: 기대값을 뜬 길과 같은 길로 데이터와 요청을 준비한다.

기대값 뜨기(notes/capture_expected.py)와 tests/의 테스트가 이 파일 하나를 함께 쓴다.
두 쪽이 같은 길을 써야, 2022 원본이 낸 출력과 올린 뒤의 출력을 견줄 수 있다.

- 데이터: 셋업과 같은 `load_initial_data`(픽스처 bakerydemo.json)를 쓴다
- 미디어: 테스트마다 빈 임시 MEDIA_ROOT를 쓴다. 렌디션 파일 이름이 실행마다 같게 나온다
- 시각: 매장 영업 상태는 지금 시각에 따라 바뀐다. 그래서 FIXED_NOW로 고정한다
- 요청: site_requests()의 목록. 각 요청은 run_request()로 보낸다

이 파일은 Wagtail 모듈을 직접 import하지 않는다. 그래서 판을 올린 뒤에도 그대로 쓴다.
"""
import contextlib
import json
import shutil
import tempfile
from datetime import datetime
from io import StringIO
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DIR = ROOT / "tests" / "expected"

# 2022-04-11(월) 10:00. 원본 bakerydemo 64a1021의 날짜다
FIXED_NOW = datetime(2022, 4, 11, 10, 0)

# 문의 폼에 넣는 값. 칸 이름은 폼 칸 이름(clean_name)이다
CONTACT_FORM = {
    "subject": "Test subject",
    "your_name": "Test Person",
    "your_email": "person@example.com",
    "purpose": "Comment",
    "body": "Test message body",
}

# 페이지 목록 밖에서 따로 떠 둘 요청: (이름, 방법, 경로, 보낼 값, 따라가기)
# 이름이 기대값 파일 이름이 된다
EXTRA_REQUESTS = [
    ("breads-page-2", "GET", "/breads/?page=2", None, False),
    ("breads-page-abc", "GET", "/breads/?page=abc", None, False),
    ("breads-page-99", "GET", "/breads/?page=99", None, False),
    ("blog-tags", "GET", "/blog/tags/", None, False),
    ("blog-tags-baking", "GET", "/blog/tags/baking/", None, False),
    ("blog-tags-nope", "GET", "/blog/tags/nope/", None, False),
    ("blog-tags-nope-follow", "GET", "/blog/tags/nope/", None, True),
    ("search-empty", "GET", "/search/", None, False),
    ("search-bread", "GET", "/search/?q=bread", None, False),
    ("search-bread-page-2", "GET", "/search/?q=bread&page=2", None, False),
    ("search-yeast", "GET", "/search/?q=yeast", None, False),
    ("search-london", "GET", "/search/?q=london", None, False),
    ("search-zzz", "GET", "/search/?q=zzz", None, False),
    ("search-no-slash", "GET", "/search?q=bread", None, False),
    ("contact-post-empty", "POST", "/contact-us/", {}, False),
    ("contact-post-ok", "POST", "/contact-us/", CONTACT_FORM, False),
    ("not-found", "GET", "/no-such/", None, False),
    ("sitemap", "GET", "/sitemap.xml", None, False),
    ("api-pages", "GET", "/api/v2/pages/", None, False),
    ("api-pages-all-fields", "GET", "/api/v2/pages/?fields=*&limit=20", None, False),
    ("api-pages-all-fields-offset-20", "GET", "/api/v2/pages/?fields=*&limit=20&offset=20", None, False),
    ("api-pages-limit-50", "GET", "/api/v2/pages/?limit=50", None, False),
    ("api-pages-type-blog", "GET", "/api/v2/pages/?type=blog.BlogPage", None, False),
    ("api-pages-search-bread", "GET", "/api/v2/pages/?search=bread", None, False),
    ("api-pages-child-of-61", "GET", "/api/v2/pages/?child_of=61", None, False),
    ("api-pages-locale-en", "GET", "/api/v2/pages/?locale=en", None, False),
    ("api-pages-offset-10-limit-5", "GET", "/api/v2/pages/?offset=10&limit=5", None, False),
    ("api-page-60", "GET", "/api/v2/pages/60/", None, False),
    ("api-pages-find-anpan", "GET", "/api/v2/pages/find/?html_path=/breads/anpan/", None, False),
    ("api-images", "GET", "/api/v2/images/?limit=20", None, False),
    ("api-images-offset-20", "GET", "/api/v2/images/?limit=20&offset=20", None, False),
    ("api-image-8", "GET", "/api/v2/images/8/", None, False),
    ("api-documents", "GET", "/api/v2/documents/", None, False),
]


@contextlib.contextmanager
def site_media():
    """빈 임시 MEDIA_ROOT를 쓴다. 끝나면 지운다."""
    tmp = tempfile.mkdtemp(prefix="bakerydemo-media-")
    try:
        with override_settings(MEDIA_ROOT=tmp):
            yield tmp
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class _FrozenDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        return FIXED_NOW if tz is None else FIXED_NOW.replace(tzinfo=tz)


@contextlib.contextmanager
def frozen_now():
    """매장 영업 상태가 쓰는 지금 시각을 FIXED_NOW로 고정한다."""
    with mock.patch("bakerydemo.locations.models.datetime", _FrozenDatetime):
        yield


def load_site():
    """셋업과 같은 데이터를 넣는다(load_initial_data: 미디어 복사 · 픽스처 · 검색 색인)."""
    with contextlib.redirect_stdout(StringIO()):
        call_command("load_initial_data", verbosity=0)


def _name_for_path(path):
    parts = [p for p in urlsplit(path).path.split("/") if p]
    return "page-" + ("-".join(parts) if parts else "home")


def site_requests(client):
    """떠 둘 요청 목록. 모든 공개 페이지(API가 알려 주는 순서) 다음에 EXTRA_REQUESTS를 둔다."""
    items, offset = [], 0
    while True:  # API가 한 번에 주는 최대 개수가 20이라 나눠 받는다
        listing = json.loads(client.get(f"/api/v2/pages/?limit=20&offset={offset}").content)
        items += listing["items"]
        offset += 20
        if offset >= listing["meta"]["total_count"]:
            break
    pages = [
        (_name_for_path(item["meta"]["html_url"]), "GET", urlsplit(item["meta"]["html_url"]).path, None, False)
        for item in items
    ]
    return pages + EXTRA_REQUESTS


def run_request(client, spec):
    """요청 하나를 보내고 결과를 돌려준다. 문의를 보내면 나간 메일도 담는다."""
    name, method, path, data, follow = spec
    mail.outbox = []
    if method == "POST":
        response = client.post(path, data or {}, follow=follow)
    else:
        response = client.get(path, follow=follow)
    result = {
        "name": name,
        "method": method,
        "path": path,
        "data": data,
        "follow": follow,
        "status": response.status_code,
        "location": response.get("Location", ""),
        "content_type": response.get("Content-Type", ""),
        "body": response.content,
        "mail": [
            {
                "subject": m.subject,
                "from": m.from_email,
                "to": list(m.to),
                "body": m.body,
            }
            for m in mail.outbox
        ],
    }
    return result


def load_expected():
    """tests/expected/index.json과 본문 파일을 읽어 {이름: 결과}로 돌려준다."""
    index = json.loads((EXPECTED_DIR / "index.json").read_text(encoding="utf-8"))
    entries = {}
    for entry in index["entries"]:
        entry = dict(entry)
        entry["body"] = (EXPECTED_DIR / entry["file"]).read_bytes()
        entries[entry["name"]] = entry
    return index["source"], entries


class SiteTestCase(TestCase):
    """셋업과 같은 데이터를 클래스마다 한 번 넣는 테스트 틀. 임시 미디어와 고정 시각을 쓴다."""

    @classmethod
    def setUpClass(cls):
        cls._site_stack = contextlib.ExitStack()
        cls._site_stack.enter_context(site_media())
        cls._site_stack.enter_context(frozen_now())
        try:
            super().setUpClass()
        except Exception:
            cls._site_stack.close()
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._site_stack.close()

    @classmethod
    def setUpTestData(cls):
        load_site()
