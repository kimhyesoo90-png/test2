# 올리기를 막는 것과 깨질 위험 — Wagtail 8.1 · Django 6 · Python 3.12

요청: [request.md](request.md) · 지킬 기능: [keep.md](keep.md)

- 기준 상태: 커밋 `e6ce35a`. 설치된 판(2026-12-09 `kituv.py pip list -p .venv`): wagtail 2.16.3, django 4.0.10, djangorestframework 3.15.1, django-taggit 2.1.0, django-modelcluster 5.3, willow 1.4.1, pillow 9.5.0, wagtailfontawesome 1.1.4, django-debug-toolbar 3.8.1, django-dotenv 1.4.1, setuptools 81.0.0
- 이 PC에는 `py`가 PATH에 없다. 이 명령은 `%LOCALAPPDATA%\Programs\Python\Python312\python.exe ..\setup\kituv.py pip list -p .venv`로 돌렸다
- 읽기만 했다. 고치거나 설치한 것은 없다

## 결론
- **지금 상태로는 8.1을 올리기만 해도 서버가 뜨지 않는다.** 원인은 표의 1~5 · 12~14 · 16 · 17 · 28번이다
- **한 번에 8.1로 갈 수 없다.** 공식 안내는 "기능 릴리스를 하나씩" 올리라고 한다. 2.16 → 3.0 → … → 7.4(LTS) → 8.0 → 8.1로 약 19단계이고, Django 판도 단계마다 함께 맞춘다
- **유저 기능에서 깨질 위험이 큰 곳**은 아이콘(바닥글 · 브레드크럼), 날짜 · 시간 표기, 검색, 태그, 운영 환경의 미디어 · 정적 파일이다

## 표 읽는 법
- **구분:** "막음"은 고치지 않으면 올릴 수 없다는 뜻이고, "위험"은 올라가더라도 동작이 달라질 수 있다는 뜻이다
- **확인:** "추측"은 문서나 코드로 직접 확인하지 못했다는 뜻이다
- **경로:** `requirements/`, 루트 파일, `site-packages`로 시작하지 않으면 `bakerydemo/` 아래다

