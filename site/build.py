#!/usr/bin/env python3
"""Static site generator for the LeetCode solutions repository.

Reads README.md, LOG.md, kotlin/*.kt, python/*.py and the per-problem article
packages under site/content/<num-slug>/, and writes a complete static site
into docs/.

Usage:
    python3 site/build.py

Only the Python standard library is required. Articles are rendered with the
built-in GitHub-flavoured Markdown renderer below, which handles the nested
list indentation and callout syntax used in exported articles. Set
SITE_MARKDOWN=lib to use the optional "markdown" package instead when it is
importable (the built-in renderer is used as the fallback).
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
CONTENT_DIR = SITE_DIR / "content"
STATIC_DIR = SITE_DIR / "static"
DOCS_DIR = ROOT / "docs"

SITE_TITLE = "Kotlin & Python DSA · LeetCode Top Interview 150"
SITE_SHORT = "Kotlin & Python DSA"
GITHUB_URL = "https://github.com/synchz/leetcode"
MEDIUM_URL = "https://medium.com/@ai.prikshit"
LINKEDIN_URL = "https://www.linkedin.com/in/prikshit-k/"
IMAGE_EXTS = {".png", ".gif", ".webp", ".svg", ".jpg", ".jpeg"}
LANGS = [("kotlin", "Kotlin", ".kt"), ("python", "Python", ".py")]
PLACEHOLDER_SLUGS = ["0080-remove-duplicates-from-sorted-array-ii"]


class BuildError(Exception):
    """A problem that should stop the build with a clear message."""


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def warn(msg: str) -> None:
    print(f"warning: {msg}", file=sys.stderr)


# --------------------------------------------------------------------------
# Data model
# --------------------------------------------------------------------------


@dataclass
class Notes:
    approach: str = ""
    complexity: str = ""


@dataclass
class Article:
    meta: dict
    body: str
    placeholder: bool
    assets: list  # sorted list of asset file names
    asset_meta: dict = field(default_factory=dict)  # file name -> {role, placement, fallback, alt, caption}
    asset_dir: Path | None = None


@dataclass
class Problem:
    number: int
    title: str
    url: str
    difficulty: str
    date: str
    slug: str
    solutions: dict = field(default_factory=dict)  # lang -> relative path
    sources: dict = field(default_factory=dict)  # lang -> source text
    notes: dict = field(default_factory=dict)  # lang -> Notes
    stats: dict = field(default_factory=dict)  # lang -> dict(runtime, memory, result, date)
    article: Article | None = None

    @property
    def has_article(self) -> bool:
        return self.article is not None and not self.article.placeholder

    @property
    def num_label(self) -> str:
        return str(self.number)


# --------------------------------------------------------------------------
# Parsing README.md / LOG.md / solution files
# --------------------------------------------------------------------------


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def find_table(text: str, header_cells: list[str]) -> list[list[str]]:
    """Return the body rows of the first markdown table whose header matches."""
    lines = text.splitlines()
    want = [h.lower() for h in header_cells]
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        cells = [c.lower() for c in split_row(line)]
        if cells != want:
            continue
        rows = []
        for body_line in lines[i + 2:]:
            if not body_line.strip().startswith("|"):
                break
            rows.append(split_row(body_line))
        return rows
    return []


LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def parse_readme() -> list[Problem]:
    path = ROOT / "README.md"
    if not path.is_file():
        raise BuildError(f"README.md not found at {path}")
    rows = find_table(
        path.read_text(encoding="utf-8"),
        ["Date solved (IST)", "#", "Problem", "Difficulty", "Points", "Solutions"],
    )
    if not rows:
        raise BuildError("could not find the problem table in README.md")
    problems: dict[int, Problem] = {}
    for row in rows:
        if len(row) < 6:
            raise BuildError(f"malformed README row: {row}")
        date, num, prob, diff, _points, sols = row[:6]
        try:
            number = int(num)
        except ValueError:
            raise BuildError(f"bad problem number in README row: {row}")
        m = LINK_RE.search(prob)
        title, url = (m.group(1), m.group(2)) if m else (prob, "")
        solutions = {}
        slug = ""
        for _label, target in LINK_RE.findall(sols):
            p = Path(target)
            for lang, _name, ext in LANGS:
                if p.suffix == ext:
                    solutions[lang] = target
                    slug = slug or p.stem
        if not slug:
            raise BuildError(f"no solution files linked for problem {number} in README.md")
        if number in problems:
            warn(f"problem {number} listed twice in README.md; keeping the first row")
            continue
        problems[number] = Problem(
            number=number,
            title=title.strip(),
            url=url.strip(),
            difficulty=diff.strip().capitalize(),
            date=date.strip(),
            slug=slug,
            solutions=solutions,
        )
    return [problems[k] for k in sorted(problems)]


def parse_log() -> dict[int, dict[str, dict]]:
    path = ROOT / "LOG.md"
    if not path.is_file():
        warn("LOG.md not found; runtime and memory stats will be empty")
        return {}
    rows = find_table(
        path.read_text(encoding="utf-8"),
        ["Date (IST)", "Problem", "Language", "Result", "Runtime", "Memory", "Points"],
    )
    stats: dict[int, dict[str, dict]] = {}
    for row in rows:
        if len(row) < 6:
            continue
        date, prob, lang, result, runtime, memory = row[:6]
        m = re.match(r"\s*(\d+)\.", prob)
        if not m:
            continue
        number = int(m.group(1))
        lang_key = lang.strip().lower()
        entry = {
            "date": date,
            "result": result,
            "runtime": runtime,
            "memory": memory,
            "backfill": "(backfill)" in prob.lower(),
        }
        per = stats.setdefault(number, {})
        prev = per.get(lang_key)
        accepted = result.strip().lower() == "accepted"
        # Rows are chronological: the latest Accepted row wins; a non-accepted
        # row is only used while no Accepted row exists for that language.
        if accepted or prev is None or prev["result"].strip().lower() != "accepted":
            per[lang_key] = entry
    return stats


def parse_header_notes(source: str, lang: str) -> Notes:
    prefix = "//" if lang == "kotlin" else "#"
    comment_lines = []
    for line in source.splitlines():
        s = line.strip()
        if not s.startswith(prefix):
            break
        comment_lines.append(s[len(prefix):])
    approach: list[str] = []
    complexity = ""
    mode = None
    for raw in comment_lines:
        text = raw.strip()
        if text.lower().startswith("approach:"):
            mode = "approach"
            rest = text[len("approach:"):].strip()
            if rest:
                approach.append(rest)
            continue
        if text.lower().startswith("complexity:"):
            mode = None
            complexity = text[len("complexity:"):].strip()
            continue
        if not text:
            mode = None
            continue
        if mode == "approach":
            approach.append(text)
    return Notes(approach=" ".join(approach).strip(), complexity=complexity)


def load_sources(problems: list[Problem]) -> None:
    for p in problems:
        for lang, _name, _ext in LANGS:
            rel = p.solutions.get(lang)
            if not rel:
                continue
            path = ROOT / rel
            if not path.is_file():
                raise BuildError(f"solution file listed in README.md is missing: {rel}")
            src = path.read_text(encoding="utf-8")
            p.sources[lang] = src
            p.notes[lang] = parse_header_notes(src, lang)


# --------------------------------------------------------------------------
# Article packages
# --------------------------------------------------------------------------


def parse_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines(keepends=True)
    if lines[0].strip() != "---":
        return {}, text
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            meta = {}
            for raw in lines[1:i]:
                m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*?)\s*$", raw)
                if not m:
                    continue
                val = m.group(2)
                if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                    val = val[1:-1]
                meta[m.group(1).lower()] = val
            return meta, "".join(lines[i + 1:])
    return {}, text


def is_true(val) -> bool:
    return str(val).strip().lower() in ("true", "yes", "1", "on")


def complexity_parts(text: str) -> list[tuple[str, str, str]]:
    """Split 'time O(n), space O(1) extra' into (label, big-O, detail) parts."""
    parts = []
    for m in re.finditer(r"\b(time|space)\b\s*(.*?)(?=,\s*(?:time|space)\b|$)", text, re.I):
        label = m.group(1).capitalize()
        rest = m.group(2).strip().rstrip(",")
        bigo, detail = extract_big_o(rest)
        parts.append((label, bigo, detail))
    return parts


def extract_big_o(text: str) -> tuple[str, str]:
    i = text.find("O(")
    if i < 0:
        return "", text
    depth = 0
    for j in range(i + 1, len(text)):
        if text[j] == "(":
            depth += 1
        elif text[j] == ")":
            depth -= 1
            if depth == 0:
                bigo = text[i:j + 1]
                detail = (text[:i] + text[j + 1:]).strip()
                return bigo, detail
    return "", text


def placeholder_markdown(p: Problem) -> str:
    notes = p.notes.get("kotlin") or p.notes.get("python") or Notes()
    lines = [
        "---",
        f"title: {p.title}",
        "placeholder: true",
        "---",
        "",
        "<!-- Temporary placeholder built only from the solution file header notes.",
        "     It is replaced when a full solution article is imported. -->",
        "",
    ]
    if notes.approach:
        lines += ["## Approach", "", notes.approach, ""]
    parts = complexity_parts(notes.complexity) if notes.complexity else []
    if parts:
        lines += ["## Complexity", ""]
        for label, bigo, detail in parts:
            item = f"- **{label}:** `{bigo}`" if bigo else f"- **{label}:** {detail}"
            if bigo and detail:
                item += f" {detail}"
            lines.append(item)
        lines.append("")
    elif notes.complexity:
        lines += ["## Complexity", "", notes.complexity, ""]
    return "\n".join(lines)


def ensure_placeholders(problems: list[Problem]) -> list[str]:
    created = []
    by_slug = {p.slug: p for p in problems}
    for slug in PLACEHOLDER_SLUGS:
        p = by_slug.get(slug)
        if p is None:
            continue
        path = CONTENT_DIR / slug / "article.md"
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(placeholder_markdown(p), encoding="utf-8")
        created.append(slug)
    return created


def load_articles(problems: list[Problem]) -> None:
    by_slug = {p.slug: p for p in problems}
    if not CONTENT_DIR.is_dir():
        return
    for d in sorted(CONTENT_DIR.iterdir()):
        if not d.is_dir():
            continue
        art = d / "article.md"
        if not art.is_file():
            continue
        p = by_slug.get(d.name)
        if p is None:
            warn(f"content package {d.name} does not match any solved problem; skipped")
            continue
        meta, body = parse_front_matter(art.read_text(encoding="utf-8"))
        assets = []
        adir = d / "assets"
        if adir.is_dir():
            assets = sorted(
                f.name for f in adir.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTS
            )
        p.article = Article(
            meta=meta,
            body=body,
            placeholder=is_true(meta.get("placeholder", "")),
            assets=assets,
            asset_meta=load_asset_meta(d, meta, assets),
            asset_dir=adir if adir.is_dir() else None,
        )


ASSET_ROLES = {"cover", "inline", "gallery"}


def load_asset_meta(d: Path, meta: dict, assets: list) -> dict:
    """Optional per-asset metadata: site/content/<slug>/assets.json plus front matter keys.

    assets.json maps a file name to {"role": "cover"|"inline"|"gallery", "alt": ..., "caption": ...,
    "placement": ..., "fallback": ...}. Front matter may set cover, cover_alt and cover_caption.
    """
    out: dict = {}
    path = d / "assets.json"
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise BuildError(f"{path.relative_to(ROOT)} is not valid JSON: {e}") from e
        if not isinstance(data, dict):
            raise BuildError(f"{path.relative_to(ROOT)} must map file names to objects")
        for name, entry in data.items():
            if not isinstance(entry, dict):
                raise BuildError(f"{path.relative_to(ROOT)}: entry for {name!r} must be an object")
            name = Path(name).name
            if name not in assets:
                warn(f"{path.relative_to(ROOT)}: {name} is not in assets/; ignored")
                continue
            role = str(entry.get("role", "")).strip().lower()
            if role and role not in ASSET_ROLES:
                warn(f"{path.relative_to(ROOT)}: unknown role {role!r} for {name}; ignored")
                role = ""
            clean = {k: str(entry[k]).strip() for k in ("alt", "caption", "placement", "fallback") if entry.get(k)}
            if role:
                clean["role"] = role
            out[name] = clean
    cover = Path(str(meta.get("cover", ""))).name if meta.get("cover") else ""
    if cover in assets:
        entry = out.setdefault(cover, {})
        entry["role"] = "cover"
        if meta.get("cover_alt"):
            entry["alt"] = str(meta["cover_alt"])
        if meta.get("cover_caption"):
            entry["caption"] = str(meta["cover_caption"])
    return out


def image_size(path: Path) -> tuple[int, int] | None:
    """Pixel size of a PNG, GIF or JPEG file (used for width/height attributes)."""
    try:
        with path.open("rb") as f:
            head = f.read(32)
            if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
                return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
            if head[:6] in (b"GIF87a", b"GIF89a"):
                return int.from_bytes(head[6:8], "little"), int.from_bytes(head[8:10], "little")
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    marker = f.read(2)
                    if len(marker) < 2 or marker[0] != 0xFF:
                        return None
                    if marker[1] in (0xD8, 0x01) or 0xD0 <= marker[1] <= 0xD7:
                        continue
                    length = int.from_bytes(f.read(2), "big")
                    if 0xC0 <= marker[1] <= 0xCF and marker[1] not in (0xC4, 0xC8, 0xCC):
                        data = f.read(5)
                        return int.from_bytes(data[3:5], "big"), int.from_bytes(data[1:3], "big")
                    f.seek(length - 2, 1)
    except OSError:
        return None
    return None


# --------------------------------------------------------------------------
# Syntax highlighting (build time, no external library)
# --------------------------------------------------------------------------

KOTLIN_KW = set(
    """abstract actual annotation as break by catch class companion const constructor continue
    crossinline data do dynamic else enum expect external field final finally for fun get if import
    in infix init inline inner interface internal is lateinit noinline object open operator out
    override package private protected public reified return sealed set super suspend tailrec this
    throw try typealias val value var vararg when where while""".split()
)
PY_KW = set(
    """and as assert async await break class continue def del elif else except finally for from
    global if import in is lambda nonlocal not or pass raise return try while with yield match case""".split()
)
CLIKE_KW = set(
    """abstract auto break case catch class const continue default delete do else enum export
    extends final finally for func function go if implements import in instanceof interface let
    new package private protected public return static struct super switch this throw try type
    typeof var void while yield fn impl mut pub use mod match loop async await def val fun""".split()
)
LITERALS = {"true", "false", "null", "None", "True", "False", "self", "this", "it", "nil", "undefined"}
PY_BUILTINS = set(
    """len range enumerate zip min max sum sorted reversed abs int str float list dict set tuple
    print map filter any all isinstance iter next ord chr divmod pow round""".split()
)

NUM = r"0[xX][0-9a-fA-F_]+[uUL]*|\d[\d_]*(?:\.\d+)?(?:[eE][+-]?\d+)?[LlFfDdUu]?"
C_TOKEN_RE = re.compile(
    r"(?P<c>//[^\n]*|/\*[\s\S]*?\*/)"
    r'|(?P<s>"""[\s\S]*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`[^`\n]*`)'
    r"|(?P<a>@[A-Za-z_]\w*)"
    rf"|(?P<n>\b(?:{NUM})\b)"
    r"|(?P<i>[A-Za-z_]\w*)"
)
PY_TOKEN_RE = re.compile(
    r"(?P<c>#[^\n]*)"
    r'|(?P<s>(?:\b[rRbBuUfF]{1,2})?(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'))'
    r"|(?P<a>^[ \t]*@[A-Za-z_][\w.]*)"
    rf"|(?P<n>\b(?:{NUM})\b)"
    r"|(?P<i>[A-Za-z_]\w*)",
    re.M,
)
SH_TOKEN_RE = re.compile(r'(?P<c>#[^\n]*)|(?P<s>"(?:\\.|[^"\\\n])*"|\'[^\'\n]*\')')

LANG_ALIASES = {
    "kt": "kotlin", "kts": "kotlin", "kotlin": "kotlin",
    "py": "python", "python": "python", "python3": "python", "py3": "python",
    "java": "clike", "js": "clike", "javascript": "clike", "ts": "clike", "typescript": "clike",
    "c": "clike", "cpp": "clike", "c++": "clike", "go": "clike", "rust": "clike", "swift": "clike",
    "scala": "clike", "csharp": "clike", "cs": "clike",
    "sh": "shell", "bash": "shell", "shell": "shell", "console": "shell", "zsh": "shell",
}

LANG_LABELS = {
    "kt": "Kotlin", "kotlin": "Kotlin", "py": "Python", "python": "Python", "python3": "Python",
    "java": "Java", "js": "JavaScript", "javascript": "JavaScript", "ts": "TypeScript",
    "typescript": "TypeScript", "sh": "Shell", "bash": "Shell", "text": "Text", "txt": "Text",
    "cpp": "C++", "c": "C", "go": "Go", "rust": "Rust", "swift": "Swift", "json": "JSON",
}


def tokenize(code: str, lang: str) -> list[tuple[str, str]]:
    kind = LANG_ALIASES.get(lang.lower(), "")
    if kind == "kotlin":
        regex, keywords = C_TOKEN_RE, KOTLIN_KW
    elif kind == "python":
        regex, keywords = PY_TOKEN_RE, PY_KW
    elif kind == "clike":
        regex, keywords = C_TOKEN_RE, CLIKE_KW
    elif kind == "shell":
        regex, keywords = SH_TOKEN_RE, set()
    else:
        return [("", code)]
    tokens: list[tuple[str, str]] = []
    pos = 0
    for m in regex.finditer(code):
        if m.start() > pos:
            tokens.append(("", code[pos:m.start()]))
        group = m.lastgroup
        text = m.group(0)
        cls = ""
        if group == "c":
            cls = "tok-c"
        elif group == "s":
            cls = "tok-s"
        elif group == "a":
            cls = "tok-a"
        elif group == "n":
            cls = "tok-n"
        elif group == "i":
            if text in keywords:
                cls = "tok-k"
            elif text in LITERALS:
                cls = "tok-l"
            elif text[0].isupper():
                cls = "tok-t"
            elif re.match(r"\s*\(", code[m.end():m.end() + 8]):
                cls = "tok-b" if (kind == "python" and text in PY_BUILTINS) else "tok-f"
        tokens.append((cls, text))
        pos = m.end()
    if pos < len(code):
        tokens.append(("", code[pos:]))
    return tokens


def highlight(code: str, lang: str) -> str:
    """Return highlighted HTML with one <span class="ln"> per source line."""
    code = code.replace("\r\n", "\n").replace("\t", "    ")
    if code.endswith("\n"):
        code = code[:-1]
    lines: list[str] = [""]
    for cls, text in tokenize(code, lang):
        pieces = text.split("\n")
        for k, piece in enumerate(pieces):
            if k > 0:
                lines.append("")
            if piece:
                lines[-1] += f'<span class="{cls}">{esc(piece)}</span>' if cls else esc(piece)
    return "\n".join(f'<span class="ln">{ln}</span>' for ln in lines)


# --------------------------------------------------------------------------
# Markdown rendering
# --------------------------------------------------------------------------

try:  # optional dependency
    import markdown as _markdown_lib  # type: ignore
except Exception:  # pragma: no cover - depends on environment
    _markdown_lib = None


def render_markdown(text: str) -> str:
    use_lib = _markdown_lib is not None and os.environ.get("SITE_MARKDOWN", "").lower() == "lib"
    if use_lib:
        raw = _markdown_lib.markdown(text, extensions=["tables", "fenced_code", "sane_lists"], output_format="html")
    else:
        raw = MiniMarkdown().render(text)
    return raw


class MiniMarkdown:
    """A compact Markdown renderer covering the CommonMark/GFM subset used here."""

    FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([\w+#.-]*)[^\n]*$")
    HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:\s+(.*?))?\s*#*\s*$")
    HR_RE = re.compile(r"^ {0,3}([-*_])(?:\s*\1){2,}\s*$")
    LIST_RE = re.compile(r"^( {0,12})([-*+]|\d{1,9}[.)])(\s+|$)(.*)$")
    TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")
    HTML_BLOCK_RE = re.compile(
        r"^ {0,3}<(/?(?:div|details|summary|figure|figcaption|img|p|table|thead|tbody|tr|td|th|video|"
        r"picture|source|section|center|br|hr|ul|ol|li|pre|blockquote|h[1-6]|aside|iframe)\b|!--)",
        re.I,
    )

    def render(self, text: str) -> str:
        text = text.replace("\r\n", "\n").replace("\t", "    ")
        return self.blocks(text.split("\n"))

    # ---- block level -----------------------------------------------------

    def is_block_start(self, line: str) -> bool:
        return bool(
            self.FENCE_RE.match(line)
            or self.HEADING_RE.match(line)
            or self.HR_RE.match(line)
            or line.lstrip().startswith(">")
            or self.HTML_BLOCK_RE.match(line)
            or re.match(r"^ {0,3}([-*+]|\d{1,9}[.)])\s+\S", line)
        )

    def blocks(self, lines: list[str]) -> str:
        out: list[str] = []
        i, n = 0, len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            m = self.FENCE_RE.match(line)
            if m:
                fence, lang = m.group(1), m.group(2)
                indent = len(line) - len(line.lstrip(" "))
                body = []
                i += 1
                while i < n and not re.match(rf"^ {{0,3}}{re.escape(fence[0])}{{{len(fence)},}}\s*$", lines[i]):
                    ln = lines[i]
                    body.append(ln[indent:] if ln[:indent].strip() == "" else ln.lstrip())
                    i += 1
                i += 1
                cls = f' class="language-{esc(lang)}"' if lang else ""
                out.append(f"<pre><code{cls}>{esc(chr(10).join(body))}\n</code></pre>")
                continue
            m = self.HEADING_RE.match(line)
            if m:
                level = len(m.group(1))
                out.append(f"<h{level}>{self.inline(m.group(2) or '')}</h{level}>")
                i += 1
                continue
            if self.HR_RE.match(line):
                out.append("<hr>")
                i += 1
                continue
            if line.lstrip().startswith(">"):
                quote = []
                while i < n and lines[i].strip() and lines[i].lstrip().startswith(">"):
                    q = lines[i].lstrip()[1:]
                    quote.append(q[1:] if q.startswith(" ") else q)
                    i += 1
                out.append(f"<blockquote>\n{self.blocks(quote)}\n</blockquote>")
                continue
            if "|" in line and i + 1 < n and self.TABLE_SEP_RE.match(lines[i + 1]) and "-" in lines[i + 1]:
                rows = [line, lines[i + 1]]
                i += 2
                while i < n and lines[i].strip() and "|" in lines[i]:
                    rows.append(lines[i])
                    i += 1
                out.append(self.table(rows))
                continue
            if self.LIST_RE.match(line) and self.LIST_RE.match(line).group(4).strip():
                i = self.list_block(lines, i, out)
                continue
            if self.HTML_BLOCK_RE.match(line):
                block = []
                while i < n and lines[i].strip():
                    block.append(lines[i])
                    i += 1
                out.append("\n".join(block))
                continue
            para = [line.strip()]
            i += 1
            while i < n and lines[i].strip() and not self.is_block_start(lines[i]):
                if re.match(r"^ {0,3}(=+|-+)\s*$", lines[i]) and len(para) >= 1:
                    level = 1 if lines[i].strip()[0] == "=" else 2
                    out.append(f"<h{level}>{self.inline(' '.join(para))}</h{level}>")
                    para = []
                    i += 1
                    break
                para.append(lines[i].strip())
                i += 1
            if para:
                out.append(f"<p>{self.inline(chr(10).join(para))}</p>")
        return "\n".join(out)

    def list_block(self, lines: list[str], i: int, out: list[str]) -> int:
        n = len(lines)
        first = self.LIST_RE.match(lines[i])
        base_indent = len(first.group(1))
        ordered = first.group(2)[0].isdigit()
        start = int(first.group(2)[:-1]) if ordered else 1
        items: list[list[str]] = []
        loose = False
        while i < n:
            m = self.LIST_RE.match(lines[i])
            if not m or len(m.group(1)) != base_indent or m.group(2)[0].isdigit() != ordered:
                break
            content_indent = len(m.group(1)) + len(m.group(2)) + min(len(m.group(3)), 4)
            item = [m.group(4)]
            i += 1
            while i < n:
                ln = lines[i]
                if not ln.strip():
                    # blank line: continue only if the next non-blank line is indented
                    j = i
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and (len(lines[j]) - len(lines[j].lstrip(" "))) >= content_indent:
                        item.extend([""] * (j - i))
                        loose = True
                        i = j
                        continue
                    if j < n:
                        nm = self.LIST_RE.match(lines[j])
                        if nm and len(nm.group(1)) == base_indent and nm.group(2)[0].isdigit() == ordered:
                            loose = True
                    i = j
                    break
                indent = len(ln) - len(ln.lstrip(" "))
                if indent >= content_indent:
                    item.append(ln[content_indent:])
                elif indent > base_indent and self.LIST_RE.match(ln):
                    item.append(ln[min(indent, content_indent):])
                elif self.LIST_RE.match(ln) or self.is_block_start(ln):
                    break
                else:
                    item.append(ln.strip())  # lazy continuation
                i += 1
            items.append(item)
            if i < n and not lines[i - 1].strip() and not self.LIST_RE.match(lines[i]):
                break
        tag = "ol" if ordered else "ul"
        start_attr = f' start="{start}"' if ordered and start != 1 else ""
        parts = [f"<{tag}{start_attr}>"]
        for item in items:
            task = ""
            tm = re.match(r"^\[([ xX])\]\s+", item[0])
            if tm and not ordered:
                checked = " checked" if tm.group(1).lower() == "x" else ""
                task = f'<input type="checkbox" disabled{checked}> '
                item[0] = item[0][tm.end():]
            inner = self.blocks(item)
            if not loose and inner.startswith("<p>"):
                # tight list: unwrap the first paragraph
                end = inner.find("</p>")
                inner = inner[3:end] + inner[end + 4:]
            parts.append(f"<li>{task}{inner}</li>")
        parts.append(f"</{tag}>")
        out.append("\n".join(parts))
        return i

    def table(self, rows: list[str]) -> str:
        header = split_row(rows[0])
        aligns = []
        for cell in split_row(rows[1]):
            c = cell.strip()
            if c.startswith(":") and c.endswith(":"):
                aligns.append("center")
            elif c.endswith(":"):
                aligns.append("right")
            elif c.startswith(":"):
                aligns.append("left")
            else:
                aligns.append("")

        def attr(k: int) -> str:
            a = aligns[k] if k < len(aligns) else ""
            return f' style="text-align: {a}"' if a else ""

        out = ["<table>", "<thead>", "<tr>"]
        out += [f"<th{attr(k)}>{self.inline(c)}</th>" for k, c in enumerate(header)]
        out += ["</tr>", "</thead>", "<tbody>"]
        for row in rows[2:]:
            cells = split_row(row)
            cells += [""] * (len(header) - len(cells))
            out.append("<tr>")
            out += [f"<td{attr(k)}>{self.inline(c)}</td>" for k, c in enumerate(cells[: len(header)])]
            out.append("</tr>")
        out += ["</tbody>", "</table>"]
        return "\n".join(out)

    # ---- inline level ------------------------------------------------------

    def inline(self, text: str) -> str:
        stash: list[str] = []

        def keep(s: str) -> str:
            stash.append(s)
            return f"\x00{len(stash) - 1}\x00"

        # code spans
        text = re.sub(r"(`+)(.+?)\1", lambda m: keep(f"<code>{esc(m.group(2).strip())}</code>"), text, flags=re.S)
        # backslash escapes
        text = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>~<])", lambda m: keep(esc(m.group(1))), text)
        # autolinks
        text = re.sub(
            r"<(https?://[^\s>]+)>",
            lambda m: keep(f'<a href="{esc(m.group(1))}">{esc(m.group(1))}</a>'),
            text,
        )
        # raw inline html tags and comments
        text = re.sub(r"<!--[\s\S]*?-->|</?[A-Za-z][\w-]*(?:\s[^<>]*)?/?>", lambda m: keep(m.group(0)), text)
        text = esc(text).replace("&#x27;", "'")

        def img(m: re.Match) -> str:
            alt, src, title = m.group(1), m.group(2), m.group(3)
            t = f' title="{title}"' if title else ""
            return keep(f'<img src="{src}" alt="{alt}"{t}>')

        text = re.sub(r"!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+&quot;(.*?)&quot;)?\s*\)", img, text)

        def link(m: re.Match) -> str:
            label, href, title = m.group(1), m.group(2), m.group(3)
            t = f' title="{title}"' if title else ""
            return f'<a href="{href}"{t}>{label}</a>'

        text = re.sub(r"\[([^\]]+)\]\(\s*<?([^)\s>]+)>?(?:\s+&quot;(.*?)&quot;)?\s*\)", link, text)
        text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", text, flags=re.S)
        text = re.sub(r"(?<!\w)__(?=\S)(.+?)(?<=\S)__(?!\w)", r"<strong>\1</strong>", text, flags=re.S)
        text = re.sub(r"(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])", r"<em>\1</em>", text, flags=re.S)
        text = re.sub(r"(?<![\w_])_(?=[^\s_])(.+?)(?<=[^\s_])_(?![\w_])", r"<em>\1</em>", text, flags=re.S)
        text = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<del>\1</del>", text, flags=re.S)
        text = re.sub(r" {2,}\n|\\\n", "<br>\n", text)
        while "\x00" in text:
            new = re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], text)
            if new == text:
                break
            text = new
        return text


