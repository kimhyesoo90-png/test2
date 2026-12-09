# 문제 기록 초안 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

참고: [request.md](request.md) · [gap.md](gap.md) · [keep.md](keep.md)

- 이 초안은 [gap.md](gap.md)의 45줄을 문제로 묶은 것이다. 무엇을 실제 기록으로 올릴지는 사용자가 고른다
- 문제로 올린 줄은 두 가지다. 올리기를 **막는** 줄, 그리고 [keep.md](keep.md)의 기능을 **깨뜨릴 수 있는** 줄이다
- 나머지 줄은 맨 끝 「올리지 않은 줄」에 이유와 함께 모았다
- 근거의 `#n`은 gap.md 표의 줄 번호다. 파일 경로는 따로 적지 않으면 `bakerydemo/` 아래다
- 「추측」은 gap.md에서 직접 확인하지 못한 줄이다. 그런 문제는 먼저 사실인지부터 확인해야 한다
- 확인 방법의 명령은 저장소 루트(`bakerydemo` 폴더)의 PowerShell에서 친다

---

## 확인 준비 — 고치기 전에 기준값 떠 두기
여러 문제의 확인 방법이 "올리기 전과 같은가"를 본다. 그래서 2.16 상태에서 한 번 떠 둔다.

1. DB 백업: `Copy-Item bakerydemodb bakerydemodb.2_16.bak`
2. 서버 띄우기: `.\.venv\Scripts\python.exe manage.py runserver 8040`
3. 다른 창에서 API 응답을 저장한다:
   ```powershell
   mkdir notes\baseline
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/?limit=20" -o notes\baseline\api_pages.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/?limit=20&offset=20" -o notes\baseline\api_pages_2.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/?fields=*&limit=20" -o notes\baseline\api_pages_all.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/60/" -o notes\baseline\api_page_60.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/images/?limit=20" -o notes\baseline\api_images.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/images/8/" -o notes\baseline\api_image_8.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/documents/" -o notes\baseline\api_documents.json
   curl.exe -s "http://127.0.0.1:8040/sitemap.xml" -o notes\baseline\sitemap.xml
   ```
4. 모든 공개 페이지와 검색 결과의 HTML을 저장한다. API의 `html_url`은 `127.0.0.1:8000`을 가리키므로 포트를 바꿔서 받는다:
   ```powershell
   $items = @('api_pages.json', 'api_pages_2.json') | ForEach-Object { (Get-Content "notes\baseline\$_" -Raw | ConvertFrom-Json).items }
   foreach ($p in $items) { curl.exe -s ($p.meta.html_url -replace ':8000', ':8040') -o "notes\baseline\page_$($p.id).html" }
   foreach ($q in 'bread','yeast','london','zzz') { curl.exe -s "http://127.0.0.1:8040/search/?q=$q" -o "notes\baseline\search_$q.html" }
   ```