| # | 분류 | 무엇 | 구분 | 요구 범위 · 근거 | keep.md 기능 | 확인 |
|---|---|---|---|---|---|---|
| 1 | 패키지 | Python 3.10 | 막음 | `runtime.txt:1` `python-3.10.2`, `Dockerfile:1` `python:3.9-slim`, `:33` `python3.9 -m venv` → Wagtail 8.1은 `requires-python >=3.11`, Django 6.0은 3.12 · 3.13 · 3.14만 지원 | 전체 | 확인 |
| 2 | 패키지 | Django `>=4.0,<4.1` (설치 4.0.10) | 막음 | `requirements/base.txt:1` → Wagtail 8.1은 `Django>=5.2`를 요구하고 지원 표는 5.2 · 6.0 · 6.1. Django 4.0 지원은 Wagtail 5.0에서 끊김 | 전체 | 확인 |
| 3 | 패키지 | wagtail `>=2.16,<2.17` (설치 2.16.3) | 막음 | `requirements/base.txt:3`. 공식 안내는 "기능 릴리스 하나씩, 단계마다 경고를 없애고 DB를 백업". 8.0 · 8.1은 LTS가 아님 | 전체 | 확인 |
| 4 | 패키지 | wagtailfontawesome `>=1.1.3,<1.2` (설치 1.1.4, 최신 1.2.1은 2020-01이 마지막) | 막음 | `site-packages/wagtailfontawesome/wagtail_hooks.py:11` `from wagtail.core import hooks` (대체 경로 `:13`도 옛 이름) → Wagtail 5.0에서 `wagtail.core`가 없어져 서버가 뜨지 않음. `:2`의 `pkg_resources`는 Python 3.12 venv가 기본으로 setuptools를 넣지 않아 import 오류 | A 아이콘 · 바닥글 · 브레드크럼 | 확인 |
| 5 | 패키지 | django-debug-toolbar `>=3.2,<4` (설치 3.8.1) | 막음 | `requirements/base.txt:5` → 최신 9.0.0은 Django ≥5.2용. 개발과 운영 구분 없이 늘 불러옴: `settings/base.py:66`, `:78`, `urls.py:5`, `:24` | 서버 기동 | 범위는 확인, 3.8.1이 Django 6에서 실패하는지는 추측 |
| 6 | 패키지 | djangorestframework (requirements에 없음, 설치 3.15.1) | 위험 | Wagtail 8.1이 `>=3.18.0,<4.0`을 요구해서 함께 올라감 | L API 응답 | 범위는 확인, 응답 모양 변화는 추측 |
| 7 | 패키지 | django-taggit (설치 2.1.0) | 위험 | Wagtail 8.1이 `>=5.0,<7`을 요구. 최신 7.0.0은 범위 밖이라 6.1.0(2024-09)이 깔림. 6.1.0이 Django 6을 지원하는지 미확인 | E 태그 | 추측 |
| 8 | 패키지 | django-modelcluster 5.3 · Willow 1.4.1 · Pillow 9.5.0 | 위험 | Wagtail 8.1 요구: modelcluster `>=6.5,<7.0`, `Willow[heif]>=1.11.0,<2`, `Pillow>=9.1.0`. Pillow 9.5.0에 Python 3.12용 배포판이 있는지 미확인 | E 저자 · F 영업시간 · D 재료 · 모든 이미지 | 범위는 확인, Pillow는 추측 |
| 9 | 패키지 | django-dotenv `==1.4.1` | 위험 | `requirements/base.txt:2`, `manage.py:5`, `:9`, `wsgi.py:12`, `:16`. 2017년 뒤로 릴리스가 없고 Python 분류는 3.4까지. 코드는 os · re · sys · warnings만 써서 동작할 가능성이 높음 | 서버 기동 | 추측 |
| 10 | 패키지 | elasticsearch `==5.5.3` + `elasticsearch5` 백엔드 | 막음 (운영) | `requirements/production.txt:2`, `settings/production.py:54` → Wagtail 8.1에는 es7 · es8 · es9 · opensearch2 · opensearch3 백엔드만 있음. `ELASTICSEARCH_ENDPOINT`가 있을 때만 해당 | K 검색 (운영) | 확인 |
| 11 | 패키지 | 운영 고정판: whitenoise `<5.1` (`:7`), django-storages `<1.9` (`:10`), django-redis `==5.2.0` (`:14`), psycopg2 `>=2.7,<3.0` (`:6`), dj-database-url `==0.4.1` (`:4`), boto3 · google-cloud-storage · botocore (`:8`, `:9`, `:12`) | 위험 (운영) | 모두 `requirements/production.txt`. django-redis 최신 7.0.0은 Django 5.2+용이고, django-storages 최신 1.14.6의 분류는 Django 5.1까지. whitenoise와 dj-database-url은 PyPI 페이지를 읽지 못함 | L 미디어 · 정적 파일 (운영) | redis · storages는 확인, 나머지는 추측 |
| 12 | 코드 | `wagtail.core` import | 막음 | 3.0에서 이름이 바뀌고 5.0에서 제거. `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`, `:11`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `urls.py:9`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60` | 전체 | 확인 |
| 13 | 코드 | 옛 편집 패널 (`wagtail.admin.edit_handlers`, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`) | 막음 | 5.0에서 제거되어 모델 import에서 오류. `base/models.py:8`, `:14`, `:19`, `blog/models.py:13`, `:16`, `:18`, `:38`, `breads/models.py:7-8`, `:14`, `locations/models.py:10`, `:13` | 전체 | 확인 |
| 14 | 코드 | 앱 마이그레이션 8개가 `wagtail.core.fields/blocks`를 씀 | 막음 | `base/migrations/0001_initial.py`, `0002_auto_20170329_0055.py`, blog · breads · locations 각각의 `0001_initial.py`와 `0003_auto_20170329_0055.py` → 5.0부터 migrate가 import에서 멈춤 | M 데이터 | 확인 |
| 15 | 코드 | StreamField 7곳에 `use_json_field`가 없음 | 막음 (중간 단계) | 3.0~5.x에서는 필수(5.0: "must include"), 6.0부터 "효과 없음". `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | J 본문 블록 · 모든 본문 | 확인 |
| 16 | 코드 | modeladmin | 막음 | `wagtail.contrib.modeladmin`은 6.0에서 제거. `settings/base.py:57`, `base/wagtail_hooks.py:1-2`, `:71-72`. 대체 패키지 wagtail-modeladmin 2.5.0은 Wagtail 7.0 · 7.4 · 8.0까지만 표기하고 8.1은 없음 | 관리자 메뉴 (keep 범위 밖) | 확인 |
| 17 | 코드 | `from wagtail.search.models import Query` | 막음 | 5.0에서 `wagtail.contrib.search_promotions`로 이동. `search/views.py:6`을 `urls.py`가 불러오므로 사이트 전체가 뜨지 않음 | K 검색 · 조회수 기록 | 확인 |
| 18 | 코드 | 검색 설정의 `'INDEX'` | 위험 | 8.0에서 `INDEX_PREFIX`로 바뀜. `settings/base.py:182`. DB 백엔드가 이 키를 오류로 처리하는지 무시하는지 미확인 | K 검색 | 추측 |
| 19 | 코드 | `USE_L10N = True` | 위험 | Django 5.0에서 설정이 제거되어 지역화가 늘 켜짐. `settings/base.py:152`. "March 21, 2019", "6 a.m." 표기가 그대로일지 미확인 | B 날짜 · 시간 | 제거는 확인, 표기는 추측 |
| 20 | 코드 | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` | 위험 (운영) | Django 5.1에서 제거되고 `STORAGES`로 바뀜. `settings/production.py:92`, `:101`, `:110`. 그대로 두면 whitenoise 압축과 S3 · GCS 미디어가 꺼질 수 있음 | L 미디어 URL · 정적 파일 | 제거는 확인, 결과는 추측 |
| 21 | 코드 | `BASE_URL` | 위험 | 3.0에서 `WAGTAILADMIN_BASE_URL`로 바뀌고 5.0부터 무시. `settings/dev.py:8`, `settings/production.py:34` | 관리자 알림 메일 링크 (범위 밖) | 확인 |
| 22 | 코드 | 검색 뷰가 DB 백엔드로 모델별 `.search()` 호출 | 위험 | `search/views.py:26-36`. Wagtail 8.1이 `modelsearch>=1.3.2,<1.4`에 의존. 같은 검색어에 같은 결과가 나올지 미확인 | K 검색 결과 | 의존은 확인, 결과는 추측 |
| 23 | 코드 | 태그 라우트 정규식 `@route(r'^tags/…')` | 위험 낮음 | `blog/models.py:181-182`. 8.1 소스에 `route = re_path` 별칭이 남아 있음 | E 태그 | 확인 |
| 24 | 코드 | API v2 | 위험 낮음 | `api.py:1-3`, `:13-15`. 8.1 소스의 목록 기본 필드(id, type, detail_url, title, html_url, slug, first_published_at, locale)와 meta 필드(show_in_menus, seo_title, search_description, alias_of, parent)가 지금과 같은 이름. 8.2부터 경고, 9.0에서 제거 예정 | L API | 이름은 확인, 값과 순서는 추측 |
| 25 | 코드 | 문의 메일 `AbstractEmailForm` | 위험 낮음 | `base/models.py:342`. 8.1에도 받는 주소 · 보내는 주소 · 제목 필드와 "label: value" 꼴 본문이 있음. Django 6.0 메일 API 변경의 영향은 미확인 | I 결과 메일 | 일부 추측 |
| 26 | 코드 | `Site.find_for_request`, `serve_preview(request, mode_name)` | 위험 낮음 | `base/templatetags/navigation_tags.py:17`, `blog/models.py:200`. 8.1 소스에 같은 이름과 같은 인자로 있음 | A 메뉴 · E 미리보기 | 확인 |
| 27 | 코드 | `DEFAULT_AUTO_FIELD`를 직접 지정함 | 위험 없음 | `settings/base.py:91`. Django 6.0에서 기본값이 바뀌어도 영향 없음. Django · Python에서 없어진 `index_together`, `timezone.utc`, `distutils`, `imp`는 코드에 없음(grep) | — | 확인 |
| 28 | 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | 막음 | `templates/includes/head.html:30-31`을 모든 화면이 씀. 4번 패키지를 빼면 모든 페이지가 TemplateSyntaxError | 모든 화면 | 확인 |
| 29 | 템플릿 | Font Awesome 4.7 클래스 | 위험 | `templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11` | A 바닥글 아이콘 · 브레드크럼 홈 | 확인 |
| 30 | 템플릿 | `<body class="template-{{ self.get_verbose_name\|slugify }}">` | 위험 | `templates/base.html:7`, `static/css/main.css:522`. 8.1 소스에 `get_verbose_name`이 남아 있는지 확인하지 못함 | A body class | 추측 |
| 31 | 템플릿 | `{% wagtailuserbar %}` | 위험 | `templates/base.html:8`. 사용자 바 구조가 여러 판에 걸쳐 바뀜(8.0에서 항목의 `render` 메서드 제거) | A 사용자 바 (편집자) | 추측 |
| 32 | 템플릿 | 문의 폼 칸을 `{{ field }}`로 직접 그림 | 위험 낮음 | `templates/base/form_page.html:38-40`. Django 5.0에서 aria 속성 처리가 바뀌어 마크업이 조금 달라질 수 있음 | I 폼 | 추측 |
| 33 | 프런트 | Font Awesome CSS와 글꼴 파일이 패키지의 static에서 옴 | 위험 | `site-packages/wagtailfontawesome/templatetags/wagtailfontawesome.py:15` (`wagtailfontawesome/css/fontawesome.css`). 패키지를 빼면 파일도 함께 사라져서 따로 들여와야 함 | A 아이콘 | 확인 |
| 34 | 프런트 | 관리 화면 아이콘 이름 `fa-*` | 위험 | `base/blocks.py:48`, `:59`, `:66`, `base/wagtail_hooks.py:43`, `:51`, `:64`. 새 Wagtail은 SVG 아이콘이라 아이콘이 비어 보일 수 있음 | 관리 화면 (범위 밖) | 추측 |
| 35 | 프런트 | jQuery 1.12 · Bootstrap 3 | 위험 없음 | `templates/base.html:42-43`. 저장소 안의 정적 파일이라 Wagtail · Django 판과 무관 | A ☰ 메뉴 | 확인 |
| 36 | 프런트 | Google 지도 스크립트 | 위험 없음 | `templates/locations/location_page.html:109`, `settings/base.py:176` | F 지도 | 확인 |
| 37 | 데이터 | DB를 한 번에 8.1 스키마로 migrate | 막음 | 지금 DB는 2.16 스키마. 공식 안내는 판마다 makemigrations · migrate를 하고 단계마다 백업 | M 페이지 30 · 이미지 37 | 확인 |
| 38 | 데이터 | StreamField 열을 JSON으로 바꾸는 마이그레이션 (15번의 7곳) | 위험 | SQLite 3.53.1. 본문 데이터 변환이 필요함 | J · 모든 본문 | 추측 |
| 39 | 데이터 | `wagtailsearch_query` 4건, `wagtailsearch_querydailyhits` 4건(둘 다 원래 3건이다. `bread` 1건씩은 2026-12-09 Claude가 확인 중 남겼다) | 위험 | 5.0의 이동 때 일별 조회수는 `copy_daily_hits_from_wagtailsearch`를 돌려야 옮겨짐 | K 조회수 기록 | 확인 |
| 40 | 데이터 | 셋업용 픽스처 `base/fixtures/bakerydemo.json` | 위험 | `wagtailsearch.query` 등 검색어 기록 6건(`:1142`부터), `grouppagepermission`의 `permission_type`(`:1458`)이 새 모델과 맞지 않을 수 있음. `base/management/commands/load_initial_data.py:41`과 `docker-entrypoint.sh:16`에서 씀 → 새로 셋업할 때 loaddata가 실패할 수 있음 | M (새 셋업) | 추측 |
| 41 | 데이터 | 검색 색인 `wagtailsearch_indexentry` 72건 | 위험 | 올린 뒤 `update_index`가 필요한지 읽은 문서에는 없음 | K 검색 | 추측 |
| 42 | 데이터 | 렌디션 56건(원래 15건. 41건은 2026-12-09 15:44 Claude가 확인 중 만들었다), media 파일은 jpg · jpeg · png뿐 | 위험 낮음 | 8.0의 AVIF · WebP 변환 변경은 해당 없음. 렌디션 파일명 규칙이 바뀌는지는 문서에 없음 | L 미디어 URL · 모든 이미지 | 형식은 확인, 파일명은 추측 |
| 43 | 데이터 | 언어는 en 하나 | 위험 낮음 | 8.1에서는 다국어가 켜져 있으면 sitemap이 모든 언어 페이지를 담음. 지금은 en뿐이라 결과가 같음 | L sitemap | 확인 |
| 44 | 데이터 | 저장된 문의 1건 | 위험 낮음 | 단계별 마이그레이션에서 `wagtailforms_formsubmission`이 보존되는지 | I 저장 | 추측 |
| 45 | 데이터 | 8.1에서 redirect를 공개 페이지에만 자동으로 만듦 | 위험 낮음 | 지금 등록된 redirect는 0건 | A 옛 주소 redirect | 확인 |

