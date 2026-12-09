"""화면 읽기: 유저가 보는 글 · 순서 · 링크만 꺼낸다.

HTML의 세부(태그 이름, class, 들여쓰기, 속성 순서)가 바뀌어도 같은 값이 나오게 읽는다.
- 줄(line): 블록 단위로 끊은, 화면에 보이는 글. 공백은 하나로 줄인다
- 제목(heading): h1~h6 줄과 그 단계
- 링크(link): 글과 주소(href)
- 이미지(image): 대체 글(alt)과 주소(src)
- 영역(region): 화면의 큰 구역. `<nav>`, `<main>`, `<footer>`와 ARIA role(banner · navigation · main · contentinfo)로 정한다
  메뉴와 브레드크럼은 aria-label로 나눈다

기대값(tests/expected/)과 지금 출력을 같은 함수로 읽어 견준다.
"""
import json
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

from django.test import Client

from tests import support

_SKIP = {"script", "style", "template", "noscript", "svg"}
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
_BLOCK = {
    "address", "article", "aside", "blockquote", "body", "br", "dd", "div", "dl", "dt", "fieldset", "figcaption",
    "figure", "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "label", "li", "main", "nav",
    "ol", "option", "p", "pre", "section", "table", "td", "th", "tr", "ul", "button", "textarea", "time",
}
_LANDMARK_TAGS = {"nav": "navigation", "main": "main", "footer": "contentinfo"}
_LANDMARK_ROLES = {"banner", "navigation", "main", "contentinfo", "search"}


def _squash(text):
    return re.sub(r"\s+", " ", text).strip()


@dataclass
class Item:
    kind: str  # line · link · image
    text: str = ""
    href: str = ""
    src: str = ""
    level: int = 0  # 제목이면 1~6
    regions: tuple = ()
    classes: frozenset = frozenset()
    attrs: dict = field(default_factory=dict)

    def __repr__(self):
        if self.kind == "link":
            return f"link({self.text!r} → {self.href})"
        if self.kind == "image":
            return f"image({self.text!r} {self.src})"
        return f"{'h%d' % self.level if self.level else 'line'}({self.text!r})"