# --------------------------------------------------------------------------
# HTML post-processing (shared by the two renderers)
# --------------------------------------------------------------------------

CALLOUT_KINDS = {
    "note": ("note", "Note"),
    "tip": ("tip", "Tip"),
    "hint": ("tip", "Hint"),
    "important": ("important", "Important"),
    "key idea": ("important", "Key idea"),
    "insight": ("important", "Insight"),
    "takeaway": ("important", "Takeaway"),
    "remember": ("important", "Remember"),
    "warning": ("warning", "Warning"),
    "caution": ("caution", "Caution"),
    "pitfall": ("warning", "Pitfall"),
    "gotcha": ("warning", "Gotcha"),
}

CALLOUT_ICONS = {
    "note": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.5a6.5 6.5 0 1 1 0 13 6.5 6.5 0 0 1 0-13Zm0 5.25a.75.75 0 0 0-.75.75v3.5a.75.75 0 0 0 1.5 0V7.5A.75.75 0 0 0 8 6.75ZM8 4a1 1 0 1 0 0 2 1 1 0 0 0 0-2Z"/></svg>',
    "tip": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1a5 5 0 0 0-3 9v1.75c0 .41.34.75.75.75h4.5c.41 0 .75-.34.75-.75V10a5 5 0 0 0-3-9Zm-2 13.25c0-.41.34-.75.75-.75h2.5a.75.75 0 0 1 0 1.5h-2.5a.75.75 0 0 1-.75-.75Z"/></svg>',
    "important": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 2.75C2 1.78 2.78 1 3.75 1h8.5c.97 0 1.75.78 1.75 1.75v7.5c0 .97-.78 1.75-1.75 1.75H8.06l-3.28 2.8A.75.75 0 0 1 3.5 14.2V12h.25A1.75 1.75 0 0 1 2 10.25Zm6 .75a.75.75 0 0 0-.75.75v3a.75.75 0 0 0 1.5 0v-3A.75.75 0 0 0 8 3.5Zm0 6.5a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z"/></svg>',
    "warning": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6.46 1.88a1.75 1.75 0 0 1 3.08 0l5.25 9.68A1.75 1.75 0 0 1 13.25 14H2.75a1.75 1.75 0 0 1-1.54-2.44Zm1.54 3.37a.75.75 0 0 0-.75.75v3a.75.75 0 0 0 1.5 0V6a.75.75 0 0 0-.75-.75ZM8 12a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z"/></svg>',
}
CALLOUT_ICONS["caution"] = CALLOUT_ICONS["warning"]


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def slugify(text: str) -> str:
    s = re.sub(r"[^\w\s-]", "", text.lower()).strip()
    s = re.sub(r"[\s_-]+", "-", s)
    return s or "section"


