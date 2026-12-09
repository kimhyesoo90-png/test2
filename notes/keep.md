# 지킬 기능 체크리스트 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올리는 동안

요청: [request.md](request.md). 범위는 유저가 보는 화면, 외부 연동 API, 화면에 바로 안 보이는 결과(보낸 문의 등)와 데이터다. 관리자 화면은 넣지 않았다.

- 기준 상태: 커밋 `e6ce35a`(bakerydemo 64a1021, Wagtail 2.16 · Django 4.0 · Python 3.10), DB `bakerydemodb`
- 근거는 `bakerydemo/` 아래 경로 `파일:줄`이다
- 값(개수 · 주소 · 문구)은 2026-12-09에 테스트 클라이언트로 요청해서 확인한 것이다
- 맨 끝 **N. 정할 것**은 지금 동작이 이상한 항목이다. 올리기 전에 유지할지 고칠지 정한다

---

## A. 모든 화면 공통
- [ ] 로고 "The Wagtail Bakery"를 누르면 홈 `/`로 간다 — `templates/includes/header.html:7`
- [ ] 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About이 보이고 각 화면으로 간다. 공개 상태이고 "메뉴에 표시"인 페이지만 나온다 — `base/templatetags/navigation_tags.py:42`, `templates/tags/top_menu.html`
- [ ] 지금 보고 있는 메뉴 항목이 강조된다(`active`) — `base/templatetags/navigation_tags.py:47`, `templates/tags/top_menu.html:5`
- [ ] 메뉴 항목 아래에 "메뉴에 표시"인 하위 페이지가 있으면 드롭다운이 생긴다. 지금 데이터에는 그런 하위 페이지가 없다 — `base/templatetags/navigation_tags.py:44`, `:59-70`, `templates/tags/top_menu.html:6-8`
- [ ] 좁은 화면에서는 ☰ 단추로 메뉴가 열리고 닫힌다 (Bootstrap 3 + jQuery 1.12) — `templates/includes/header.html:8`, `templates/base.html` 아래쪽 script
- [ ] 머리말 검색창에 입력하고 엔터를 누르면 `/search?q=…`로 갔다가 301로 `/search/?q=…`에 넘어간다 — `templates/includes/header.html:15`
- [ ] 브레드크럼이 홈 아이콘 › 상위 페이지 › 현재 페이지로 보인다. 홈에서는 보이지 않는다 — `base/templatetags/navigation_tags.py` `breadcrumbs`, `templates/tags/breadcrumbs.html`
- [ ] 알림 메시지 영역이 모든 화면 위쪽에 있다 — `templates/base.html:19`, `templates/includes/messages.html:1-9`
- [ ] 바닥글에 GitHub · Twitter · wagtail.org 아이콘 링크와 FooterText 문구가 보인다 — `templates/includes/footer.html:8-32`
- [ ] 브라우저 탭 제목이 "Wagtail demo bakery + 페이지 제목"이다. SEO 제목이 있으면 그것을 쓴다 — `templates/includes/head.html:16-17`
- [ ] 페이지의 meta description이 그대로 나온다 — `templates/includes/head.html:23`
- [ ] Font Awesome 아이콘과 웹폰트(Alegreya, Lato, Lora, Open Sans)가 그대로 나온다 — `templates/includes/head.html`
- [ ] `<body>`에 페이지 종류별 class(`template-location-page` 등)가 붙고 CSS가 이 class를 쓴다 — `templates/base.html:7`, `static/css/main.css:522`
- [ ] 이미지가 없는 페이지는 히어로 배경 없이 제목과 부제만 나온다 — `templates/base/include/header-hero.html:3`, `:18`
- [ ] 공개하지 않은(초안) 페이지는 메뉴, 목록, 홈 추천 영역, 검색 어디에도 나오지 않는다. 지금 DB에는 초안이 없어서 하나 만들어 확인한다 — `base/templatetags/navigation_tags.py:42`, `:62`, `blog/models.py:173`, `:207`, `breads/models.py:183`, `locations/models.py:117`, `search/views.py:21-36`
- [ ] 관리자가 등록한 옛 주소로 들어오면 새 주소로 넘어간다 (Redirect 미들웨어). 지금 등록된 것은 0건이다 — `settings/base.py:87`
- [ ] 편집자로 로그인하면 공개 화면에 Wagtail 사용자 바(편집 단추)가 보인다 — `templates/base.html:8`

