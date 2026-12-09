# bakerydemo 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준은 세 가지를 정한다.
  - 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)
  - 「됐다」고 볼 조건
  - 고쳐도 되는 파일의 경계
- 참고: 요청 `notes/request.md`, 지킬 기능 체크리스트 `notes/keep.md`, 문제 기록 `notes/problems.md`, 규칙 `CLAUDE.md`
- **맞다고 볼 값:** 테스트가 맞다고 볼 값은 2022 원본(커밋 `e6ce35a`)이 실제로 낸 출력이다(`tests/expected/`).
  - 업무 규칙으로 다시 계산하지 않는다.
  - 원본의 이상한 동작(`notes/keep.md` 「N. 정할 것」)도 그대로 기대값이다.
  - 예: 문의 폼을 비워 보내면 Subject 칸의 오류만 보인다.
- **번호:** 번호는 `notes/keep.md`의 기능 번호다(CLAUDE.md 「이름 규칙」, 예: `E4`). 「기능 한 줄 → 테스트(`test_e4_…`) → 테스트 출력」을 잇는 고리다.
- **정한 것(2026-12-09, 사람이 「알아서」 맡김):** 새 가상환경 `.venv312`, DB 사본 `bakerydemodb.upgrade`, 기준 태그 `baseline-upgrade`, P-16 제외. 바꾸려면 이 줄과 CLAUDE.md 「실행 환경」을 함께 고친다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 완료 기준 · 변경 범위 | 올리기 전(지금) | Claude가 초안을 쓰고 사람이 확정한다 |
| 유지할 기능의 「테스트」 칸 | 기능 중심 테스트 | 테스트 스킬(feature-tests) |
| 완료 기준의 「결과」 칸 | 올린 뒤 | 사람이 명령을 돌려 적는다 |

## 목표

- Python 3.12 · Django 6.0.x · Wagtail 8.1.x로 **한 번에** 올린다(CLAUDE.md 「공통 규칙」).
- `notes/request.md`의 「유지할 기능」 8가지가 올린 뒤에도 그대로다(아래 표).
- 원본은 바꾸지 않는다. 원본 가상환경 `.venv`(Python 3.10 · Django 4.0.10 · Wagtail 2.16.3)와 실제 DB `bakerydemodb`가 원본이다. 둘은 기대값을 뜨고 견주는 기준이다.
  - 새 판을 설치할 가상환경: `.venv312`(`.gitignore:23`의 `.venv*/`가 무시한다). 「새 Python」은 `.\.venv312\Scripts\python.exe`다.
  - 마이그레이션을 받을 DB 사본: `bakerydemodb.upgrade`(`.gitignore`의 `bakerydemodb.*`가 무시한다). 사람이 `Copy-Item bakerydemodb bakerydemodb.upgrade`로 만든다.
  - 사본을 쓰는 법: `$env:DJANGO_SETTINGS_MODULE='bakerydemo.settings.local'`. `bakerydemo/settings/local.py`(git이 무시한다)는 dev 설정에 DB 이름만 바꾸고, 이름이 `bakerydemodb`면 오류를 낸다. 다른 사본은 `$env:BAKERYDEMO_DB='<이름>'`.
- 기준 태그: `baseline-upgrade`. 사람이 테스트 · 기대값 · 이 문서를 커밋하고 다는 태그다. 이 태그 뒤로 `tests/`와 이 문서(「완료 기준」의 「결과」 칸은 빼고)를 고치지 않는다.

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

기대값은 `notes/capture_expected.py`로 뜬 파일 이름이다(`tests/expected/index.json`의 `name`). 「테스트」 칸은 테스트 스킬이 채운다.

