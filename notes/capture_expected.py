"""기대값 뜨기: 2022 원본(커밋 e6ce35a)이 실제로 내는 출력을 notes/expected-capture/에 떠 둔다.

언제: 앱 코드를 고치기 전에 한 번 돌린다. 지금 코드가 원본 그대로여야 한다.
실행: 저장소 루트에서 다음을 친다.

    .\\.venv\\Scripts\\python.exe notes\\capture_expected.py

하는 일: `manage.py test`와 같은 테스트 환경을 만든다(테스트 DB · DEBUG 끔 · 메일은 메모리로).
tests/support.py의 길로 셋업 데이터를 넣고, 요청마다 응답을 파일로 떠 둔다.
- index.json: 출처(커밋 · 판)와 요청마다 상태 코드 · 이동 주소 · 나간 메일
- 응답 본문: 요청 이름으로 된 파일

옮기기: 결과를 읽어 본 뒤, 사람이 tests\\expected\\로 옮긴다. Claude는 tests/expected/에 쓰지 않는다.

    Copy-Item notes\\expected-capture tests\\expected -Recurse
"""
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notes" / "expected-capture"
EXTENSIONS = {"application/json": ".json", "text/html": ".html", "application/xml": ".xml", "text/xml": ".xml"}

sys.path.insert(0, str(ROOT))
os.chdir(ROOT)  # settings의 템플릿 경로가 저장소 루트 기준이다
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402

from tests import support  # noqa: E402


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def source_info():
    import wagtail

    changed = [line for line in git("status", "--porcelain").splitlines() if line[3:].startswith(("bakerydemo/", "requirements"))]
    return {
        "commit": git("rev-parse", "HEAD"),
        "app_files_changed": changed,
        "python": platform.python_version(),
        "django": django.get_version(),
        "wagtail": wagtail.__version__,
        "fixed_now": support.FIXED_NOW.isoformat(),
    }


def extension(content_type):
    return EXTENSIONS.get(content_type.split(";")[0].strip(), ".txt")


def main():
    source = source_info()
    if source["app_files_changed"]:
        print("앱 파일이 커밋과 다르다. 원본 그대로일 때 떠야 한다:", *source["app_files_changed"], sep="\n  ")
        return 1
    versions = (source["python"].startswith("3.10."), source["django"].startswith("4.0."), source["wagtail"].startswith("2.16."))
    if not all(versions):
        print("원본 판이 아니다. 원본 가상환경(.venv)의 Python으로 떠야 한다:",
              f"python {source['python']} · django {source['django']} · wagtail {source['wagtail']}")
        return 1

    runner = DiscoverRunner(interactive=False, verbosity=0)
    runner.setup_test_environment()
    old_config = runner.setup_databases()
    try:
        with support.site_media(), support.frozen_now():
            support.load_site()
            client = Client()
            results = [support.run_request(client, spec) for spec in support.site_requests(client)]
    finally:
        runner.teardown_databases(old_config)
        runner.teardown_test_environment()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    entries = []
    for result in results:
        body = result.pop("body")
        result["file"] = result["name"] + extension(result["content_type"])
        (OUT / result["file"]).write_bytes(body)
        entries.append(result)
    index = {"source": source, "entries": entries}
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"{len(entries)}개 요청을 떴다 → {OUT.relative_to(ROOT)}")
    for e in entries:
        mail_note = f" · 메일 {len(e['mail'])}통" if e["mail"] else ""
        print(f"  {e['status']} {e['method']} {e['path']}{' → ' + e['location'] if e['location'] else ''}{mail_note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