5. 비교: 올린 뒤 같은 명령으로 `notes\after\`에 받는다. 그다음 `fc.exe notes\baseline\X notes\after\X`로 비교하고, JSON은 아래 명령으로 비교한다.
   ```powershell
   .\.venv\Scripts\python.exe -c "import json,sys;print(json.load(open(sys.argv[1]))==json.load(open(sys.argv[2])))" notes\baseline\X.json notes\after\X.json
   ```
   HTML에는 원래 달라지는 부분이 섞인다. CSRF 토큰, 정적 파일 링크, 사용자 바가 그렇다. 이런 차이는 걸러 보고, 본문과 링크와 문구만 본다.

---

## P-01 Python 3.12 실행 환경
- **구분:** 막음 · 확인함
- **근거:** gap #1. `runtime.txt:1` `python-3.10.2`, `Dockerfile:1` `python:3.9-slim`, `Dockerfile:33` `python3.9 -m venv`. Wagtail 8.1은 Python ≥3.11, Django 6.0은 3.12~3.14만 지원한다
- **깨질 수 있는 기능:** 전체 (서버가 뜨지 않음)
- **얽힘:**
  - P-02 · P-10과 함께 푼다. Python만 먼저 3.12로 바꾸면 Django 4.0과 Wagtail 2.16이 3.12를 지원하지 않는다(추측)
  - P-05의 `pkg_resources` 문제도 3.12 venv에서 드러난다
  - P-16(Docker 이미지)과도 얽힌다
- **완료 상태:**
  - `.venv`가 Python 3.12로 돈다
  - `runtime.txt`와 `Dockerfile`이 3.12를 가리킨다
- **확인 방법:**
  - `.\.venv\Scripts\python.exe --version`의 결과가 `Python 3.12.x`
  - `Select-String -Path runtime.txt, Dockerfile -Pattern "3\.(9|10)"`의 결과가 없다

## P-02 Wagtail과 Django를 단계별로 올리고 DB를 따라 옮기기
- **구분:** 막음 · 확인함
- **근거:**
  - gap #2: `requirements/base.txt:1` `Django>=4.0,<4.1`
  - gap #3: `requirements/base.txt:3` `wagtail>=2.16,<2.17`
  - gap #37: 지금 DB는 2.16 스키마다
  - 공식 안내는 "기능 릴리스를 하나씩, 단계마다 경고를 없애고 DB를 백업"이다. 2.16 → 3.0 → … → 7.4 → 8.0 → 8.1로 약 19단계다
  - Wagtail 8.1은 `Django>=5.2`를 요구하고, Django 4.0 지원은 Wagtail 5.0에서 끊겼다
- **깨질 수 있는 기능:** 전체, 그리고 M(페이지 30 · 이미지 37이 그대로)
- **얽힘:** 이 문제가 줄기다. 아래 문제마다 풀어야 하는 단계가 정해져 있다.
  - P-03 · P-05는 5.0 전에 푼다
  - P-04는 3.0~5.x 사이에 푼다
  - P-07은 5.0에서 푼다
  - P-06은 6.0 전에 푼다
  - P-08은 Django 5.2로 올릴 때 푼다
- **완료 상태:**
  - 설치된 판이 wagtail 8.1.x, Django 6.0.x다
  - 적용되지 않은 마이그레이션이 없다
  - 모델과 마이그레이션 사이에 빈틈이 없다
  - 페이지 수(API `total_count` 30)와 이미지 수(37)가 그대로다
- **확인 방법:**
  - `%LOCALAPPDATA%\Programs\Python\Python312\python.exe ..\setup\kituv.py pip list -p .venv`에서 wagtail과 django 판을 본다
  - `.\.venv\Scripts\python.exe manage.py showmigrations`에 `[ ]`가 없다
  - `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`의 결과가 "No changes detected"
  - `curl.exe -s http://127.0.0.1:8040/api/v2/pages/`의 `total_count`가 30, `/api/v2/images/`의 `total_count`가 37
  - 단계마다 `.\.venv\Scripts\python.exe -Wa manage.py check`의 경고가 0개인지 본다

## P-03 `wagtail.core` 이름, 옛 편집 패널, 옛 마이그레이션 파일
- **구분:** 막음 · 확인함
- **근거:**
  - gap #12: `wagtail.core` import 11곳
    - `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`, `:11`
    - `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `urls.py:9`
    - `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`
  - gap #13: 옛 편집 패널 import
    - `base/models.py:8`, `:14`, `:19`, `blog/models.py:13`, `:16`, `:18`, `:38`
    - `breads/models.py:7-8`, `:14`, `locations/models.py:10`, `:13`
  - gap #14: 앱 마이그레이션 8개가 `wagtail.core.fields/blocks`를 쓴다 (base `0001`, `0002`, blog · breads · locations 각각의 `0001`, `0003`)
  - 세 가지 모두 Wagtail 5.0에서 제거된다
- **깨질 수 있는 기능:** 전체 (import 오류로 서버가 뜨지 않음), M 데이터 (migrate가 멈춤)
- **얽힘:**
  - P-04와 같은 파일(모델의 StreamField와 마이그레이션)을 건드리므로 함께 푼다
  - P-02의 5.0 단계 전에 끝내야 한다
  - P-17의 `load_initial_data.py`도 여기에 들어 있다
- **완료 상태:**
  - 저장소 안에 `wagtail.core`, `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 남아 있지 않다. 마이그레이션 파일도 포함한다
  - 서버가 뜬다