| 요청(request.md) | 지킬 기능(keep.md 번호) | 기대값 | 테스트 |
|---|---|---|---|
| 1 메뉴: 홈과 위 메뉴로 모든 화면에 간다 | A1 · A2 · A3 · A6 · A7 · A9 | `page-*` 30개(머리말 · 메뉴 · 브레드크럼 · 바닥글), `search-no-slash` | |
| 1 메뉴: 좁은 화면에서 ☰ 단추로 메뉴가 열린다 | A5 | 테스트로 볼 수 없다(브라우저 동작). `page-*`의 `navbar-toggle` 마크업만 견주고, 동작은 완료 기준 C10에서 사람이 본다 | |
| 2 블로그: 글 목록 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | E1 · E3 · E4 · E5 · E6 · E7 · E10 | `page-blog`, `page-blog-*`, `blog-tags`, `blog-tags-baking`, `blog-tags-nope`, `blog-tags-nope-follow` | |
| 3 빵: 빵마다 원산지와 종류가 보인다 | D1 · D2 · D3 · D4 | `page-breads`, `page-breads-*`, `breads-page-2`, `breads-page-abc`, `breads-page-99` | |
| 4 매장: 영업시간과 영업 상태 문구가 보인다 | F3 · F4 · B2 | `page-locations-*`(고정 시각 2022-04-11 월 10:00) | |
| 5 검색: 맞는 글 · 빵 · 매장이 나온다 | K1 · K2 · K3 · K4 · K5 · K6 | `search-empty`, `search-bread`, `search-bread-page-2`, `search-yeast`, `search-london`, `search-zzz`. K6은 테스트 DB의 검색어 기록 수로 본다 | |
| 6 문의: 보내면 감사 화면이 뜬다 | I2 · I4 · I6 · I7 · I8 | `page-contact-us`, `contact-post-empty`, `contact-post-ok`, `index.json`의 `mail` | |
| 7 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | L1 ~ L10 | `api-*` 15개, `sitemap` | |
| 8 데이터: DB의 페이지와 이미지가 그대로다 | M1 | 테스트로 지키지 못한다. 테스트는 픽스처 데이터를 쓰기 때문이다. 완료 기준 C6에서 DB 사본으로 본다 | |
| (화면 전체) | A10 ~ A14 · B1 · C1 ~ C7 · G1 · G2 · H1 · J1 ~ J4 · M2 | `page-*` 30개, `not-found` | |

- 기대값에는 비교에서 빼는 곳이 하나뿐이다. CSRF 토큰(`csrfmiddlewaretoken` 값)으로, 두 번 떠서 견줄 때 달랐던 유일한 곳이다. 다른 곳을 빼려면 `notes/tests-<문제>.md` 「비교에서 뺀 부분」에 적고 사람이 확인한다.
- 다음은 테스트로 볼 수 없다. 사람이 완료 기준 C10에서 본다.
  - A15 · A16 · A17 · E11: 초안 · redirect · 로그인이 필요하다
  - F7 · J5 · L11 · L12: 외부 서비스(Google 지도 · oEmbed)가 필요하다
  - L13 · L14 · M4 · M5: 테스트는 DEBUG를 끄고 돈다

## 완료 기준

모두 사람이 돌려 「결과」 칸을 적는다. 「새 Python」은 목표에서 정할 새 가상환경의 `python.exe`이고, 「DB 사본」은 목표에서 정할 사본이다.