class _Reader(HTMLParser):
    def __init__(self, include_templates=False):
        super().__init__(convert_charrefs=True)
        self.skip = _SKIP - {"template"} if include_templates else _SKIP
        self.stack = []  # (tag, attrs)
        self.items = []
        self.buffer = []
        self.links = []  # 열려 있는 링크: [Item, 글 조각들]
        self.title = []
        self.meta = {}
        self.stylesheets = []
        self.scripts = []
        self.times = []
        self.body_classes = []
        self.fields = []

    # --- 문맥 ---
    def _skipping(self):
        return any(tag in self.skip or tag == "head" for tag, _ in self.stack)

    def _regions(self):
        regions = []
        for tag, attrs in self.stack:
            role = attrs.get("role") or _LANDMARK_TAGS.get(tag)
            if tag == "footer" and not attrs.get("role") and any(r.startswith("main") for r in regions):
                continue  # 본문 안의 <footer>(예: 인용 출처)는 바닥글이 아니다
            if role in _LANDMARK_ROLES:
                label = attrs.get("aria-label")
                regions.append(f"{role}:{label}" if label else role)
        return tuple(regions)

    def _classes(self):
        classes = set()
        for _, attrs in self.stack:
            classes.update((attrs.get("class") or "").split())
        return frozenset(classes)

    def _level(self):
        for tag, _ in reversed(self.stack):
            if re.fullmatch(r"h[1-6]", tag):
                return int(tag[1])
        return 0

    def _flush(self):
        text = _squash("".join(self.buffer))
        self.buffer = []
        if text:
            self.items.append(Item("line", text, level=self._level(), regions=self._regions(), classes=self._classes()))

    # --- 태그 ---
    def handle_starttag(self, tag, attrs):
        attrs = {k: (v or "") for k, v in attrs}
        if tag == "meta" and attrs.get("name"):
            self.meta[attrs["name"]] = attrs.get("content", "")
        if tag == "link" and "stylesheet" in attrs.get("rel", ""):
            self.stylesheets.append(attrs.get("href", ""))
        if tag == "script" and attrs.get("src"):
            self.scripts.append(attrs["src"])
        if tag == "body":
            self.body_classes = (attrs.get("class") or "").split()
        if tag in _BLOCK and not self._skipping():
            self._flush()
        if tag == "img" and not self._skipping():
            self.items.append(Item("image", _squash(attrs.get("alt", "")), src=attrs.get("src", ""),
                                   regions=self._regions(), classes=self._classes(), attrs=attrs))
        background = re.search(r"url\(['\"]?([^'\")]+)", attrs.get("style", ""))
        if background and not self._skipping():  # 배경 그림(히어로)도 화면에 보이는 이미지다
            self.items.append(Item("image", "", src=background.group(1), regions=self._regions(),
                                   classes=self._classes(), attrs=attrs))
        if tag in ("input", "select", "textarea") and attrs.get("name"):
            self.fields.append(dict(attrs, tag=tag))
        if tag in _VOID:
            return
        self.stack.append((tag, attrs))
        if tag == "a" and not self._skipping():
            self.links.append([Item("link", href=attrs.get("href", ""), regions=self._regions(),
                                    classes=self._classes(), attrs=attrs), []])
        if tag == "time":
            self.times.append({"datetime": attrs.get("datetime", ""), "attrs": attrs})

    def handle_endtag(self, tag):
        if tag in _VOID or not any(t == tag for t, _ in self.stack):
            return
        if tag in _BLOCK and not self._skipping():
            self._flush()
        while self.stack:
            open_tag, _ = self.stack.pop()
            if open_tag == "a" and self.links:
                item, parts = self.links.pop()
                item.text = _squash("".join(parts))
                self.items.append(item)
            if open_tag == tag:
                break

    def handle_data(self, data):
        if any(tag == "title" for tag, _ in self.stack):
            self.title.append(data)
            return
        if self._skipping():
            return
        self.buffer.append(data)
        for _, parts in self.links:
            parts.append(data)


class Screen:
    """한 화면을 읽은 결과."""

    def __init__(self, html, include_templates=False):
        """include_templates: <template> 안도 읽는다. 스크립트가 꺼내 보여 주는 부분(예: 편집자 사용자 바)."""
        if isinstance(html, bytes):
            html = html.decode("utf-8")
        reader = _Reader(include_templates)
        reader.feed(html)
        reader.close()
        reader._flush()
        self.items = reader.items
        self.title = _squash("".join(reader.title))
        self.meta = reader.meta
        self.stylesheets = reader.stylesheets
        self.scripts = reader.scripts
        self.times = reader.times
        self.body_classes = reader.body_classes
        self.fields = reader.fields

    # --- 구역 ---
    def region(self, name):
        """그 영역 안의 항목만 남긴 화면. name은 'main', 'contentinfo', 'navigation:breadcrumb' 처럼 쓴다."""
        part = Screen.__new__(Screen)
        part.__dict__.update(self.__dict__)
        part.items = [i for i in self.items if any(r == name or r.split(":")[0] == name for r in i.regions)]
        return part

    def after_heading(self, text):
        """그 글의 제목 다음부터, 같거나 더 높은 단계의 다음 제목 앞까지."""
        part = Screen.__new__(Screen)
        part.__dict__.update(self.__dict__)
        start = next(n for n, i in enumerate(self.items) if i.kind == "line" and i.level and i.text == text)
        level = self.items[start].level
        end = next((n for n in range(start + 1, len(self.items))
                    if self.items[n].kind == "line" and self.items[n].level and self.items[n].level <= level),
                   len(self.items))
        part.items = self.items[start + 1:end]
        return part

    # --- 값 ---
    @property
    def lines(self):
        return [i.text for i in self.items if i.kind == "line"]

    @property
    def text(self):
        return " ".join(self.lines)

    @property
    def headings(self):
        return [(i.level, i.text) for i in self.items if i.kind == "line" and i.level]

    @property
    def links(self):
        return [(i.text, i.href) for i in self.items if i.kind == "link"]

    @property
    def images(self):
        return [(i.text, i.src) for i in self.items if i.kind == "image"]

    def links_with_class(self, name):
        return [(i.text, i.href) for i in self.items if i.kind == "link" and name in i.classes]