- **확인 방법:**
  - `git grep -n -E "wagtail\.core|edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- bakerydemo`의 결과가 없다
  - `.\.venv\Scripts\python.exe manage.py check`가 통과한다
  - `.\.venv\Scripts\python.exe manage.py migrate --plan`이 오류 없이 끝난다

## P-04 StreamField `use_json_field`와 본문 데이터 변환
- **구분:**
  - 막음(중간 단계) · 확인함: gap #15
  - 위험 · 추측: gap #38
- **근거:**
  - gap #15: StreamField 7곳에 `use_json_field`가 없다
    - `base/models.py:124`, `:174`, `:306`, `:350`
    - `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`
    - 3.0~5.x에서는 필수(5.0 노트: "must include")이고, 6.0부터는 효과가 없다
  - gap #38: 열을 JSON으로 바꾸는 마이그레이션이 생기고, 그때 본문 데이터가 변환된다
- **깨질 수 있는 기능:** J 본문 블록 5종, 모든 페이지의 본문 (C 홈 · D 빵 · E 블로그 · F 매장 · G 갤러리 · H About · I 문의)
- **얽힘:** P-03(같은 파일), P-02(3.0~5.x 단계)와 함께 푼다
- **완료 상태:**
  - 7곳의 본문이 올리기 전과 똑같이 그려진다 (제목 · 문단 · 이미지 · 인용 · 임베드)
  - 마이그레이션 빈틈이 없다
- **확인 방법:**
  - 「확인 준비」의 `page_*.html`을 올린 뒤의 것과 `fc.exe`로 비교한다. `<main>` 안쪽 본문이 같아야 한다
  - `/blog/wild-yeast/`, `/about/`, `/locations/london/`을 눈으로 본다
  - `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`

## P-05 Font Awesome: wagtailfontawesome 패키지 빼기와 아이콘 지키기
- **구분:** 막음 · 확인함
- **근거:**
  - gap #4: `requirements/base.txt:4`. 패키지 코드가 옛 이름과 `pkg_resources`를 쓴다
    - `site-packages/wagtailfontawesome/wagtail_hooks.py:11` (`from wagtail.core import hooks`)
    - 같은 파일 `:2` (`pkg_resources`)
    - 최신 판 1.2.1은 2020-01이 마지막이다
  - gap #28: `templates/includes/head.html:30-31` `{% load wagtailfontawesome %}{% fontawesome_css %}`를 모든 화면이 쓴다
  - gap #29: `templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11`의 FA 4.7 클래스
  - gap #33: CSS와 글꼴 파일이 패키지의 static에서 온다 (`site-packages/wagtailfontawesome/templatetags/wagtailfontawesome.py:15`)
- **깨질 수 있는 기능:**
  - 모든 화면 (TemplateSyntaxError)
  - A의 바닥글 GitHub · Twitter · wagtail.org 아이콘, 브레드크럼 홈 아이콘
  - A의 "Font Awesome 아이콘이 그대로"
- **얽힘:**
  - #4 · #28 · #29 · #33은 한 번에 푼다. 패키지만 빼면 화면이 깨지고, 템플릿만 고치면 아이콘 파일이 사라진다
  - P-01(`pkg_resources`)과 P-02(5.0 전)에도 걸린다
- **완료 상태:**
  - 설치 목록에 wagtailfontawesome이 없다
  - 그래도 바닥글 아이콘 3개와 브레드크럼 홈 아이콘이 올리기 전과 같게 보인다
- **확인 방법:**
  - `kituv.py pip list -p .venv`에 wagtailfontawesome이 없다
  - `git grep -n wagtailfontawesome -- bakerydemo requirements`의 결과가 없다
  - `/`와 `/blog/wild-yeast/`에서 바닥글 아이콘과 브레드크럼 집 모양 아이콘을 눈으로 본다
  - 브라우저 개발자 도구 Network 탭에 CSS · 글꼴 404가 없다