## B. 날짜와 시간 표기
Django 6으로 올릴 때 특히 확인한다. 이 표기는 `settings/base.py:152`의 `USE_L10N` 설정에 기대는데, 이 설정은 Django 5.0에서 없어졌다.
- [ ] 블로그 날짜가 "March 21, 2019", "Feb. 24, 2019" 꼴로 나온다 — `templates/blog/blog_index_page.html:39`, `templates/blog/blog_page.html:28`
- [ ] 영업시간이 "6 a.m. - 8 p.m." 꼴로 나온다 — `templates/locations/location_page.html:52`, `:55`

## C. 홈 `/`
- [ ] 히어로 영역에 배경 이미지(1920×600), 제목, 소개 문구, CTA 링크가 보이고, CTA를 누르면 `/about/`으로 간다 — `templates/base/home_page.html:7-21`
- [ ] CTA 링크 대상이 비어 있으면 CTA 문구가 링크 없이 글자로만 나온다 — `templates/base/home_page.html:17-20`
- [ ] 프로모 영역에 이미지(200×200), 제목, 본문이 보인다 — `templates/base/home_page.html:31`
- [ ] 추천 영역 1 "Breads"에 빵이 최대 4개 보인다 — `templates/base/home_page.html:43` (N-7 참고)
- [ ] 추천 영역 2 "Locations"에 매장이 3개 보이고, 소개글이 15단어로 잘린다 — `templates/base/home_page.html:83`, `:92`
- [ ] 추천 영역 3 "Blog"에 글이 최대 6개 보인다 — `templates/base/home_page.html:108`
- [ ] 본문 블록(StreamField)이 보인다 (J 참고)

## D. 빵
- [ ] `/breads/` 목록에 빵이 최근 발행순으로 한 페이지에 12개씩 나온다 — `breads/models.py:184`, `:197`
- [ ] 목록 각 항목에 사진(180×180), 이름, Origin, Type이 보인다 — `templates/breads/breads_index_page.html:28`, `:31`
- [ ] 페이지 이동이 동작한다: `?page=N`, previous/next. 숫자가 아니면 1쪽, 범위를 벗어나면 마지막 쪽이 나온다 — `breads/models.py:200-203`, `templates/includes/pagination.html`
- [ ] 상세 화면(예: `/breads/anpan/`)에 제목, 사진(가로 500), 소개, 본문, Origin, Type, Ingredients 목록이 보인다 — `templates/breads/bread_page.html:34`, `:40`, `:47`