def transform_blockquotes(src: str) -> str:
    out = []
    pos = 0
    open_re = re.compile(r"<blockquote>")
    while True:
        m = open_re.search(src, pos)
        if not m:
            out.append(src[pos:])
            break
        out.append(src[pos:m.start()])
        depth, j = 1, m.end()
        while depth and j < len(src):
            nxt_open = src.find("<blockquote>", j)
            nxt_close = src.find("</blockquote>", j)
            if nxt_close < 0:
                j = len(src)
                break
            if 0 <= nxt_open < nxt_close:
                depth += 1
                j = nxt_open + len("<blockquote>")
            else:
                depth -= 1
                j = nxt_close + len("</blockquote>")
        inner = transform_blockquotes(src[m.end():j - len("</blockquote>")])
        out.append(callout_or_quote(inner))
        pos = j
    return "".join(out)


def callout_or_quote(inner: str) -> str:
    body = inner.strip()
    kind = title = None
    m = re.match(r"<p>\s*\[!([A-Za-z]+)\][ \t]*(?:<br\s*/?>)?\s*", body)
    if m and m.group(1).lower() in CALLOUT_KINDS:
        kind, title = CALLOUT_KINDS[m.group(1).lower()]
        body = "<p>" + body[m.end():]
        body = re.sub(r"^<p>\s*</p>\s*", "", body)
    else:
        m = re.match(r"<p>\s*<(strong|b)>\s*([A-Za-z ]+?)\s*:?\s*</\1>\s*:?\s*(?:<br\s*/?>)?\s*", body)
        if m and m.group(2).strip().lower() in CALLOUT_KINDS:
            kind, title = CALLOUT_KINDS[m.group(2).strip().lower()]
            body = "<p>" + body[m.end():]
            body = re.sub(r"^<p>\s*</p>\s*", "", body)
    if not kind:
        return f"<blockquote>{inner}</blockquote>"
    icon = CALLOUT_ICONS.get(kind, "")
    return (
        f'<aside class="callout callout-{kind}" role="note">'
        f'<p class="callout-title">{icon}<span>{esc(title)}</span></p>\n{body}\n</aside>'
    )