## P-06 modeladmin 메뉴
- **구분:** 막음 · 확인함
- **근거:** gap #16
  - `wagtail.contrib.modeladmin`은 6.0에서 제거된다
  - 쓰는 곳: `settings/base.py:57`, `base/wagtail_hooks.py:1-2`, `:71-72`
  - 대체 패키지 wagtail-modeladmin 2.5.0은 Wagtail 7.0 · 7.4 · 8.0까지만 표기하고 8.1은 없다
- **깨질 수 있는 기능:**
  - keep.md 기능에는 직접 걸리지 않는다. 관리자 메뉴 "Bread Categories", "Bakery Misc"는 범위 밖이다
  - 그래도 서버 기동을 막으므로 올린다
- **얽힘:** P-02의 6.0 단계 전에 끝낸다
- **완료 상태:**
  - 서버가 뜬다
  - 관리 화면에서 빵 재료 · 종류 · 원산지, 사람, 바닥글 문구를 지금처럼 목록으로 보고 고칠 수 있다
- **확인 방법:**
  - `git grep -n modeladmin -- bakerydemo`의 결과(남겨 두기로 했다면 그 의도와 맞는지)
  - `/admin/`에 로그인해 위 다섯 목록이 열리는지 본다

## P-07 검색어 기록 모델 이동과 조회수 데이터
- **구분:** 막음 · 확인함
- **근거:**
  - gap #17: `search/views.py:6` `from wagtail.search.models import Query`. 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌다. `urls.py`가 이 뷰를 불러오므로 사이트 전체가 뜨지 않는다
  - gap #39: DB에 `wagtailsearch_query` 4건, `wagtailsearch_querydailyhits` 4건이 있다. 일별 조회수는 `copy_daily_hits_from_wagtailsearch`를 돌려야 옮겨진다
- **깨질 수 있는 기능:** 전체 (import 오류), K "검색할 때마다 검색어 조회수가 기록된다"
- **얽힘:**
  - P-02의 5.0 단계에서 푼다
  - P-09(검색 결과)와 같은 화면이다
  - P-17(픽스처의 `wagtailsearch.query`)과 얽힌다
- **완료 상태:**
  - `/search/?q=bread`가 동작한다
  - 옛 검색어 4건과 일별 조회수 4건이 새 모델에 있다
  - 검색할 때마다 조회수가 1씩 오른다
- **확인 방법:**
  - 올린 뒤 바로 다음 명령의 결과가 `4 4`인지 본다
    ```powershell
    .\.venv\Scripts\python.exe manage.py shell -c "from wagtail.contrib.search_promotions.models import Query, QueryDailyHits; print(Query.objects.count(), QueryDailyHits.objects.count())"
    ```
  - `/search/?q=bread`를 한 번 열고 다시 실행한다. 오늘 날짜 조회수가 늘었는지 본다

## P-08 django-debug-toolbar 판
- **구분:** 막음 · 범위는 확인함, 3.8.1이 Django 6에서 실패하는지는 추측
- **근거:** gap #5
  - `requirements/base.txt:5` `>=3.2,<4`이고, 설치된 판은 3.8.1이다. 최신 9.0.0은 Django ≥5.2용이다
  - 개발과 운영 구분 없이 늘 불러온다: `settings/base.py:66`, `:78`, `urls.py:5`, `:24`
- **깨질 수 있는 기능:** 전체 (서버 기동)
- **얽힘:** P-02(Django 5.2 단계)와 함께 푼다
- **완료 상태:**
  - Django 6에서 서버가 뜬다
  - 개발 환경에서 툴바가 지금처럼 보인다(유지하기로 했다면)
- **확인 방법:**
  - `kituv.py pip list -p .venv`에서 django-debug-toolbar 판을 본다
  - `runserver 8040` 뒤 `/`를 연다. 툴바가 보이고 오류가 없다

## P-09 검색 결과와 색인이 그대로인가
- **구분:** 위험 · 추측
- **근거:**
  - gap #18: `settings/base.py:182` `'INDEX'`. 8.0에서 `INDEX_PREFIX`로 바뀌었다
  - gap #22: `search/views.py:26-36`의 모델별 `.search()`. Wagtail 8.1이 `modelsearch` 패키지에 의존한다
  - gap #41: `wagtailsearch_indexentry` 72건. 올린 뒤 `update_index`가 필요한지 문서에 없다