def screen(body):
    return Screen(body)


def data(body):
    return json.loads(body)


# --- 기대값과 지금 출력을 함께 꺼내는 틀 ---

_EXPECTED = None


def expected_entries():
    global _EXPECTED
    if _EXPECTED is None:
        _EXPECTED = support.load_expected()
    return _EXPECTED


class KeepTestCase(support.SiteTestCase):
    """지킬 기능 테스트의 틀. 기대값의 요청을 그대로 다시 보내 두 출력을 함께 돌려준다."""

    maxDiff = None

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        from tests import scenarios

        scenarios.warm_up(Client())  # 렌디션을 먼저 만든다(이유는 scenarios.warm_up)
        cls._cache = {}

    def pair(self, name, client=None):
        """(기대값, 지금 출력). 둘 다 run_request가 돌려주는 꼴이다. GET은 클래스 안에서 한 번만 보낸다."""
        source, entries = expected_entries()
        expected = entries[name]
        spec = (expected["name"], expected["method"], expected["path"], expected["data"], expected["follow"])
        if client is None and expected["method"] == "GET" and name in self._cache:
            return expected, self._cache[name]
        actual = support.run_request(client or self.client, spec)
        if client is None and expected["method"] == "GET":
            self._cache[name] = actual
        return expected, actual

    def tag_not_found(self):
        """없는 태그 화면. 기대값을 뜰 때처럼 같은 클라이언트로 먼저 따라가지 않고 한 번 연 뒤, 따라가며 연다.
        먼저 연 요청이 남긴 알림도 함께 보이므로, 원본 출력에는 알림이 두 번 나온다."""
        first = self.pair("blog-tags-nope", client=self.client)
        follow = self.pair("blog-tags-nope-follow", client=self.client)
        return first, follow

    def page_names(self):
        """모든 공개 페이지의 기대값 이름(page-…)."""
        return [name for name in expected_entries()[1] if name.startswith("page-")]

    def scenario(self, name):
        """(기대값, 지금 출력). 장면을 이 테스트의 트랜잭션 안에서 돌린다(끝나면 되돌려진다)."""
        from tests import scenarios

        source, expected = scenarios.load_expected()
        actual = scenarios.run(name, self.client)
        actual["responses"] = {r["name"]: r for r in actual["responses"]}
        return expected[name], actual

    def scenario_screens(self, name, response):
        expected, actual = self.scenario(name)
        exp, act = expected["responses"][response], actual["responses"][response]
        self.assertEqual(act["status"], exp["status"], f"{name}/{response}: 상태 코드")
        self.assertEqual(act["location"], exp["location"], f"{name}/{response}: 이동 주소")
        return Screen(exp["body"]), Screen(act["body"])

    def screens(self, name):
        expected, actual = self.pair(name)
        self.assertEqual(actual["status"], expected["status"], f"{name}: 상태 코드")
        return Screen(expected["body"]), Screen(actual["body"])

    def datas(self, name):
        expected, actual = self.pair(name)
        self.assertEqual(actual["status"], expected["status"], f"{name}: 상태 코드")
        return data(expected["body"]), data(actual["body"])

    def assertKeep(self, value, container, what):
        """keep.md에 적힌 값이 2022 원본 출력에도 있는지 본다. 없으면 체크리스트와 원본이 다르다는 뜻이다."""
        self.assertIn(value, container, f"keep.md의 값 {value!r}이(가) 원본 출력({what})에 없다 — 체크리스트와 원본이 다르다")


def fresh_client():
    return Client()