@dataclass
class Rendered:
    html: str
    toc: list  # (level, id, text)
    images: set  # referenced image basenames
    first_paragraph: str


def postprocess(raw: str, slug_prefix: str = "", asset_meta: dict | None = None) -> Rendered:
    asset_meta = asset_meta or {}
    toc: list = []
    used_ids: dict[str, int] = {}

    def heading(m: re.Match) -> str:
        level = max(2, int(m.group(1)))
        attrs, inner = m.group(2) or "", m.group(3)
        text = strip_tags(inner).strip()
        idm = re.search(r'\bid="([^"]+)"', attrs)
        base = idm.group(1) if idm else slugify(text)
        hid = base
        if hid in used_ids:
            used_ids[base] += 1
            hid = f"{base}-{used_ids[base]}"
        used_ids[hid] = used_ids.get(hid, 0)
        if level in (2, 3):
            toc.append((level, hid, text))
        return (
            f'<h{level} id="{esc(hid)}"><a class="anchor" href="#{esc(hid)}" aria-label="Link to this section">#</a>'
            f"{inner}</h{level}>"
        )

    raw = re.sub(r"<!--[\s\S]*?-->\n?", "", raw)
    out = re.sub(r"<h([1-6])(\s[^>]*)?>(.*?)</h\1>", heading, raw, flags=re.S)
    out = transform_blockquotes(out)

    def codeblock(m: re.Match) -> str:
        lang = (m.group(1) or "").strip()
        code = html.unescape(m.group(2))
        label = LANG_LABELS.get(lang.lower(), lang.capitalize() if lang else "Code")
        return (
            f'<div class="codeblock"><div class="codeblock-bar"><span class="codeblock-lang">{esc(label)}</span>'
            f'<button type="button" class="copy-btn" data-copy>Copy</button></div>'
            f'<pre><code class="hl{" language-" + esc(lang) if lang else ""}">{highlight(code, lang)}</code></pre></div>'
        )

    out = re.sub(
        r'<pre><code(?:\s+class="(?:language-)?([\w+#.-]*)")?>(.*?)</code></pre>', codeblock, out, flags=re.S
    )
    out = re.sub(r"<table>", '<div class="table-wrap"><table>', out)
    out = re.sub(r"</table>", "</table></div>", out)

    images: set = set()

    def img(m: re.Match) -> str:
        tag = m.group(0)
        src = re.search(r'\bsrc="([^"]*)"', tag)
        if src:
            images.add(Path(html.unescape(src.group(1)).split("?")[0]).name)
        if "loading=" not in tag:
            tag = tag[:4] + ' loading="lazy" decoding="async"' + tag[4:]
        return tag

    out = re.sub(r"<img\b[^>]*>", img, out)

    def figure(m: re.Match) -> str:
        tag, cap_html = m.group(1), m.group(2)
        src = re.search(r'\bsrc="([^"]*)"', tag)
        src_url = html.unescape(src.group(1)) if src else ""
        meta = asset_meta.get(Path(src_url.split("?")[0]).name, {})
        alt = re.search(r'\balt="([^"]*)"', tag)
        if meta.get("alt") and not (alt and alt.group(1).strip()):
            new_alt = f'alt="{esc(meta["alt"])}"'
            tag = re.sub(r'\balt="[^"]*"', new_alt, tag) if alt else tag[:4] + " " + new_alt + tag[4:]
        if not cap_html and meta.get("caption"):
            cap_html = esc(meta["caption"])
        cap = f"<figcaption>{cap_html.strip()}</figcaption>" if cap_html and cap_html.strip() else ""
        if src_url and not re.match(r"^[a-z]+:", src_url, re.I):
            tag = f'<a href="{esc(src_url)}" class="zoom">{tag}</a>'
        return f'<figure class="figure">{tag}{cap}</figure>'

    # An image paragraph followed by a paragraph that is entirely emphasised text
    # is an image with its caption.
    out = re.sub(
        r"<p>\s*(<img\b[^>]*>)\s*</p>(?:\s*<p>\s*<em>((?:(?!</?p>).)*?)</em>\s*</p>)?", figure, out, flags=re.S
    )
    out = re.sub(r"<code>(O\([^<]{0,60}\))</code>", r'<code class="cx">\1</code>', out)
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)

    first = ""
    pm = re.search(r"<p>(.*?)</p>", out, re.S)
    if pm:
        first = re.sub(r"\s+", " ", strip_tags(pm.group(1))).strip()
    for href in re.findall(r'<a [^>]*href="([^"]+)"', out):
        name = Path(html.unescape(href).split("?")[0]).name
        if Path(name).suffix.lower() in IMAGE_EXTS:
            images.add(name)
    return Rendered(html=out, toc=toc, images=images, first_paragraph=first)