- **깨질 수 있는 기능:** K의 모든 항목
  - 맞는 블로그 글 · 빵 · 매장이 나온다
  - 라벨이 붙는다
  - 한 페이지에 10개씩 나온다
  - 빈 검색어와 결과 없음 문구가 나온다
- **얽힘:** P-07과 같은 화면이므로 함께 확인한다. 운영 검색 백엔드는 P-16이다
- **완료 상태:** 아래 네 검색 결과의 목록과 순서가 올리기 전과 같다
  - `bread`, `yeast`, `london`: 결과 목록
  - `zzz`: "No results found"
  - 빈 검색어: "You didn't search for anything!"
- **확인 방법:**
  - 「확인 준비」의 `search_*.html`을 올린 뒤의 것과 `fc.exe`로 비교한다
  - 결과가 비면 `.\.venv\Scripts\python.exe manage.py update_index`를 돌린 뒤 다시 비교한다. 그래야 풀렸다면 그 사실을 이 기록에 적는다

## P-10 Wagtail이 끌고 오는 패키지와 오래된 고정판
- **구분:** 위험 · 일부 추측
- **근거:**
  - gap #7: django-taggit
    - 설치된 판은 2.1.0이다. Wagtail 8.1은 `>=5.0,<7`을 요구하므로 7.0.0은 깔리지 않고 6.1.0(2024-09)이 깔린다
    - 6.1.0이 Django 6을 지원하는지는 미확인이다
  - gap #8: modelcluster · Willow · Pillow
    - 설치된 판: modelcluster 5.3, Willow 1.4.1, Pillow 9.5.0
    - Wagtail 8.1 요구: `>=6.5,<7.0`, `>=1.11.0,<2`, `>=9.1.0`
    - Pillow 9.5.0에 Python 3.12용 배포판이 있는지 미확인이다
  - gap #9: django-dotenv `==1.4.1`
    - `requirements/base.txt:2`, `manage.py:5`, `:9`, `wsgi.py:12`, `:16`에서 쓴다
    - 2017년 뒤로 릴리스가 없다
- **깨질 수 있는 기능:**
  - E: 태그 목록 · 태그 화면 · "Tagged with" (taggit), 저자 (modelcluster)
  - F: 영업시간 (modelcluster)
  - D: 재료 (modelcluster)
  - 모든 이미지 (Willow · Pillow)
  - 서버 기동 (dotenv)
- **얽힘:** P-01 · P-02와 함께 푼다. 이미지 쪽은 P-15와 함께 확인한다
- **완료 상태:**
  - 의존성 충돌이 없다
  - 태그 · 저자 · 영업시간 · 재료 · 이미지가 올리기 전과 같게 보인다
  - `.env`가 없어도 서버가 뜬다
- **확인 방법:**
  - `%LOCALAPPDATA%\Programs\Python\Python312\python.exe ..\setup\kituv.py pip check -p .venv`에 문제가 없다
  - `/blog/`의 태그 8개, `/blog/tags/baking/`, `/blog/wild-yeast/`의 저자와 태그를 본다
  - `/breads/anpan/`의 재료, `/locations/london/`의 영업시간을 본다
  - 위 페이지들을 「확인 준비」의 HTML과 비교한다

## P-11 API v2 응답이 그대로인가
- **구분:** 위험 · 필드 이름은 확인함, 값 · 순서 · 모양은 추측
- **근거:**
  - gap #6: djangorestframework가 Wagtail 8.1의 요구 `>=3.18.0,<4.0`에 맞춰 3.15.1에서 오른다
  - gap #24: `api.py:1-3`, `:13-15`. 8.1 소스의 기본 필드 이름은 지금과 같다. 8.2부터 경고가 나오고 9.0에서 제거될 예정이다
  - request.md:12: "/api/v2/pages/ 응답의 항목 이름과 값이 그대로다"