## E. 블로그
- [ ] `/blog/` 목록이 발행일(`date_published`) 최신순으로 나온다 — `blog/models.py:172-174`
- [ ] 목록 각 항목에 사진, 제목, 15단어 요약, "날짜 by 저자1, 저자2"가 보인다 — `templates/blog/blog_index_page.html:39`
- [ ] 목록 위에 태그 8개(baking, dessert, fermentation, fire, grain, sandwich, soda, yeast)가 중복 없이 알파벳순으로 보인다 — `blog/models.py:218`
- [ ] 태그를 누르면(예: `/blog/tags/baking/`) 그 태그의 글만 남고 "Viewing all blog posts by baking" 문구가 나온다 — `blog/models.py:182`, `templates/blog/blog_index_page.html:11`
- [ ] 태그 화면의 글 순서는 발행일순이 아니라 정렬 없음(페이지 트리 순서)이다 — `blog/models.py:206-210` (N-8 참고)
- [ ] `/blog/tags/`에 가면 302로 `/blog/`에 돌아간다 — `blog/models.py:181`, `:191`
- [ ] 없는 태그로 가면 302로 `/blog/`에 돌아가고 "There are no blog posts tagged with …" 안내가 뜬다 — `blog/models.py:190-191`
- [ ] 글이 하나도 없으면 "Oh, snap. …" 문구가 나온다 — `templates/blog/blog_index_page.html:50`
- [ ] 상세 화면(예: `/blog/wild-yeast/`)에 히어로, 부제, 소개, 저자 사진(50×50)과 이름, 발행일, 본문이 보인다 — `templates/blog/blog_page.html:20`, `:28`
- [ ] 상세 화면에 "Tagged with" 태그 단추가 있고, 누르면 그 태그 목록으로 간다 — `templates/blog/blog_page.html:36`, `blog/models.py:118`
- [ ] 편집자가 블로그 목록 페이지를 미리보기할 수 있다 — `blog/models.py:200`

## F. 매장
- [ ] `/locations/` 목록이 이름순으로 나온다 — `locations/models.py:117`
- [ ] 목록 각 항목에 사진(660×270), 이름, 주소, Google 지도로 가는 "Map" 단추(`https://google.com/maps/?q=위도,경도`)가 있다 — `templates/locations/locations_index_page.html:28`
- [ ] 상세 화면(예: `/locations/london/`)에 "This location is currently open" 또는 "Sorry, this location is currently closed" 문구가 보인다 — `templates/locations/location_page.html:23`, `:25` (N-1, N-2 참고)
- [ ] 상세 화면에 요일별 영업시간이 보이고, 쉬는 날은 "Closed"로 나온다 — `templates/locations/location_page.html:43`, `:49`
- [ ] 영업시간마다 `<time itemprop="openingHours" datetime="MON: 08:00 - 18:00 UTC">` 형태의 기계가 읽는 표기가 붙는다. 화면에는 보이지 않는다 — `templates/locations/location_page.html:45`
- [ ] 상세 화면에 주소와 본문이 보인다
- [ ] 상세 화면의 Google 지도에 매장 위치 마커가 찍힌다 (L 참고)

## G. 갤러리 `/gallery/`
- [ ] 히어로와 소개가 보인다
- [ ] "Bakeries" 컬렉션의 이미지가 285×200 썸네일과 캡션(이미지 제목)으로 나온다 — `base/templatetags/gallery_tags.py`, `templates/tags/gallery.html:4`

## H. About `/about/`
- [ ] 히어로, 소개, 본문이 보인다 — `templates/base/standard_page.html`

## I. 문의 `/contact-us/`
- [ ] 폼 위에 히어로(이미지와 제목)와 본문 블록이 나온다 — `templates/base/form_page.html:5`, `:13-14`
- [ ] 폼에 Subject, Your Name, Your Email(이메일 형식), Purpose(드롭다운), Body 칸이 모두 필수 표시(*)와 함께 나온다 — `templates/base/form_page.html:38-40`
- [ ] Purpose 칸의 선택지가 Comment, Question, Feedback이다 — `base/models.py:330` (값은 DB에 들어 있다)
- [ ] 필수 칸을 비우거나 이메일 형식이 틀리면 오류가 나고 다시 입력할 수 있다
- [ ] CSRF 보호가 그대로 동작한다 — `templates/base/form_page.html:28`
- [ ] 제대로 보내면 히어로와 함께 감사 화면(thank_you_text)이 뜬다 — `templates/base/form_page_landing.html:5`, `:10`

**화면에 바로 안 보이는 결과**
- [ ] 보낸 내용이 문의 기록(FormSubmission)으로 저장된다. 지금 DB에 1건이 있다
- [ ] 결과 메일이 간다: 받는 주소 `us@example.com`, 보내는 주소 `you@example.com`, 제목 "Contact message from Wagtail Demo site", 본문에 칸별로 입력한 값이 들어간다. 개발 환경에서는 콘솔에 출력된다 — `base/models.py:342`, `:362-365`, `settings/dev.py:5`

