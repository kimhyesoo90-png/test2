"""장면(scenario): 예제 데이터 그대로는 볼 수 없는 기능을, 데이터를 조금 바꾸고 요청해 본다.

예: 초안 페이지, 옛 주소 넘기기, 편집자 로그인, 글이 없는 블로그, 빵이 12개를 넘는 목록.
- 장면 하나 = 데이터 바꾸기 + 요청 몇 개 + 화면 밖 결과(facts)
- 기대값은 2022 원본(.venv, 태그 legacy-start)에서 notes/capture_scenarios.py로 뜬다
  → notes/expected-capture-scenarios/ → 사람이 tests/expected/scenarios/로 옮긴다
- 테스트(tests/test_keep_*.py)는 같은 장면을 지금 코드로 다시 돌려 견준다

데이터는 앱 이름(apps.get_model)과 판이 바뀌어도 그대로인 Page 메서드로만 바꾼다.
그래서 Wagtail 모듈을 직접 import하지 않고, 판을 올린 뒤에도 그대로 쓴다.
장면은 늘 트랜잭션 안에서 돌고 끝나면 되돌린다(테스트는 TestCase가, 뜨기는 스크립트가 되돌린다).
"""
import json
from datetime import datetime

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.base import ContentFile
from django.db.models import Sum
from django.test import Client, RequestFactory
from django.utils import timezone

from tests import support

EXPECTED_DIR = support.EXPECTED_DIR / "scenarios"

SCENARIOS = {}


def scenario(name):
    def register(func):
        SCENARIOS[name] = func
        return func
    return register


# --- 공용 ---

def warm_up(client):
    """모든 공개 화면과 GET 요청을 한 번씩 연다. 렌디션 파일을 미리 만들어 두려는 것이다.

    렌디션은 처음 쓸 때 파일로 생긴다. 트랜잭션을 되돌리면 DB 행은 사라지고 파일만 남아,
    다음에 만들 때 파일 이름 뒤에 임의 글자가 붙는다. 그래서 되돌리는 트랜잭션 밖에서 먼저 만든다.
    뜨기와 테스트가 똑같이 이 함수를 부른다.
    """
    for spec in support.site_requests(client):
        if spec[1] == "GET":
            client.get(spec[2], follow=spec[4])


def request(client, name, method, path, data=None, follow=False):
    """support.run_request와 같은 꼴. 파일 내려받기처럼 나눠 오는 응답도 받는다."""
    mail.outbox = []
    if method == "POST":
        response = client.post(path, data or {}, follow=follow)
    else:
        response = client.get(path, follow=follow)
    if getattr(response, "streaming", False):
        body = b"".join(response.streaming_content)
    else:
        body = response.content
    return {
        "name": name,
        "method": method,
        "path": path,
        "data": data,
        "follow": follow,
        "status": response.status_code,
        "location": response.get("Location", ""),
        "content_type": response.get("Content-Type", ""),
        "body": body,
        "mail": [{"subject": m.subject, "from": m.from_email, "to": list(m.to), "body": m.body} for m in mail.outbox],
    }


def model(label):
    return apps.get_model(label)


def page(slug):
    return model("wagtailcore.Page").objects.get(slug=slug).specific


def search_hits(query_string):
    """검색어 하나의 조회수 합. 검색어 기록 모델은 Wagtail 5.0에서 다른 앱으로 옮겨졌다(P-07)."""
    for label in ("wagtailsearchpromotions.QueryDailyHits", "wagtailsearch.QueryDailyHits"):
        try:
            hits = model(label)
        except LookupError:
            continue
        return hits.objects.filter(query__query_string=query_string).aggregate(total=Sum("hits"))["total"] or 0
    raise LookupError("검색어 조회수 모델을 찾지 못했다")


def run(name, client):
    """장면 하나를 돌려 {"responses": [...], "facts": {...}}를 돌려준다."""
    result = SCENARIOS[name](client)
    result.setdefault("facts", {})
    return result


# --- 장면 ---

@scenario("a4-menu-dropdown")
def _a4(client):
    """메뉴 항목(Breads)의 하위 페이지 하나를 "메뉴에 표시"로 바꾼다."""
    model("wagtailcore.Page").objects.filter(slug="anpan").update(show_in_menus=True)
    return {"responses": [request(client, "breads", "GET", "/breads/")]}