## keep.md 기준으로 다시 보면
- **모든 화면(A~L):** 12 · 13 · 17 · 28번을 고치기 전에는 아예 뜨지 않는다. 그 뒤에 따로 볼 위험은 다음과 같다
  - A: 아이콘, body class
  - B: 날짜와 시간 표기
  - E: 태그 의존 패키지
  - K: 검색 결과, 조회수, 색인
  - L: API 응답 모양, 운영 미디어 저장소
- **C 홈, D 빵, G 갤러리, H About:** 공통 위험(아이콘, 이미지 패키지) 말고 따로 찾은 위험은 없다
- **N(지금 이상한 동작 9개):** 이번 업그레이드로 코드가 바뀌는 곳이 아니어서 그대로 남는다

## 참고한 문서
- Wagtail 지원 표와 업그레이드 안내: https://docs.wagtail.org/en/stable/releases/upgrading.html
- Wagtail 릴리스 노트(3.0 · 4.0 · 5.0 · 6.0 · 7.0 · 8.0 · 8.1): https://docs.wagtail.org/en/stable/releases/
- Wagtail 8.1 의존 판: https://github.com/wagtail/wagtail/blob/v8.1/pyproject.toml
- Django 릴리스 노트(5.0 · 5.1 · 6.0): https://docs.djangoproject.com/en/6.0/releases/
- Python 3.12 변경 사항: https://docs.python.org/3/whatsnew/3.12.html
- PyPI 각 패키지 페이지

## 아직 읽지 못한 것
- Wagtail 4.1 · 4.2 · 5.1 · 5.2 · 6.1~6.4 · 7.1~7.4 릴리스 노트
- Django 6.0 메일 API의 세부 변경 사항
- whitenoise · dj-database-url의 PyPI 페이지(접속이 막힘)

18 · 22 · 30 · 40 · 41번처럼 "추측"인 줄은 이 문서들에 답이 있을 수 있다.