- **깨질 수 있는 기능:** L의 Wagtail API v2 항목 전부
- **얽힘:** P-10(패키지 판)과 함께 확인한다. "새 키가 생기면 허용하는가"는 keep.md N-4에서 먼저 정한다
- **완료 상태:** 다음 JSON이 올리기 전과 같다(N-4에서 허용한 차이는 빼고)
  - `/api/v2/pages/`, `?fields=*`, `/api/v2/pages/60/`
  - `/api/v2/images/`, `/api/v2/images/8/`, `/api/v2/documents/`
  - `find/?html_path=/breads/anpan/`이 302로 `/api/v2/pages/35/`에 넘어간다
- **확인 방법:**
  - 「확인 준비」의 JSON 비교 명령이 각 파일마다 `True`를 낸다
  - `curl.exe -s -o NUL -w "%{http_code} %{redirect_url}" "http://127.0.0.1:8040/api/v2/pages/find/?html_path=/breads/anpan/"`의 결과가 `302 …/api/v2/pages/35/`

## P-12 날짜와 시간 표기
- **구분:** 위험 · 설정 제거는 확인함, 표기 변화는 추측
- **근거:** gap #19. `settings/base.py:152` `USE_L10N = True`는 Django 5.0에서 제거되어 지역화가 늘 켜진다. 표기는 다음 템플릿에서 나온다
  - `templates/blog/blog_index_page.html:39`
  - `templates/blog/blog_page.html:28`
  - `templates/locations/location_page.html:52`, `:55`
- **깨질 수 있는 기능:** B 전부 (블로그 날짜, 영업시간 표기)
- **얽힘:** P-02(Django 5.0 단계)에서 드러난다
- **완료 상태:**
  - `/blog/`의 날짜가 "March 21, 2019", "Feb. 24, 2019" 꼴이다
  - `/locations/london/`의 영업시간이 "6 a.m. - 8 p.m." 꼴이다
- **확인 방법:** 두 화면을 눈으로 보고 「확인 준비」의 HTML과 비교한다

## P-13 공통 템플릿: body class와 사용자 바
- **구분:** 위험 · 추측
- **근거:**
  - gap #30: `templates/base.html:7`의 `self.get_verbose_name`. 이 class를 `static/css/main.css:522`가 쓴다
  - gap #31: `templates/base.html:8`의 `{% wagtailuserbar %}`. 사용자 바 구조가 여러 판에 걸쳐 바뀌었다
- **깨질 수 있는 기능:**
  - A "`<body>`에 페이지 종류별 class"
  - F 매장 소개 문단 모양
  - A "편집자로 로그인하면 사용자 바가 보인다"
- **얽힘:** 없음. 다만 P-03이 풀려야 확인할 수 있다
- **완료 상태:**
  - 각 페이지의 `<body class="…">` 값이 올리기 전과 같다
  - 로그인하면 공개 화면에 사용자 바가 보이고, 거기서 편집으로 갈 수 있다
- **확인 방법:**
  - `Select-String -Path notes\baseline\page_*.html, notes\after\page_*.html -Pattern '<body class="[^"]*"'`로 두 쪽 값을 견준다
  - `/admin/`에 로그인한 뒤 `/locations/london/`을 열어 사용자 바와 소개 문단 모양을 본다

## P-14 문의: 폼, 결과 메일, 저장
- **구분:** 위험 · 일부 추측
- **근거:**
  - gap #25: `base/models.py:342`의 `AbstractEmailForm`. 8.1에도 필드와 "label: value" 꼴 본문이 있다. Django 6.0 메일 API 변경의 영향은 미확인이다
  - gap #32: `templates/base/form_page.html:38-40`. Django 5.0에서 aria 속성 처리가 바뀌었다
  - gap #44: 저장된 문의 1건이 남는지