## J. 본문 블록 (모든 페이지의 StreamField)
`base/blocks.py`, `templates/blocks/`
- [ ] 제목 블록이 고른 크기(H2, H3, H4)로 나온다
- [ ] 문단 블록(리치텍스트)이 나온다
- [ ] 이미지 블록이 600×600 이미지와 "캡션 - 출처"로 나온다 — `templates/blocks/image_block.html:4-5`
- [ ] 인용 블록이 인용문과 출처로 나온다
- [ ] 임베드 블록(YouTube 등 oEmbed)이 나온다

## K. 검색 `/search/`
- [ ] `?q=bread`로 검색하면 블로그 글, 빵, 매장 중 맞는 것이 나온다 (DB 검색 백엔드) — `search/views.py:26-36`, `settings/base.py:179`
- [ ] 결과 앞에 "Blog post:", "Location:", "Bread" 라벨이 붙는다 — `templates/search/search_results.html:21-25`
- [ ] 결과마다 페이지의 검색 설명(search_description)이 함께 나온다 — `templates/search/search_results.html:29`
- [ ] 한 페이지에 10개씩 나오고 `?page=N`으로 넘긴다 — `search/views.py:48-54`
- [ ] 검색어가 없으면 "You didn't search for anything!", 결과가 없으면 "No results found"가 나온다 — `templates/search/search_results.html:34`, `:36`

**화면에 바로 안 보이는 결과**
- [ ] 검색할 때마다 검색어 조회수가 기록된다 (검색 프로모션 기능이 쓴다) — `search/views.py:38-41`

## L. 외부 연동 API와 외부 서비스

**Wagtail API v2 `/api/v2/`** (로그인 없이 읽기만 가능, 라우터 네임스페이스 `wagtailapi`) — `api.py:13-15`
- [ ] `/api/v2/pages/`가 `{"meta":{"total_count":30},"items":[…]}` 구조로 응답한다
- [ ] 각 항목에 `id`, `title`, `meta.type`(예: `breads.BreadPage`), `meta.detail_url`, `meta.html_url`, `meta.slug`, `meta.first_published_at`, `meta.locale`의 이름과 값이 그대로다 (N-3, N-4 참고)
- [ ] `?fields=*` 응답에 `show_in_menus`, `seo_title`, `search_description`, `alias_of`가 더 들어 있다
- [ ] 쿼리 파라미터 `?type=`, `?fields=`, `?search=`, `?limit=`, `?offset=`, `?child_of=`, `?locale=en`이 동작한다. 다국어 기능은 켜져 있고(en, de, ar), DB에 있는 언어는 en 하나다 — `settings/base.py:59`, `:189-191`
- [ ] 페이지 하나를 조회하는 `/api/v2/pages/<id>/`(예: `/api/v2/pages/60/`)가 동작한다
- [ ] `/api/v2/pages/find/?html_path=/breads/anpan/`에 가면 302로 `/api/v2/pages/35/`에 넘어간다
- [ ] `/api/v2/images/`가 이미지 37개를 주고, 각 항목에 `meta.tags`와 `meta.download_url`(`/media/original_images/…`)이 들어 있다
- [ ] 이미지 상세 `/api/v2/images/<id>/`에 `width`와 `height`가 들어 있다 (예: 8번 → 300 × 282)
- [ ] `/api/v2/documents/`가 응답한다 (지금은 0개)