@scenario("a14-hero-without-image")
def _a14(client):
    """히어로 이미지를 쓰는 문의 페이지에서 이미지를 뺀다."""
    model("base.FormPage").objects.filter(slug="contact-us").update(image=None)
    return {"responses": [request(client, "contact-us", "GET", "/contact-us/")]}


@scenario("a15-drafts")
def _a15(client):
    """빵 하나(anpan), 블로그 글 하나(wild-yeast), 메뉴 페이지 하나(gallery)를 공개하지 않은 상태로 둔다."""
    model("wagtailcore.Page").objects.filter(slug__in=["anpan", "wild-yeast", "gallery"]).update(live=False)
    return {"responses": [
        request(client, "home", "GET", "/"),
        request(client, "breads", "GET", "/breads/"),
        request(client, "blog", "GET", "/blog/"),
        request(client, "search-anpan", "GET", "/search/?q=anpan"),
        request(client, "search-yeast", "GET", "/search/?q=yeast"),
    ]}


@scenario("a16-redirect")
def _a16(client):
    """옛 주소 /old-breads 를 빵 목록으로 넘기는 Redirect를 하나 등록한다."""
    redirect = model("wagtailredirects.Redirect")
    redirect.objects.create(old_path=redirect.normalise_path("/old-breads"), redirect_page=page("breads"),
                            is_permanent=True)
    return {"responses": [request(client, "old-breads", "GET", "/old-breads"),
                          request(client, "old-breads-slash", "GET", "/old-breads/")]}


@scenario("a17-editor-userbar")
def _a17(client):
    """편집자(관리자)로 로그인하고 빵 상세 화면을 연다."""
    user = get_user_model().objects.create_superuser("editor", "editor@example.com", "editor-password")
    editor = Client()
    editor.force_login(user)
    anpan = page("anpan")
    return {"responses": [request(editor, "anpan", "GET", "/breads/anpan/")], "facts": {"page_id": anpan.pk}}


@scenario("c2-cta-without-link")
def _c2(client):
    """홈 히어로의 CTA 링크 대상을 비운다."""
    model("base.HomePage").objects.update(hero_cta_link=None)
    return {"responses": [request(client, "home", "GET", "/")]}


@scenario("d1-more-breads")
def _d1(client):
    """제목에 bread가 들어간 빵 5개를 더한다(모두 16개). 빵 목록은 2쪽이 되고, bread 검색은 10개를 넘는다."""
    bread_page = model("breads.BreadPage")
    index = page("breads")
    for n in range(1, 6):
        child = bread_page(title=f"Test bread {n}", slug=f"test-bread-{n}", introduction=f"Test bread number {n}.")
        index.add_child(instance=child)
        bread_page.objects.filter(pk=child.pk).update(
            first_published_at=timezone.make_aware(datetime(2022, 4, n, 9, 0)))
    return {"responses": [
        request(client, "breads", "GET", "/breads/"),
        request(client, "breads-page-2", "GET", "/breads/?page=2"),
        request(client, "breads-page-abc", "GET", "/breads/?page=abc"),
        request(client, "breads-page-99", "GET", "/breads/?page=99"),
        request(client, "search-bread", "GET", "/search/?q=bread"),
        request(client, "search-bread-page-2", "GET", "/search/?q=bread&page=2"),
    ]}


@scenario("d4-bread-ingredients")
def _d4(client):
    """빵 하나(anpan)에 재료를 모두 붙인다. 예제 데이터에는 재료가 붙은 빵이 없다."""
    bread_page = model("breads.BreadPage")
    through = bread_page.ingredients.through
    anpan = page("anpan")
    through.objects.bulk_create([through(breadpage_id=anpan.pk, breadingredient_id=pk)
                                 for pk in model("breads.BreadIngredient").objects.values_list("pk", flat=True)])
    return {"responses": [request(client, "anpan", "GET", "/breads/anpan/")]}


@scenario("e8-blog-without-posts")
def _e8(client):
    """블로그 글을 모두 공개하지 않은 상태로 둔다."""
    model("blog.BlogPage").objects.update(live=False)
    return {"responses": [request(client, "blog", "GET", "/blog/")]}


@scenario("i4-bad-email")
def _i4(client):
    """이메일 칸만 형식이 틀린 문의를 보낸다."""
    data = dict(support.CONTACT_FORM, your_email="not-an-email")
    return {"responses": [request(client, "contact-bad-email", "POST", "/contact-us/", data)]}


