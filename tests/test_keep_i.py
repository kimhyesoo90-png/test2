"""I. 문의 /contact-us/ — notes/keep.md. 기대값: 2022 원본 출력(tests/expected/)."""
from tests import support
from tests.reading import KeepTestCase, Screen

LABELS = ["Subject", "Your Name", "Your Email", "Purpose", "Body"]


def form_fields(screen):
    """폼 칸(이름, 종류). CSRF 토큰과 머리말 검색창은 뺀다."""
    return [(f["name"], f.get("type") or f["tag"]) for f in screen.fields if f["name"] not in ("q", "csrfmiddlewaretoken")]


def labels_with_mark(screen):
    lines = screen.region("main").lines
    return [(label, lines[lines.index(label) + 1]) for label in LABELS if label in lines]


def purpose_options(screen):
    lines = screen.region("main").lines
    start = lines.index("Purpose") + 2  # "Purpose", "*" 다음
    return lines[start:lines.index("Body")]


class KeepITests(KeepTestCase):
    # 폼 위에 히어로(이미지와 제목)와 본문 블록이 나온다 — `templates/base/form_page.html:5`, `:13-14`
    def test_i1_hero_and_body(self):
        exp, act = self.screens("page-contact-us")
        self.assertEqual(act.images, exp.images)
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertKeep("Contact Us", exp.region("main").lines[:1], "히어로 제목")

    # 폼에 Subject, Your Name, Your Email(이메일 형식), Purpose(드롭다운), Body 칸이 모두 필수 표시(*)와 함께 나온다 — `templates/base/form_page.html:38-40`
    def test_i2_form_fields(self):
        exp, act = self.screens("page-contact-us")
        self.assertEqual(form_fields(act), form_fields(exp))
        self.assertEqual(labels_with_mark(act), labels_with_mark(exp))
        self.assertKeep([(label, "*") for label in LABELS], [labels_with_mark(exp)], "필수 표시")
        self.assertKeep(("your_email", "email"), form_fields(exp), "이메일 칸")

    # Purpose 칸의 선택지가 Comment, Question, Feedback이다 — `base/models.py:330` (값은 DB에 들어 있다)
    def test_i3_purpose_choices(self):
        exp, act = self.screens("page-contact-us")
        self.assertEqual(purpose_options(act), purpose_options(exp))
        self.assertKeep(["Comment", "Question", "Feedback"], [purpose_options(exp)], "Purpose 선택지")

    # 필수 칸을 비우거나 이메일 형식이 틀리면 오류가 나고 다시 입력할 수 있다
    def test_i4_errors_and_retry(self):
        expected, actual = self.pair("contact-post-empty")
        exp, act = Screen(expected["body"]), Screen(actual["body"])
        self.assertEqual(actual["status"], expected["status"])
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        # ⚑ 원본 그대로: 오류 문구는 Subject 칸 것만 보인다(템플릿이 form.subject.errors만 그린다)
        self.assertKeep(["This field is required."],
                        [[l for l in exp.region("main").lines if l == "This field is required."]], "빈 폼 오류")
        exp, act = self.scenario_screens("i4-bad-email", "contact-bad-email")
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertEqual(form_fields(act), form_fields(exp))
        # ⚑ 원본 그대로: 이메일 형식이 틀려도 오류 문구가 보이지 않고, 폼이 다시 나온다
        self.assertKeep(LABELS, [[l for l in LABELS if l in exp.region("main").lines]], "다시 입력할 폼")

    # CSRF 보호가 그대로 동작한다 — `templates/base/form_page.html:28`
    def test_i5_csrf(self):
        expected, actual = self.scenario("i5-csrf")
        exp, act = expected["responses"]["contact-no-csrf"], actual["responses"]["contact-no-csrf"]
        self.assertEqual(act["status"], exp["status"])
        self.assertEqual(actual["facts"], expected["facts"])
        self.assertKeep(403, [exp["status"]], "토큰 없는 요청")
        exp, act = self.screens("page-contact-us")
        self.assertKeep(True, [any(f["name"] == "csrfmiddlewaretoken" for f in exp.fields)], "폼의 CSRF 칸")
        self.assertTrue(any(f["name"] == "csrfmiddlewaretoken" for f in act.fields))

    # 제대로 보내면 히어로와 함께 감사 화면(thank_you_text)이 뜬다 — `templates/base/form_page_landing.html:5`, `:10`
    def test_i6_thank_you(self):
        expected, actual = self.pair("contact-post-ok")
        exp, act = Screen(expected["body"]), Screen(actual["body"])
        self.assertEqual(actual["status"], expected["status"])
        self.assertEqual(act.region("main").lines, exp.region("main").lines)
        self.assertEqual(act.images, exp.images)
        self.assertKeep("We've received your message and will get back to you shortly.", exp.region("main").lines,
                        "감사 문구")

    # 보낸 내용이 문의 기록(FormSubmission)으로 저장된다. 지금 DB에 1건이 있다
    def test_i7_submission_saved(self):
        expected, actual = self.scenario("i7-submission-saved")
        self.assertEqual(actual["facts"], expected["facts"])
        self.assertKeep(1, [expected["facts"]["submissions_added"]], "문의 기록")
        self.assertKeep(support.CONTACT_FORM, [expected["facts"]["saved_form_data"]], "저장된 값")

    # 결과 메일이 간다: 받는 주소 `us@example.com`, 보내는 주소 `you@example.com`, 제목 "Contact message from Wagtail Demo site", 본문에 칸별로 입력한 값이 들어간다. 개발 환경에서는 콘솔에 출력된다 — `base/models.py:342`, `:362-365`, `settings/dev.py:5`
    def test_i8_result_mail(self):
        expected, actual = self.pair("contact-post-ok")
        self.assertEqual(actual["mail"], expected["mail"])
        sent = expected["mail"][0]
        self.assertKeep((["us@example.com"], "you@example.com", "Contact message from Wagtail Demo site"),
                        [(sent["to"], sent["from"], sent["subject"])], "결과 메일")
        self.assertKeep("Subject: Test subject", sent["body"].splitlines(), "메일 본문")