**그 밖의 외부 연동**
- [ ] `/sitemap.xml`에 공개 페이지가 모두 들어 있고, 각 항목에 `loc`(`http://127.0.0.1:8000/…`)과 `lastmod`(예: `2019-03-29`)가 있다 — `urls.py:22`
- [ ] 매장 상세의 Google Maps JS API가 `GOOGLE_MAP_API_KEY` 설정을 쓰고 `initMap` 콜백으로 지도를 띄운다 — `templates/locations/location_page.html:90`, `:109`, `settings/base.py:176`
- [ ] 임베드 블록의 oEmbed 호출(YouTube 등)이 동작한다
- [ ] `/documents/<id>/<파일명>`으로 문서를 받을 수 있다 — `urls.py:18`
- [ ] `/media/` 아래의 이미지 원본과 렌디션(Wagtail이 크기별로 만든 이미지) URL이 그대로다

## M. 데이터와 오류 화면
- [ ] DB의 페이지 30개와 이미지 37개가 올린 뒤에도 그대로다 — `notes/request.md:13`
- [ ] 없는 주소에 가면 404와 함께 "Page not found" 화면이 나온다 (공통 머리말과 바닥글 포함) — `templates/404.html:3`, `:8`
- [ ] 500 템플릿이 그대로 있다 — `templates/500.html`
- [ ] (개발 모드에서만) `/test404/`, `/test500/`이 오류 화면을 보여 준다 — `urls.py:47-48`
- [ ] (개발 모드에서만) `/favicon.ico`에 가면 302로 `/static/img/bread-favicon.ico`에 넘어간다 — `urls.py:39-40`

---

## N. 정할 것 — 지금 동작이 이상한 항목
올리는 동안 "고쳐진 것"과 "깨진 것"이 섞이지 않도록 하나씩 유지할지 고칠지 정한다.

| # | 지금 동작 | 근거 | 결정 |
|---|---|---|---|
| 1 | 화요일·목요일에는 항상 "closed"로 나온다. 요일 값은 `TUES`/`THUR`로 저장되는데 비교하는 값은 `TUE`/`THU`라서 맞지 않는다 | `locations/choices.py:4`, `:6`, `locations/models.py:188` | |
| 2 | 영업 상태 판단이 매장 현지 시간이 아니라 서버의 로컬 시간 기준이고, "Closed?" 체크도 반영하지 않는다 | `locations/models.py:185-193` | |
| 3 | API의 `html_url`, `detail_url`과 sitemap의 `loc`에 `http://127.0.0.1:8000`이 들어간다. Site 설정에 이 주소가 있기 때문이다 | DB의 Site 설정 | |
| 4 | 페이지 모델에 `api_fields`가 없어서 API에는 기본 필드만 나온다. 새 Wagtail 버전이 `meta`에 키를 더하면 "항목 이름 그대로"를 어떻게 판정할지 정해야 한다 (새 키 허용 / 지금 키 집합과 정확히 같아야 함) | `api.py:13` | |
| 5 | 빵 목록의 페이지 이동 링크가 `?page=&page=2` 모양이다. 이 영역은 빵이 1개만 넘어도 나온다 (지금 11개라 1쪽뿐) | `templates/includes/pagination.html:19`, `templates/breads/breads_index_page.html:41` | |
| 6 | `search_box.html`은 `name="query"`를 쓰는데 검색 뷰는 `q`만 읽는다. 이 템플릿은 어디에서도 쓰지 않는다 | `templates/search/search_box.html:5` | |
| 7 | 홈 추천 영역 1이 4개를 보여 주는데, 관리 화면 도움말에는 3개라고 적혀 있다 | `templates/base/home_page.html:43`, `base/models.py:215` | |
| 8 | 태그 화면은 발행일순 정렬이 없어서 목록 화면과 순서가 다르다. 요청의 "글 목록의 순서가 그대로"가 이 화면에도 해당한다 | `blog/models.py:206-210`, `notes/request.md:7` | |
| 9 | 검색 결과에서 블로그 글과 매장이 아닌 결과는 모두 "Bread" 라벨을 받는다. 다른 라벨과 달리 콜론도 없다 | `templates/search/search_results.html:25` | |