# --------------------------------------------------------------------------
# Page templates
# --------------------------------------------------------------------------

ICON_GITHUB = (
    '<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 '
    "3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23"
    "-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07"
    "-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2"
    "-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75"
    "-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8"
    '-8-8Z"/></svg>'
)
ICON_MEDIUM = (
    '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M13.54 12a6.8 '
    "6.8 0 0 1-6.77 6.82A6.8 6.8 0 0 1 0 12a6.8 6.8 0 0 1 6.77-6.82A6.8 6.8 0 0 1 13.54 12Zm7.42 0c0 3.54-1.51 "
    "6.42-3.38 6.42-1.87 0-3.39-2.88-3.39-6.42s1.52-6.42 3.39-6.42 3.38 2.88 3.38 6.42ZM24 12c0 3.17-.53 5.75-1.19 "
    '5.75-.66 0-1.19-2.58-1.19-5.75s.53-5.75 1.19-5.75C23.47 6.25 24 8.83 24 12Z"/></svg>'
)
ICON_LINKEDIN = (
    '<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M0 1.15C0 .52.52 '
    "0 1.18 0h13.64C15.48 0 16 .52 16 1.15v13.7c0 .63-.52 1.15-1.18 1.15H1.18C.52 16 0 15.48 0 14.85ZM4.85 13.4V6.17"
    "h-2.4v7.23ZM3.65 5.18c.84 0 1.36-.56 1.36-1.25-.02-.71-.52-1.25-1.35-1.25-.82 0-1.36.54-1.36 1.25 0 .7.52 1.25 1.33"
    " 1.25Zm2.53 8.22h2.4V9.36c0-.21.02-.43.08-.58.18-.43.57-.88 1.23-.88.87 0 1.22.66 1.22 1.64v3.86h2.4V9.26c0-2.22"
    '-1.18-3.25-2.76-3.25-1.27 0-1.84.7-2.16 1.19v.02h-.02l.02-.02V6.17h-2.4c.03.68 0 7.23 0 7.23Z"/></svg>'
)
ICON_SUN = (
    '<svg class="icon-sun" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><g fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2'
    'M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>'
    "</g></svg>"
)
ICON_MOON = (
    '<svg class="icon-moon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M21 12.8A9 9 0 1 1 '
    '11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>'
)
ICON_EXT = (
    '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" d="M9 2.5h4.5V7M13.5 2.5 7 9M11.5 9.5v3a1 1 '
    '0 0 1-1 1h-7a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1h3"/></svg>'
)
ICON_SEARCH = (
    '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" d="m14.5 14.5 3.5 3.5M16 9A7 7 0 1 1 2 9a7 7 0 0 1 14 0Z"/></svg>'
)
ICON_ARROW = (
    '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M3 8h10M9 4l4 4-4 4"/></svg>'
)
ICON_STAR = (
    '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linejoin="round" d="m12 3 2.78 5.63 6.22.9-4.5 4.39 1.06 6.19L12 17.2l-5.56 2.91 '
    '1.06-6.19L3 9.53l6.22-.9L12 3Z"/></svg>'
)
ICON_ARTICLE = (
    '<svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path fill="currentColor" d="M3 1.75C3 .78 '
    "3.78 0 4.75 0h6.5C12.22 0 13 .78 13 1.75v12.5c0 .97-.78 1.75-1.75 1.75h-6.5C3.78 16 3 15.22 3 14.25Zm2.5 2a.75"
    '.75 0 0 0 0 1.5h5a.75.75 0 0 0 0-1.5Zm0 3a.75.75 0 0 0 0 1.5h5a.75.75 0 0 0 0-1.5Zm0 3a.75.75 0 0 0 0 1.5h3a.75'
    '.75 0 0 0 0-1.5Z"/></svg>'
)