| 번호 | 기준 | 확인 명령 | 됐다고 볼 출력 | 결과 |
|---|---|---|---|---|
| C1 | 판 | `<새 Python> --version`, `kituv.py pip list -p <새 가상환경>` | `Python 3.12.x`, `django 6.0.x`, `wagtail 8.1.x` | |
| C2 | 의존성 충돌 없음 | `kituv.py pip check -p <새 가상환경>` | 문제 없음 | |
| C3 | 테스트 전부 통과 | `<새 Python> manage.py test` | `OK`. `skipped`나 `expected failures` 없음. `Ran N tests`의 N이 「유지할 기능」 표 「테스트」 칸의 개수 + 틀 점검 2개와 같다 | |
| C4 | 테스트 · 기대값 · 이 문서가 그대로 | `git diff --exit-code <기준 태그> -- tests/ harness/CONTRACT.md` | 출력 없음, 종료 코드 0. 「결과」 칸의 변경은 빼고 본다 | |
| C5 | 마이그레이션 빈틈 없음 | `<새 Python> manage.py makemigrations --check --dry-run` | `No changes detected` | |
| C6 | 실제 데이터 그대로(M1) | DB 사본에 `migrate` → `showmigrations` → 서버를 띄워 `/api/v2/pages/`와 `/api/v2/images/` | `[ ]` 없음, `total_count` 30과 37 | |
| C7 | 점검 경고 없음 | `<새 Python> -Wa manage.py check` | `System check identified no issues`, 경고 0개 | |
| C8 | 원본 그대로 | `kituv.py pip list -p .venv`, `Get-FileHash bakerydemodb` | wagtail 2.16.3 · django 4.0.10, SHA256 `058F1247EDF0E844EDC153CA892DD6C51D039E414C2A028892C8932E5E68E0D3`(2026-12-09 16:5x에 뜬 값. 이 DB에는 차이 분석 때 Claude가 남긴 검색 기록 1건 · 렌디션 41건이 들어 있다 — `notes/gap.md` #39 · #42) | |
| C9 | 막는 문제가 풀렸다 | `notes/problems.md` P-01 ~ P-08의 「확인 방법」 | 각 「완료 상태」 | |
| C10 | 사람이 화면에서 본다 | 좁은 창의 ☰(A5), 매장 지도(F7), 임베드(J5), 로그인 사용자 바(A17) | 올리기 전과 같다 | |

- P-09 ~ P-17(위험)은 「유지할 기능」의 테스트가 지킨다. P-16(운영 배포: Elasticsearch · S3/GCS · `production.txt`)은 이번 범위에서 뺀다. 요청(`notes/request.md`)이 로컬에서 유저가 쓰는 기능이기 때문이다. `Dockerfile` · `runtime.txt`의 Python 판은 P-01로 고친다.

## 변경 범위

문제마다 정확한 「바꿀 파일」은 `notes/analysis-<문제>.md`에서 사람이 승인한다. 이 절은 그 바깥 경계다. 이 경계 밖을 고쳐야 하면 고치지 말고 묻는다.

**고칠 파일 (경계 안)**

- `requirements/base.txt`, `requirements/production.txt`: 고치기 전에 묻는다(CLAUDE.md 「폴더」)
- `runtime.txt`, `Dockerfile`
- `bakerydemo/settings/base.py`, `bakerydemo/settings/dev.py`, `bakerydemo/settings/production.py`
- `bakerydemo/urls.py`, `bakerydemo/search/views.py`
- `bakerydemo/base/models.py`, `bakerydemo/base/blocks.py`, `bakerydemo/base/wagtail_hooks.py`, `bakerydemo/base/templatetags/navigation_tags.py`, `bakerydemo/base/management/commands/load_initial_data.py`
- `bakerydemo/blog/models.py`, `bakerydemo/breads/models.py`, `bakerydemo/locations/models.py`
- 앱 마이그레이션: `wagtail.core`를 쓰는 기존 8개와 새로 생기는 마이그레이션
- `bakerydemo/templates/includes/head.html`: Font Awesome을 불러오는 줄만
- `bakerydemo/settings/local.py`: git이 무시하는 이 PC의 설정. DB 사본을 가리키는 것 말고는 쓰지 않는다
- `bakerydemo/static/` 아래 새 Font Awesome 파일: 더하기만

**고치지 않을 파일**

- `tests/`(테스트 · `support.py` · `expected/`)와 이 문서: 기준 태그 뒤로
- `notes/request.md`, `notes/keep.md`
- 원본: `.venv/`, `bakerydemodb`, `bakerydemo/media/`
- `bakerydemo/base/fixtures/bakerydemo.json`: 테스트 데이터의 출처다. P-17 때문에 고쳐야 하면 묻고, 기대값을 다시 뜰지 함께 정한다
- 위에 없는 `bakerydemo/templates/`와 `bakerydemo/static/`의 CSS · JS: 화면 출력이 기대값과 같아야 한다
- `.claude/settings.json`

## 하지 말 것

- 기준 태그 뒤에 `tests/`와 이 문서를 고치는 것(「완료 기준」의 「결과」 칸은 빼고)
- 원본 `.venv`에 설치하는 것, 실제 DB `bakerydemodb`에 `migrate` · 서버 · 데이터 명령을 쓰는 것
- 커밋 · 태그(사람이 한다)
