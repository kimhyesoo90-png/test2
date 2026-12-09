"""장면 기대값 뜨기: tests/scenarios.py의 장면마다 2022 원본이 실제로 내는 출력을 떠 둔다.

언제: 앱 코드를 고치기 전에 돌린다. 원본 가상환경(.venv)과 원본 코드(태그 legacy-start = 커밋 e6ce35a)여야 한다.
실행: 저장소 루트에서 다음을 친다.

    .\\.venv\\Scripts\\python.exe notes\\capture_scenarios.py

하는 일: capture_expected.py와 같은 테스트 환경 · 셋업 데이터 · 임시 미디어 · 고정 시각을 쓴다.
테스트와 같이 warm_up()으로 렌디션을 먼저 만들고, 장면마다 트랜잭션 안에서 돌린 뒤 되돌린다.

옮기기: 결과를 읽어 본 뒤, 사람이 tests\\expected\\scenarios\\로 옮긴다. Claude는 tests/expected/에 쓰지 않는다.

    Copy-Item notes\\expected-capture-scenarios tests\\expected\\scenarios -Recurse
"""
import json
import shutil
import sys

import capture_expected as base  # 같은 폴더. 출처 확인과 Django 준비를 같이 쓴다

from django.db import transaction  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402

from tests import scenarios, support  # noqa: E402

OUT = base.ROOT / "notes" / "expected-capture-scenarios"


def main():
    source = base.source_info()
    if source["app_files_changed"]:
        print("앱 파일이 커밋과 다르다. 원본 그대로일 때 떠야 한다:", *source["app_files_changed"], sep="\n  ")
        return 1
    if not (source["python"].startswith("3.10.") and source["django"].startswith("4.0.")
            and source["wagtail"].startswith("2.16.")):
        print("원본 판이 아니다. 원본 가상환경(.venv)의 Python으로 떠야 한다:",
              f"python {source['python']} · django {source['django']} · wagtail {source['wagtail']}")
        return 1

    runner = DiscoverRunner(interactive=False, verbosity=0)
    runner.setup_test_environment()
    old_config = runner.setup_databases()
    results = {}
    try:
        with support.site_media(), support.frozen_now():
            support.load_site()
            client = Client()
            scenarios.warm_up(client)
            for name in scenarios.SCENARIOS:
                with transaction.atomic():
                    results[name] = scenarios.run(name, Client())
                    transaction.set_rollback(True)
    finally:
        runner.teardown_databases(old_config)
        runner.teardown_test_environment()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    index = {"source": source, "scenarios": {}}
    for name, result in results.items():
        entries = []
        for response in result["responses"]:
            response = dict(response)
            body = response.pop("body")
            response["file"] = f"{name}--{response['name']}{base.extension(response['content_type'])}"
            (OUT / response["file"]).write_bytes(body)
            entries.append(response)
        index["scenarios"][name] = {"responses": entries, "facts": result["facts"]}
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print(f"장면 {len(results)}개를 떴다 → {OUT.relative_to(base.ROOT)}")
    for name, item in index["scenarios"].items():
        print(f"  [{name}] facts={item['facts']}")
        for e in item["responses"]:
            print(f"    {e['status']} {e['method']} {e['path']}{' → ' + e['location'] if e['location'] else ''}"
                  f"{' · 메일 %d통' % len(e['mail']) if e['mail'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