THEME_INIT = (
    "(function(){try{var t=localStorage.getItem('theme');if(t!=='light'&&t!=='dark'){t=window.matchMedia&&"
    "matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}document.documentElement.dataset.theme=t;"
    "}catch(e){}document.documentElement.classList.add('js');})();"
)


def page(*, title: str, description: str, root: str, body: str, body_class: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="light dark">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/site.css">
<script>{THEME_INIT}</script>
</head>
<body class="{body_class}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="{root}index.html">
      <span class="brand-mark" aria-hidden="true">{{ }}</span>
      <span class="brand-text"><span class="brand-title">Kotlin &amp; Python DSA</span><span class="brand-sub">LeetCode Top Interview 150</span></span>
    </a>
    <nav class="header-actions" aria-label="Site">
      <a class="icon-btn" href="{GITHUB_URL}" target="_blank" rel="noopener" aria-label="Source on GitHub" title="Source on GitHub">{ICON_GITHUB}<span class="icon-btn-label">GitHub</span></a>
      <a class="icon-btn" href="{MEDIUM_URL}" target="_blank" rel="noopener" aria-label="Articles on Medium" title="Articles on Medium">{ICON_MEDIUM}<span class="icon-btn-label">Medium</span></a>
      <a class="icon-btn" href="{LINKEDIN_URL}" target="_blank" rel="noopener" aria-label="LinkedIn profile" title="LinkedIn profile">{ICON_LINKEDIN}<span class="icon-btn-label">LinkedIn</span></a>
      <button class="icon-btn theme-toggle" type="button" aria-label="Toggle dark theme" title="Toggle theme">{ICON_SUN}{ICON_MOON}</button>
    </nav>
  </div>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="site-footer">
  <div class="container footer-inner">
    <p>{esc(SITE_TITLE)}</p>
    <p><a href="{GITHUB_URL}" target="_blank" rel="noopener">Source on GitHub</a> · <a href="{MEDIUM_URL}" target="_blank" rel="noopener">Medium</a> · <a href="{LINKEDIN_URL}" target="_blank" rel="noopener">LinkedIn</a> · Solutions in Kotlin &amp; Python</p>
  </div>
</footer>
<div class="lightbox" hidden role="dialog" aria-modal="true" aria-label="Image preview">
  <button type="button" class="lightbox-close" aria-label="Close preview">&times;</button>
  <img alt="">
</div>
<script src="{root}assets/site.js" defer></script>
</body>
</html>
"""


def diff_badge(d: str) -> str:
    return f'<span class="badge diff diff-{esc(d.lower())}">{esc(d)}</span>'


def article_badge(small: bool = False) -> str:
    return f'<span class="badge article-badge{" sm" if small else ""}">{ICON_ARTICLE}Article</span>'


def build_index(problems: list[Problem], intro: str) -> str:
    counts = {d: sum(1 for p in problems if p.difficulty == d) for d in ("Easy", "Medium", "Hard")}
    total = len(problems)
    articles = sum(1 for p in problems if p.has_article)

    def pct(n: int) -> str:
        return f"{(100 * n / total) if total else 0:.2f}%"

    stats = f"""
<section class="stats" aria-label="Summary">
  <div class="stat stat-total"><span class="stat-value">{total}</span><span class="stat-label">Total Solved</span></div>
  <div class="stat"><span class="stat-value t-easy">{counts['Easy']}</span><span class="stat-label">Easy</span></div>
  <div class="stat"><span class="stat-value t-medium">{counts['Medium']}</span><span class="stat-label">Medium</span></div>
  <div class="stat"><span class="stat-value t-hard">{counts['Hard']}</span><span class="stat-label">Hard</span></div>
  <div class="stat stat-langs-cell"><span class="stat-value stat-langs">Kotlin &amp; Python</span><span class="stat-label">Languages</span></div>
  <div class="stat stat-articles"><span class="stat-value">{articles}</span><span class="stat-label">Deep-Dive Articles</span></div>
  <div class="diff-bar" role="img" aria-label="{counts['Easy']} easy, {counts['Medium']} medium, {counts['Hard']} hard">
    <span class="seg seg-easy" style="width:{pct(counts['Easy'])}"></span><span class="seg seg-medium" style="width:{pct(counts['Medium'])}"></span><span class="seg seg-hard" style="width:{pct(counts['Hard'])}"></span>
  </div>
</section>"""

    rows = []
    for p in problems:
        href = f"problems/{p.slug}/"
        sol_links = []
        for lang, name, _ext in LANGS:
            if lang in p.sources:
                sol_links.append(f'<a class="lang-link lang-{lang}" href="{href}#code-{lang}">{name}</a>')
        badge = article_badge(small=True) if p.has_article else ""
        rows.append(
            f"""<tr class="prow{' has-article' if p.has_article else ''}" data-num="{p.number}" data-title="{esc(p.title.lower())}" data-diff="{esc(p.difficulty.lower())}" data-date="{esc(p.date)}" data-article="{'1' if p.has_article else '0'}">
  <td class="c-num" data-label="#">{p.number}</td>
  <td class="c-title"><a class="ptitle" href="{href}">{esc(p.title)}</a>{badge}</td>
  <td class="c-diff">{diff_badge(p.difficulty)}</td>
  <td class="c-date"><time datetime="{esc(p.date)}">{esc(p.date)}</time></td>
  <td class="c-sol">{' '.join(sol_links)}</td>
  <td class="c-go"><a class="go-btn" href="{href}" aria-label="Open {esc(p.title)}">View{ICON_ARROW}</a></td>
</tr>"""
        )

    def sort_th(key: str, label: str, cls: str) -> str:
        aria = ' aria-sort="ascending"' if key == "num" else ""
        return f'<th scope="col" class="{cls}"{aria}><button type="button" class="sort-btn" data-sort="{key}">{label}<span class="sort-ind" aria-hidden="true"></span></button></th>'

    body = f"""
<section class="hero">
  <div class="container">
    <p class="eyebrow">LeetCode · Top Interview 150</p>
    <h1>Kotlin &amp; Python DSA</h1>
    <p class="lede">{esc(intro)}</p>
  </div>
</section>
<div class="container">
{stats}
<section class="problems" aria-labelledby="problems-heading">
  <div class="section-head">
    <h2 id="problems-heading">Problems</h2>
    <p class="result-count" aria-live="polite"><span id="result-count">{total}</span> of {total} shown</p>
  </div>
  <div class="toolbar">
    <label class="search">
      {ICON_SEARCH}
      <span class="visually-hidden">Search problems by number or title</span>
      <input id="search" type="search" placeholder="Search by number or title" autocomplete="off" spellcheck="false">
      <kbd class="kbd-hint" aria-hidden="true">/</kbd>
    </label>
    <div class="pills" role="group" aria-label="Filter by difficulty">
      <button type="button" class="pill is-active" data-diff="all" aria-pressed="true">All</button>
      <button type="button" class="pill pill-easy" data-diff="easy" aria-pressed="false">Easy</button>
      <button type="button" class="pill pill-medium" data-diff="medium" aria-pressed="false">Medium</button>
      <button type="button" class="pill pill-hard" data-diff="hard" aria-pressed="false">Hard</button>
    </div>
    <label class="toggle">
      <input id="article-only" type="checkbox">
      <span class="toggle-track" aria-hidden="true"><span class="toggle-thumb"></span></span>
      <span>Has deep-dive article</span>
    </label>
  </div>
  <div class="table-card">
    <table class="ptable" id="ptable">
      <thead>
        <tr>
          {sort_th('num', '#', 'c-num')}
          {sort_th('title', 'Problem', 'c-title')}
          {sort_th('diff', 'Difficulty', 'c-diff')}
          {sort_th('date', 'Solved', 'c-date')}
          <th scope="col" class="c-sol">Solutions</th>
          <th scope="col" class="c-go"><span class="visually-hidden">Open</span></th>
        </tr>
      </thead>
      <tbody>
{chr(10).join(rows)}
      </tbody>
    </table>
    <p class="empty-state" id="empty-state" hidden>No problems match the current filters.</p>
  </div>
</section>
</div>
"""
    desc = f"{total} LeetCode Top Interview 150 problems solved in Kotlin and Python, with approach notes, complexity and runtime stats."
    return page(title=SITE_TITLE, description=desc, root="", body=body, body_class="page-index")


def stat_cards(p: Problem) -> str:
    cards = []
    for lang, name, _ext in LANGS:
        s = p.stats.get(lang)
        if s:
            result = s["result"].strip()
            ok = result.lower() == "accepted"
            cards.append(
                f"""<div class="lang-stat">
  <div class="lang-stat-head"><span class="lang-dot lang-{lang}" aria-hidden="true"></span>{name}<span class="result{' ok' if ok else ''}">{esc(result)}</span></div>
  <dl><div><dt>Runtime</dt><dd>{esc(s['runtime'] or '—')}</dd></div><div><dt>Memory</dt><dd>{esc(s['memory'] or '—')}</dd></div></dl>
</div>"""
            )
        elif lang in p.sources:
            cards.append(
                f"""<div class="lang-stat">
  <div class="lang-stat-head"><span class="lang-dot lang-{lang}" aria-hidden="true"></span>{name}</div>
  <dl><div><dt>Runtime</dt><dd>—</dd></div><div><dt>Memory</dt><dd>—</dd></div></dl>
</div>"""
            )
    if not cards:
        return ""
    return f'<section class="lang-stats" aria-label="Submission stats">{"".join(cards)}</section>'


def complexity_html(text: str) -> str:
    parts = complexity_parts(text)
    if not parts:
        return f'<p class="complexity-raw">{esc(text)}</p>' if text else ""
    items = []
    for label, bigo, detail in parts:
        val = f'<code class="cx">{esc(bigo)}</code>' if bigo else ""
        det = f'<span class="cx-detail">{esc(detail)}</span>' if detail else ""
        items.append(f'<li><span class="cx-label">{label}</span>{val}{det}</li>')
    return f'<ul class="complexity">{"".join(items)}</ul>'


def notes_section(p: Problem) -> str:
    notes = [(lang, name, p.notes[lang]) for lang, name, _ in LANGS if lang in p.notes]
    notes = [(l, n, x) for l, n, x in notes if x.approach or x.complexity]
    if not notes:
        return ""
    unique = {(x.approach, x.complexity) for _, _, x in notes}
    blocks = []
    if len(unique) == 1:
        x = notes[0][2]
        if x.approach:
            blocks.append(f"<p>{esc(x.approach)}</p>")
        if x.complexity:
            blocks.append(f'<h3 id="complexity">Complexity</h3>{complexity_html(x.complexity)}')
    else:
        for lang, name, x in notes:
            blocks.append(f'<h3 id="notes-{lang}">{name}</h3>')
            if x.approach:
                blocks.append(f"<p>{esc(x.approach)}</p>")
            if x.complexity:
                blocks.append(complexity_html(x.complexity))
    return f"""<section class="prose notes" aria-labelledby="approach">
<h2 id="approach">Approach</h2>
{''.join(blocks)}
<p class="notes-src">From the header notes in the solution files.</p>
</section>"""


def code_section(p: Problem) -> str:
    langs = [(lang, name) for lang, name, _ in LANGS if lang in p.sources]
    if not langs:
        return ""
    tabs, panels = [], []
    for k, (lang, name) in enumerate(langs):
        selected = k == 0
        filename = Path(p.solutions[lang]).name
        tabs.append(
            f'<button type="button" role="tab" class="tab" id="tab-{lang}" aria-controls="code-{lang}" '
            f'aria-selected="{"true" if selected else "false"}" tabindex="{"0" if selected else "-1"}">'
            f'<span class="lang-dot lang-{lang}" aria-hidden="true"></span>{name}</button>'
        )
        panels.append(
            f"""<div class="tabpanel" role="tabpanel" id="code-{lang}" aria-labelledby="tab-{lang}"{'' if selected else ' data-inactive'}>
  <div class="codeblock code-file"><div class="codeblock-bar"><span class="codeblock-lang">{esc(filename)}</span>
  <span class="bar-actions"><a class="raw-link" href="{GITHUB_URL}/blob/main/{esc(p.solutions[lang])}" target="_blank" rel="noopener">GitHub{ICON_EXT}</a><button type="button" class="copy-btn" data-copy>Copy</button></span></div>
  <pre><code class="hl numbered language-{lang}">{highlight(p.sources[lang], lang)}</code></pre></div>
</div>"""
        )
    return f"""<section class="code-section" id="code" aria-labelledby="code-heading">
  <h2 id="code-heading"><a class="anchor" href="#code" aria-label="Link to this section">#</a>Solutions</h2>
  <div class="tabs" role="tablist" aria-label="Solution language">{''.join(tabs)}</div>
  {''.join(panels)}
</section>"""


def star_cta() -> str:
    """Closing note on every problem page inviting readers to star the repository."""
    return f"""<aside class="star-cta" aria-label="Support this project">
  <span class="star-cta-icon">{ICON_STAR}</span>
  <p class="star-cta-text"><strong>Found this solution helpful?</strong> A star on GitHub is appreciated.</p>
  <a class="btn star-cta-btn" href="{GITHUB_URL}" target="_blank" rel="noopener">{ICON_GITHUB}Star on GitHub</a>
</aside>"""


def build_problem(p: Problem, prev: Problem | None, nxt: Problem | None) -> str:
    root = "../../"
    art = p.article
    rendered = None
    if art is not None:
        rendered = postprocess(render_markdown(art.body), asset_meta=art.asset_meta)

    label = ""
    if p.has_article:
        label = article_badge()
    elif art is not None:
        label = '<span class="badge notes-badge">Solution notes</span>'

    lc_link = (
        f'<a class="btn btn-primary" href="{esc(p.url)}" target="_blank" rel="noopener">Open on LeetCode{ICON_EXT}</a>'
        if p.url
        else ""
    )
    header = f"""<nav class="breadcrumb" aria-label="Breadcrumb"><ol><li><a href="{root}index.html">Problems</a></li><li aria-current="page">{p.number}. {esc(p.title)}</li></ol></nav>
<header class="problem-head">
  <p class="problem-num">#{p.number}</p>
  <h1>{esc(p.title)}</h1>
  <div class="problem-meta">
    {diff_badge(p.difficulty)}{label}
    <span class="meta-item">Solved <time datetime="{esc(p.date)}">{esc(p.date)}</time></span>
  </div>
  <div class="problem-actions">{lc_link}<a class="btn" href="#code">Jump to code</a></div>
</header>
{stat_cards(p)}"""

    cover_html = gallery_html = ""
    toc_html = ""
    main_html = ""
    if art is not None and rendered is not None:
        assets = list(art.assets)
        ameta = art.asset_meta
        cover_name = next((a for a in assets if ameta.get(a, {}).get("role") == "cover"), "")
        if not cover_name:
            cover_name = next((a for a in assets if is_cover_name(a) and "role" not in ameta.get(a, {})), "")
        if cover_name and cover_name not in rendered.images:
            cm = ameta.get(cover_name, {})
            cover_html = asset_figure(
                art, cover_name, cm.get("alt") or f"{p.title} cover image", cm.get("caption", ""), "cover", lazy=False
            )
        else:
            cover_name = ""
        extra = [a for a in assets if a not in rendered.images and a != cover_name]
        gallery = []
        body_html = rendered.html
        for a in extra:
            am = ameta.get(a, {})
            role = am.get("role") or ("inline" if a.lower().endswith(".gif") else "gallery")
            if role == "cover":
                role = "gallery"
            placement = am.get("placement", "")
            if role == "gallery" or placement == "gallery":
                gallery.append(a)
                continue
            fig = asset_figure(art, a, am.get("alt", "") or f"{p.title} illustration", am.get("caption", ""), "figure figure-wide")
            body_html = place_figure(body_html, fig, placement or "after-walkthrough", am.get("fallback", ""))
        rendered.html = body_html
        if gallery:
            items = "".join(
                asset_figure(
                    art, a, ameta.get(a, {}).get("alt", "") or f"{p.title} illustration", ameta.get(a, {}).get("caption", ""), ""
                )
                for a in gallery
            )
            gallery_html = f'<section class="gallery-section" aria-labelledby="gallery"><h2 id="gallery">Visuals</h2><div class="gallery">{items}</div></section>'
        kind = "article" if p.has_article else "notes"
        main_html = f'<article class="prose {kind}-body">\n{rendered.html}\n</article>'
        toc_items = list(rendered.toc)
        if gallery_html:
            toc_items.append((2, "gallery", "Visuals"))
        toc_items.append((2, "code", "Solutions"))
        if p.has_article and len(toc_items) >= 3:
            links = "".join(
                f'<li class="toc-l{lvl}"><a href="#{esc(hid)}">{esc(text)}</a></li>' for lvl, hid, text in toc_items
            )
            toc_html = f'<nav class="toc" aria-label="On this page"><p class="toc-title">On this page</p><ol>{links}</ol></nav>'
    else:
        main_html = notes_section(p)

    def nav_link(q: Problem | None, rel: str) -> str:
        if q is None:
            return f'<span class="pn-link pn-{rel} is-empty"></span>'
        label = "Previous" if rel == "prev" else "Next"
        return (
            f'<a class="pn-link pn-{rel}" href="{root}problems/{q.slug}/" rel="{rel}"><span class="pn-label">{label}</span>'
            f'<span class="pn-title">{q.number}. {esc(q.title)}</span></a>'
        )

    body = f"""
<div class="container problem-layout{' with-toc' if toc_html else ''}">
  <div class="problem-main">
{header}
{cover_html}
{main_html}
{gallery_html}
{code_section(p)}
{star_cta()}
<nav class="prev-next" aria-label="Problem navigation">{nav_link(prev, 'prev')}{nav_link(nxt, 'next')}</nav>
  </div>
  {('<aside class="toc-wrap">' + toc_html + '</aside>') if toc_html else ''}
</div>
"""
    if art is not None and art.meta.get("description"):
        desc = art.meta["description"]
    elif p.has_article and rendered and rendered.first_paragraph:
        desc = rendered.first_paragraph
    else:
        notes = p.notes.get("kotlin") or p.notes.get("python") or Notes()
        desc = f"LeetCode {p.number}. {p.title} ({p.difficulty}) solved in Kotlin and Python."
        if notes.approach:
            desc += " " + notes.approach
    if len(desc) > 300:
        desc = desc[:297].rsplit(" ", 1)[0] + "..."
    title = f"{p.number}. {p.title} · {SITE_SHORT}"
    return page(title=title, description=desc, root=root, body=body, body_class="page-problem")


# "cover" anywhere in the stem unless it is part of a longer word (lc80-cover, cover-art, but not discovery);
# hero/banner/header only as a prefix.
COVER_NAME_RE = re.compile(r"(?<![a-z])cover|cover(?![a-z])|^(hero|banner|header)([-_.]|$)", re.I)
WALKTHROUGH_RE = [
    re.compile(r"walk\s*-?\s*through|step[- ]by[- ]step|dry[- ]run|\btrace\b", re.I),
    re.compile(r"\bexample\b|\billustrat", re.I),
]


def is_cover_name(filename: str) -> bool:
    return bool(COVER_NAME_RE.search(Path(filename).stem))


def asset_figure(art: Article, name: str, alt: str, caption: str, cls: str, lazy: bool = True) -> str:
    size = image_size(art.asset_dir / name) if art.asset_dir else None
    dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
    loading = ' loading="lazy" decoding="async"' if lazy else ' decoding="async" fetchpriority="high"'
    cap = f"<figcaption>{esc(caption)}</figcaption>" if caption else ""
    cls_attr = f' class="{cls}"' if cls else ""
    return (
        f'<figure{cls_attr}><a href="assets/{esc(name)}" class="zoom"><img src="assets/{esc(name)}" '
        f'alt="{esc(alt)}"{dims}{loading}></a>{cap}</figure>'
    )


def place_figure(body: str, fig: str, placement: str, fallback: str = "") -> str:
    """Insert a figure into rendered article HTML.

    placement: "after-walkthrough" (end of the walkthrough section), "after-section:<heading text or id>",
    "after-image:<file name>", "end". Falls back to `fallback`, then to just after the last inline figure,
    then to the end of the article.
    """

    def section_end(match_heading) -> int | None:
        h2s = list(re.finditer(r'<h2 id="([^"]*)"[^>]*>(.*?)</h2>', body, re.S))
        for k, m in enumerate(h2s):
            if match_heading(m.group(1), strip_tags(m.group(2)).lstrip("#").strip()):
                return h2s[k + 1].start() if k + 1 < len(h2s) else len(body)
        return None

    def position(spec: str) -> int | None:
        kind, _, arg = spec.partition(":")
        kind, arg = kind.strip().lower(), arg.strip()
        if kind == "after-walkthrough":
            for rx in WALKTHROUGH_RE:
                pos = section_end(lambda hid, text, rx=rx: bool(rx.search(text)))
                if pos is not None:
                    return pos
            return None
        if kind == "after-section" and arg:
            key = arg.lower()
            return section_end(lambda hid, text: hid == key or text.lower() == key)
        if kind == "after-image" and arg:
            m = re.search(r'src="assets/' + re.escape(Path(arg).name) + r'"', body)
            if m:
                close = body.find("</figure>", m.end())
                return close + len("</figure>") if close != -1 else None
            return None
        if kind == "end":
            return len(body)
        return None

    pos = position(placement)
    if pos is None and fallback:
        pos = position(fallback)
    if pos is None:
        last = body.rfind('<figure class="figure">')
        if last != -1:
            pos = body.find("</figure>", last) + len("</figure>")
    if pos is None:
        pos = len(body)
    return body[:pos].rstrip() + "\n" + fig + "\n" + body[pos:]


def readme_intro() -> str:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    paras = [p.strip() for p in re.split(r"\n\s*\n", text)]
    for para in paras:
        if para and not para.startswith(("#", "|", "Scoring")):
            return " ".join(para.split())
    return "Daily LeetCode practice in Kotlin and Python."


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def write(path: Path, content: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8", newline="\n")


def clean_docs() -> None:
    if DOCS_DIR.resolve().parent != ROOT.resolve() or DOCS_DIR.name != "docs":
        raise BuildError(f"refusing to clean unexpected output directory {DOCS_DIR}")
    if DOCS_DIR.exists():
        shutil.rmtree(DOCS_DIR)
    DOCS_DIR.mkdir()


def build() -> dict:
    problems = parse_readme()
    load_sources(problems)
    stats = parse_log()
    for p in problems:
        p.stats = stats.get(p.number, {})
    created = ensure_placeholders(problems)
    load_articles(problems)

    for name in ("site.css", "site.js", "favicon.svg"):
        if not (STATIC_DIR / name).is_file():
            raise BuildError(f"missing static file site/static/{name}")

    clean_docs()
    pages = 0
    copied = 0
    (DOCS_DIR / "assets").mkdir(parents=True, exist_ok=True)
    for name in ("site.css", "site.js", "favicon.svg"):
        shutil.copyfile(STATIC_DIR / name, DOCS_DIR / "assets" / name)
    write(DOCS_DIR / ".nojekyll", "")
    write(DOCS_DIR / "index.html", build_index(problems, readme_intro()))
    pages += 1
    for k, p in enumerate(problems):
        prev = problems[k - 1] if k > 0 else None
        nxt = problems[k + 1] if k + 1 < len(problems) else None
        out_dir = DOCS_DIR / "problems" / p.slug
        write(out_dir / "index.html", build_problem(p, prev, nxt))
        pages += 1
        if p.article:
            for a in p.article.assets:
                dst = out_dir / "assets" / a
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(CONTENT_DIR / p.slug / "assets" / a, dst)
                copied += 1
    write(
        DOCS_DIR / "problems.json",
        json.dumps(
            [
                {
                    "number": p.number,
                    "title": p.title,
                    "difficulty": p.difficulty,
                    "date": p.date,
                    "slug": p.slug,
                    "article": p.has_article,
                }
                for p in problems
            ],
            indent=2,
        )
        + "\n",
    )
    return {
        "problems": len(problems),
        "articles": sum(1 for p in problems if p.has_article),
        "placeholders": sum(1 for p in problems if p.article and p.article.placeholder),
        "created_placeholders": created,
        "pages": pages,
        "assets": copied,
    }


def main() -> int:
    try:
        summary = build()
    except BuildError as e:
        print(f"build failed: {e}", file=sys.stderr)
        return 1
    for slug in summary["created_placeholders"]:
        print(f"created placeholder article: site/content/{slug}/article.md")
    print(
        f"Built site in {DOCS_DIR.relative_to(ROOT)}/: {summary['problems']} problems, "
        f"{summary['articles']} deep-dive articles ({summary['placeholders']} placeholder notes), "
        f"{summary['pages']} pages written, {summary['assets']} article assets copied."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