- **깨질 수 있는 기능:** I 전부 (폼 칸 · 필수 표시 · 오류 · 감사 화면 · 저장 · 결과 메일)
- **얽힘:** P-02와 함께 푼다. 저장된 문의는 P-02의 DB 이동에 달려 있다
- **완료 상태:**
  - `/contact-us/`에 칸 5개와 필수 표시가 있다
  - 빈 칸으로 보내면 오류가 난다
  - 제대로 보내면 감사 화면이 뜨고, 저장 건수가 1에서 2로 늘어난다
  - 콘솔에 받는 주소 `us@example.com`, 보내는 주소 `you@example.com`, 제목 "Contact message from Wagtail Demo site", 칸별 "label: value" 본문이 찍힌다
- **확인 방법:**
  - `runserver 8040` 창을 보면서 브라우저로 빈 폼과 채운 폼을 차례로 보낸다
  - 저장 건수를 본다
    ```powershell
    .\.venv\Scripts\python.exe manage.py shell -c "from wagtail.contrib.forms.models import FormSubmission; print(FormSubmission.objects.count())"
    ```

## P-15 이미지 렌디션 URL
- **구분:** 위험 · 추측
- **근거:** gap #42
  - DB에 렌디션 56건이 있고, media 파일은 jpg · jpeg · png뿐이다
  - 8.0의 AVIF · WebP 변경은 해당 없다
  - 렌디션 파일명 규칙이 바뀌는지는 문서에 없다
- **깨질 수 있는 기능:**
  - L "`/media/` 아래의 이미지 원본과 렌디션 URL이 그대로다"
  - 모든 화면의 이미지 (C 히어로 · 프로모, D · E · F · G 사진)
- **얽힘:** P-10(Willow · Pillow)과 함께 확인한다
- **완료 상태:**
  - 페이지 HTML의 `/media/images/…` 주소가 올리기 전과 같다
  - 주소가 바뀌었다면 옛 주소도 계속 200이다
- **확인 방법:**
  - 다음 명령으로 두 쪽 목록을 뽑아 견준다
    ```powershell
    Select-String -Path notes\baseline\page_*.html -Pattern '/media/[^"'' )]+' -AllMatches | % { $_.Matches.Value } | Sort-Object -Unique
    ```
  - 옛 주소 몇 개를 `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8040/media/…`로 연다

## P-16 운영 배포 설정 (Elasticsearch, 운영 패키지, 저장소 설정)
- **구분:** 막음(운영) · 위험 · 일부 추측
- **근거:**
  - gap #10: `requirements/production.txt:2` `elasticsearch==5.5.3`, `settings/production.py:54`의 `elasticsearch5` 백엔드
    - 8.1에는 es7 · es8 · es9 · opensearch2 · opensearch3 백엔드만 있다
  - gap #11: `requirements/production.txt`의 오래된 고정판
    - `:4` dj-database-url, `:6` psycopg2, `:7` whitenoise, `:8`~`:10` boto3 · google-cloud-storage · django-storages
    - `:12` botocore, `:14` django-redis
  - gap #20: `settings/production.py:92`, `:101`, `:110`의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`
    - Django 5.1에서 제거되고 `STORAGES`로 바뀌었다
- **깨질 수 있는 기능:** 운영에서만 해당한다
  - K 검색 (`ELASTICSEARCH_ENDPOINT`가 있을 때)
  - L 미디어 URL (S3 · GCS)
  - 정적 파일 (whitenoise)
- **얽힘:** P-01(`Dockerfile`)과 P-02와 함께 푼다
- **비고:** 이 실습에서 운영 배포를 하지 않는다면 범위에서 빼도 된다. 고를 때 정한다
- **완료 상태:**
  - 운영 설정으로 `check --deploy`와 `collectstatic`이 통과한다
  - 쓰는 검색 백엔드가 8.1에 있는 것이다
  - 저장소 설정이 `STORAGES`로 옮겨져 있다
- **확인 방법:**
  - `$env:DJANGO_SETTINGS_MODULE='bakerydemo.settings.production'; .\.venv\Scripts\python.exe manage.py check --deploy`
  - 같은 설정으로 `manage.py collectstatic --noinput --dry-run`
  - `git grep -n -E "STATICFILES_STORAGE|DEFAULT_FILE_STORAGE|elasticsearch5" -- bakerydemo`의 결과가 없다

