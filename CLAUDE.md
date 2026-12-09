# bakerydemo — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

레거시 데모 사이트(Wagtail 2.16 · Django 4.0 · Python 3.10)를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 올린 뒤에도 지킬 것은 `notes/request.md`를 따른다. 문제 기록 초안은 `notes/problems.md`에 있다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 요청 · 지킬 기능 체크리스트 · 차이 분석 · 문제 기록 · 문제별 기록과 그 틀(`_template-*.md`) · 기대값 뜨기(`capture_expected.py`) | 묻지 않고 쓴다(`.py`는 묻는다) |
| `harness/` | 검증 기준(`CONTRACT.md`) | 기준 태그 뒤로 고치지 않는다(「결과」 칸은 사람) |
| `tests/` | 테스트와 공용 틀(`support.py`) | 테스트 스킬(feature-tests)만 쓴다 |
| `tests/expected/` | 기대값: 2022 원본이 낸 출력. 사람이 넣는다 | 고치지 않는다 |
| `requirements/` | 의존 패키지 판 | 고치기 전에 묻는다 |
| `.claude/` | 설정 · 스킬 | 고치기 전에 묻는다 |

## 실행 환경

가상환경을 활성화하지 않고 앱 Python `.\.venv\Scripts\python.exe`를 직접 부른다. 명령은 이 저장소 루트(`bakerydemo` 폴더)에서 실행한다.

- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`
- `.venv`(2.16)와 실제 DB `bakerydemodb`는 원본이다. 올린 판은 새 가상환경 `.venv312`에 설치하고, 같은 명령을 `.\.venv312\Scripts\python.exe`로 부른다.
- 올린 판으로 DB를 쓰는 명령(`migrate` · 서버)은 사본에만 쓴다: `$env:DJANGO_SETTINGS_MODULE='bakerydemo.settings.local'`(git이 무시하는 설정, 사본 `bakerydemodb.upgrade`). 검증 기준은 `harness/CONTRACT.md`다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표 (근거: 파일:줄 또는 명령 출력)
3. 사람이 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 이름 규칙

- **문제:** 문제는 `notes/problems.md`의 P-번호다. 「얽힘」으로 함께 푸는 묶음은 번호를 이어 쓴다(예: `P-01-02-10`).
- **문제별 기록:** `notes/analysis-<문제>.md`(원인 분석), `notes/tests-<문제>.md`(테스트 기록), `notes/review-<문제>.md`(리뷰)를 쓴다. 각각 `notes/_template-*.md`를 복사해 채운다.
- **지킬 기능 번호:** `notes/keep.md`의 절 글자에, 그 절의 체크 줄을 위에서부터 센 순번을 붙인다(예: `E4`).
- **테스트 파일:** 회귀 테스트는 `tests/test_keep_<절 글자 소문자>.py`, 재현 테스트는 `tests/test_<문제>.py`다(소문자, `-`는 `_`. 예: `tests/test_p_05.py`).
- **테스트 이름과 주석:** 테스트 이름은 기능 번호로 시작한다(`test_e4_…`). 바로 위 주석 한 줄에 keep.md 문장을 그대로 적는다.

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다.
- 문제는 하나씩 분석하고 고친다. 「얽힘」 묶음은 한 번에 다룬다.
- 사람이 승인한 「바꿀 파일」 밖은 읽기만 한다. 추천안은 원인 분석 기록의 「사람 확인」에 사람이 표시해야 승인된 것이다.
- 고칠 때는 원인에 직접 관련된 코드만, 어떤 입력에도 맞는 일반적인 코드로 고친다. 테스트 데이터의 값에 맞춘 분기나 상수는 쓰지 않는다.
- 기대값은 2022 원본(커밋 `e6ce35a`)이 실제로 낸 출력이다. 업무 규칙으로 다시 계산하지 않는다.
  - 기대값은 `notes/capture_expected.py`로 뜨고, 사람이 `tests/expected/`로 옮긴다. Claude는 기대값을 쓰지 않는다.
  - 기대값이 `notes/keep.md`의 문장과 다르면 고치지 않고 알린다.
- 테스트는 `tests/support.py`의 틀로 데이터와 요청을 준비한다. 셋업과 같은 `load_initial_data`, 임시 미디어, 고정 시각을 쓰는 길로, 기대값을 뜬 길과 같다.
  - `support.py`를 바꾸면 기대값을 다시 떠야 하므로 먼저 묻는다.
  - 비교에서 빼도 되는 것은 CSRF 토큰뿐이다. 다른 부분을 빼려면 테스트 기록에 적고 사람이 확인한다.
- 회귀 테스트가 실패하면 테스트와 기대값은 두고 멈춘다. 재현 테스트는 고치기 전에 실패하는 것이 정상이고, 고친 뒤에 실패하면 멈춘다.
- 뮤테이션 도구는 없다. 스킬의 뮤테이션 단계는 건너뛴다.
- 커밋과 태그는 사람이 한다. `git commit` · `git tag`를 하지 않는다.