@scenario("i5-csrf")
def _i5(client):
    """CSRF 토큰 없이 문의를 보낸다(브라우저처럼 CSRF 검사를 켠 클라이언트)."""
    strict = Client(enforce_csrf_checks=True)
    submissions = model("wagtailforms.FormSubmission").objects
    before = submissions.count()
    response = request(strict, "contact-no-csrf", "POST", "/contact-us/", support.CONTACT_FORM)
    return {"responses": [response], "facts": {"submissions_added": submissions.count() - before,
                                               "mails_sent": len(response["mail"])}}


@scenario("i7-submission-saved")
def _i7(client):
    """문의를 제대로 보내고, 문의 기록이 늘었는지 본다."""
    submissions = model("wagtailforms.FormSubmission").objects
    before = submissions.count()
    response = request(client, "contact-ok", "POST", "/contact-us/", support.CONTACT_FORM)
    latest = submissions.order_by("-pk").first()
    return {"responses": [response], "facts": {
        "submissions_added": submissions.count() - before,
        "saved_form_data": json.loads(latest.form_data) if isinstance(latest.form_data, str) else latest.form_data,
    }}


@scenario("j1-heading-sizes")
def _j1(client):
    """블로그 글 하나(wild-yeast)의 본문을 H2 · H3 · H4 제목 블록 셋으로 바꾼다. 예제 데이터에는 H3뿐이다."""
    blog_page = model("blog.BlogPage")
    body = blog_page._meta.get_field("body").stream_block.to_python([
        {"type": "heading_block", "value": {"heading_text": f"Heading size {size}", "size": size}}
        for size in ("h2", "h3", "h4")
    ])
    blog_page.objects.filter(slug="wild-yeast").update(body=body)
    return {"responses": [request(client, "wild-yeast", "GET", "/blog/wild-yeast/")]}


@scenario("k2-location-label")
def _k2(client):
    """매장 이름(Vik)으로 검색한다. 데이터는 바꾸지 않는다."""
    return {"responses": [request(client, "search-vik", "GET", "/search/?q=vik")]}


@scenario("k3-search-description")
def _k3(client):
    """블로그 글 하나(wild-yeast)에 검색 설명을 넣는다."""
    model("wagtailcore.Page").objects.filter(slug="wild-yeast").update(
        search_description="All about wild yeast and sourdough.")
    return {"responses": [request(client, "search-yeast", "GET", "/search/?q=yeast")]}


@scenario("k6-search-hits")
def _k6(client):
    """bread로 두 번 검색하고, 검색어 조회수가 얼마나 늘었는지 본다."""
    before = search_hits("bread")
    responses = [request(client, "search-bread-1", "GET", "/search/?q=bread"),
                 request(client, "search-bread-2", "GET", "/search/?q=bread")]
    return {"responses": responses, "facts": {"bread_hits_added": search_hits("bread") - before}}


@scenario("l13-document")
def _l13(client):
    """문서 하나를 올리고, 문서 주소로 내려받는다."""
    document = model("wagtaildocs.Document").objects.create(
        title="Test document", file=ContentFile(b"bakerydemo test document\n", name="test-document.txt"))
    return {"responses": [request(client, "document", "GET", document.url)],
            "facts": {"document_url": document.url}}


@scenario("m3-server-error")
def _m3(client):
    """서버 오류(500)가 나면 쓰는 화면. 개발 모드가 아니어서 Django의 기본 500 처리기가 500.html을 그린다."""
    from django.views.defaults import server_error

    response = server_error(RequestFactory().get("/boom/"))
    return {"responses": [{
        "name": "server-error", "method": "GET", "path": "/boom/", "data": None, "follow": False,
        "status": response.status_code, "location": "", "content_type": response.get("Content-Type", ""),
        "body": response.content, "mail": [],
    }]}


# --- 기대값 ---

def load_expected():
    """tests/expected/scenarios/index.json과 본문 파일을 읽는다. {장면: {"responses": {이름: 결과}, "facts": {...}}}"""
    index = json.loads((EXPECTED_DIR / "index.json").read_text(encoding="utf-8"))
    out = {}
    for name, item in index["scenarios"].items():
        responses = {}
        for entry in item["responses"]:
            entry = dict(entry)
            entry["body"] = (EXPECTED_DIR / entry["file"]).read_bytes()
            responses[entry["name"]] = entry
        out[name] = {"responses": responses, "facts": item["facts"]}
    return index["source"], out