## P-17 새로 셋업할 때 쓰는 픽스처
- **구분:** 위험 · 추측
- **근거:** gap #40. `base/fixtures/bakerydemo.json`에 새 모델과 맞지 않을 수 있는 내용이 들어 있다
  - `wagtailsearch.query` 등 검색어 기록 6건 (`:1142`부터)
  - `grouppagepermission`의 `permission_type` (`:1458`)
  - 이 픽스처는 `base/management/commands/load_initial_data.py:41`과 `docker-entrypoint.sh:16`에서 쓴다
- **깨질 수 있는 기능:** 새 환경에서 셋업하면 데이터가 없어 모든 화면이 비고, M(페이지 30 · 이미지 37)이 깨진다. 지금 있는 DB에는 영향이 없다
- **얽힘:**
  - P-07(검색어 기록 모델 이동)과 함께 푼다
  - `load_initial_data.py:8`의 import는 P-03에서 푼다
- **완료 상태:** 빈 DB에 `migrate`와 `load_initial_data`가 오류 없이 끝나고, 페이지 30 · 이미지 37이 생긴다
- **확인 방법:**
  1. 실제 DB는 그대로 두고 빈 사본을 쓴다: `$env:DJANGO_SETTINGS_MODULE='bakerydemo.settings.local'; $env:BAKERYDEMO_DB='bakerydemodb.p17'`
  2. 셋업을 돌린다: `.\.venv312\Scripts\python.exe manage.py migrate`, 이어서 `.\.venv312\Scripts\python.exe manage.py load_initial_data`
  3. 같은 창에서 서버를 띄워 API `total_count`가 30과 37인지 본다
  4. 치운다: `Remove-Item bakerydemodb.p17; Remove-Item Env:DJANGO_SETTINGS_MODULE, Env:BAKERYDEMO_DB`

---

## 얽힘 한눈에
| 묶음 | 함께 풀 문제 | 이유 |
|---|---|---|
| 판 올리기 줄기 | P-01 · P-02 · P-10 | Python, Django, Wagtail과 그 의존 패키지 판이 서로를 요구한다 |
| 5.0 전에 끝낼 것 | P-03 · P-04 · P-05 | 같은 파일을 건드리고, 5.0에서 함께 제거되는 이름을 쓴다 |
| 5.0 단계 | P-07 · P-17 | 검색어 기록 모델이 옮겨진다 |
| 검색 화면 | P-07 · P-09 · P-16 | 같은 `/search/` 화면과 검색 백엔드 |
| 이미지 | P-10 · P-15 | Willow · Pillow 판이 렌디션을 만든다 |
| API | P-10 · P-11 | djangorestframework 판 |

## 올리지 않은 줄
| gap # | 무엇 | 올리지 않은 이유 |
|---|---|---|
| 21 | `BASE_URL` → `WAGTAILADMIN_BASE_URL` | 관리자 알림 메일 링크에만 쓰여 keep.md 기능에 걸리지 않고, 무시될 뿐 기동을 막지 않는다 |
| 23 | 태그 라우트 정규식 | 8.1 소스에 `route = re_path` 별칭이 남아 있음을 확인했다 |
| 26 | `Site.find_for_request`, `serve_preview` | 8.1 소스에 같은 이름과 같은 인자로 있음을 확인했다 |
| 27 | `DEFAULT_AUTO_FIELD` 등 | 직접 지정되어 있어 Django 6.0 기본값 변경의 영향이 없고, 없어진 API는 코드에 없다 |
| 34 | 관리 화면 아이콘 이름 `fa-*` | 관리 화면 모양에만 걸리고, keep.md 기능도 기동도 막지 않는다 |
| 35 | jQuery 1.12 · Bootstrap 3 | 저장소 안의 정적 파일이라 판 올리기와 무관하다 |
| 36 | Google 지도 스크립트 | 판 올리기와 무관하다 |
| 43 | sitemap의 다국어 포함 | 언어가 en 하나뿐이라 결과가 같음을 확인했다 |
| 45 | redirect 자동 생성 규칙 | 편집할 때 자동으로 만드는 규칙만 바뀐다. 등록된 redirect의 동작은 그대로이고, 지금 0건이다 |
