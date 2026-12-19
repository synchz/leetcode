#!/usr/bin/env python3
"""Import a solution article package into site/content/<num-slug>/.

Usage:
    python3 site/import_package.py <num-slug> <package-dir> [--no-build] [--dry-run]

The package directory holds a raw exported markdown file plus image/GIF assets
(possibly in subfolders). The clean technical article is extracted, auxiliary
sections (social teasers, placement guide, validation notes, asset lists,
metadata, ...) are split out into extras/, image references are rewritten to
assets/<filename>, the assets are copied, and the site is rebuilt. When the
package has an asset placement guide (a markdown file named like
*asset-placement*.md), per-asset roles, alt text and captions are read from it
and written to assets.json next to article.md.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent
ROOT = SITE_DIR.parent
CONTENT_DIR = SITE_DIR / "content"
IMAGE_EXTS = {".png", ".gif", ".webp", ".svg", ".jpg", ".jpeg"}
MD_EXTS = {".md", ".markdown", ".mdown"}

# (extras file stem, heading pattern). Matched case-insensitively against the
# heading text after numbering/punctuation has been stripped.
EXTRA_SECTIONS = [
    ("linkedin-teaser", r"linked\s*-?\s*in"),
    ("feed-teaser", r"\bfeed\b|\bteaser\b|\bsocial\b|\btweet\b|\bthread\b|\bx post\b"),
    ("placement-guide", r"\bplacement\b"),
    ("validation-notes", r"\bvalidation\b|\bverification\b|\bfact[- ]?check|\bqa\b|\breview notes\b"),
    ("asset-list", r"^(image|images|asset|assets|media|visuals?|gif|gifs|figure|figures)\b.*\b(list|manifest|inventory|index|credits|notes|prompts?)\b"
                   r"|^(image|asset|media|visual|gif)s?$|\bimage prompts?\b|\balt[- ]text\b"),
    ("metadata", r"^metadata\b|\bmeta ?data\b|\bfront ?matter\b|\bseo\b|\bpackage info\b"),
    ("publishing-notes", r"\bpublish(ing)?\b|\bchecklist\b|\bchangelog\b|\bdistribution\b|\bcaption\b"),
]
ARTICLE_HEADING = re.compile(r"^(full |main |technical |solution |clean )*(article|blog post|write-?up|deep[- ]dive)\b", re.I)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


class ImportError_(Exception):
    pass


@dataclass
class Section:
    level: int  # 0 for preamble
    title: str
    start: int  # index of heading line
    end: int  # exclusive


def clean_heading(text: str) -> str:
    t = re.sub(r"<[^>]+>", "", text)
    t = re.sub(r"[*_`]", "", t)
    t = re.sub(r"^\s*(?:part|section|step)?\s*[\dIVXivx]+[.):\-]?\s+", "", t)
    t = re.sub(r"^[^\w]+", "", t)
    return t.strip().rstrip(":").strip()


def classify(title: str) -> str | None:
    t = clean_heading(title).lower()
    for name, pat in EXTRA_SECTIONS:
        if re.search(pat, t):
            return name
    return None


def parse_front_matter(text: str) -> tuple[list[str], str]:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                return lines[1:i], "\n".join(lines[i + 1:])
    return [], text


def fm_value(fm: list[str], key: str) -> str:
    for line in fm:
        m = re.match(rf"^{key}\s*:\s*(.*?)\s*$", line, re.I)
        if m:
            v = m.group(1)
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            return v
    return ""


def headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """(line index, level, text) for ATX headings outside fenced code."""
    out = []
    fence = None
    for i, line in enumerate(lines):
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)
            if fence is None:
                fence = marker[0] * len(marker)
            elif line.strip().startswith(fence) and set(line.strip()) <= {fence[0]}:
                fence = None
            continue
        if fence:
            continue
        h = HEADING_RE.match(line)
        if h:
            out.append((i, len(h.group(1)), h.group(2)))
    return out


def section_end(hs: list[tuple[int, int, str]], k: int, n: int) -> int:
    level = hs[k][1]
    for j in range(k + 1, len(hs)):
        if hs[j][1] <= level:
            return hs[j][0]
    return n


def split_package(text: str) -> tuple[str, dict[str, list[str]]]:
    """Return (article markdown, extras name -> chunks)."""
    lines = text.splitlines()
    hs = headings(lines)
    extras: dict[str, list[str]] = {}

    # 1. An explicit "Article" section wins: keep only its body.
    for k, (idx, level, title) in enumerate(hs):
        if ARTICLE_HEADING.match(clean_heading(title)):
            end = section_end(hs, k, len(lines))
            body = lines[idx + 1:end]
            rest = lines[:idx] + lines[end:]
            # everything outside the article is auxiliary
            for name, chunk in split_extras(rest).items():
                extras.setdefault(name, []).extend(chunk)
            inner_article, inner_extras = remove_extras(body)
            for name, chunk in inner_extras.items():
                extras.setdefault(name, []).extend(chunk)
            return promote(inner_article), extras

    # 2. Otherwise remove auxiliary sections from the whole document.
    article_lines, found = remove_extras(lines)
    for name, chunk in found.items():
        extras.setdefault(name, []).extend(chunk)
    return "\n".join(article_lines), extras


def remove_extras(lines: list[str]) -> tuple[list[str], dict[str, list[str]]]:
    hs = headings(lines)
    drop = [False] * len(lines)
    found: dict[str, list[str]] = {}
    for k, (idx, level, title) in enumerate(hs):
        if drop[idx]:
            continue
        name = classify(title)
        if not name:
            continue
        end = section_end(hs, k, len(lines))
        found.setdefault(name, []).append("\n".join(lines[idx:end]).strip())
        for j in range(idx, end):
            drop[j] = True
    return [ln for ln, d in zip(lines, drop) if not d], found


def split_extras(lines: list[str]) -> dict[str, list[str]]:
    """Classify the material outside the article section; leftovers go to "other"."""
    remaining, found = remove_extras(lines)
    leftover = "\n".join(remaining).strip()
    if leftover:
        found.setdefault("other", []).append(leftover)
    return found


def promote(lines: list[str]) -> str:
    """Shift headings so the shallowest heading inside the article becomes level 2."""
    hs = headings(lines)
    if not hs:
        return "\n".join(lines)
    shift = min(level for _, level, _ in hs) - 2
    if shift <= 0:
        return "\n".join(lines)
    out = list(lines)
    for idx, level, title in hs:
        out[idx] = "#" * (level - shift) + " " + title
    return "\n".join(out)


def strip_leading_h1(text: str) -> tuple[str, str]:
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        m = re.match(r"^#\s+(.*?)\s*#*\s*$", line)
        if m:
            return "\n".join(lines[i + 1:]), m.group(1).strip()
        break
    return text, ""


def collect_assets(pkg: Path) -> dict[str, Path]:
    assets: dict[str, Path] = {}
    for f in sorted(pkg.rglob("*")):
        if not f.is_file() or f.suffix.lower() not in IMAGE_EXTS or is_license_file(f):
            continue
        if any(part.startswith(".") for part in f.relative_to(pkg).parts):
            continue
        name = re.sub(r"[^\w.\-]+", "-", f.name)
        if name in assets:
            if assets[name].read_bytes() == f.read_bytes():
                continue
            stem, suffix = Path(name).stem, Path(name).suffix
            k = 2
            while f"{stem}-{k}{suffix}" in assets:
                k += 1
            name = f"{stem}-{k}{suffix}"
        assets[name] = f
    return assets


def rewrite_images(text: str, assets: dict[str, Path], warnings: list[str]) -> str:
    by_lower = {}
    by_orig = {}
    for name, path in assets.items():
        by_lower.setdefault(name.lower(), name)
        by_orig.setdefault(path.name, name)
        by_orig.setdefault(path.name.lower(), name)

    def resolve(ref: str) -> str | None:
        ref = ref.strip().strip("<>").split("#")[0].split("?")[0]
        if re.match(r"^[a-z]+://", ref, re.I) or ref.startswith("data:"):
            return None
        base = Path(ref.replace("\\", "/")).name
        from urllib.parse import unquote

        for cand in (base, unquote(base)):
            if cand in assets:
                return cand
            if cand in by_orig:
                return by_orig[cand]
            if cand.lower() in by_lower:
                return by_lower[cand.lower()]
            if cand.lower() in by_orig:
                return by_orig[cand.lower()]
        return None

    def alt_from(name: str) -> str:
        stem = re.sub(r"^\d+[-_]", "", Path(name).stem)
        return re.sub(r"[-_]+", " ", stem).strip().capitalize()

    out_lines = []
    fence = None
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if m:
            if fence is None:
                fence = m.group(1)[0] * len(m.group(1))
            elif line.strip().startswith(fence) and set(line.strip()) <= {fence[0]}:
                fence = None
            out_lines.append(line)
            continue
        if fence:
            out_lines.append(line)
            continue

        # Obsidian-style embeds: ![[file.png|alt]]
        def wiki(mm: re.Match) -> str:
            target, _, alt = mm.group(1).partition("|")
            name = resolve(target)
            if not name:
                warnings.append(f"image not found in package: {target}")
                return mm.group(0)
            return f"![{alt or alt_from(name)}](assets/{name})"

        line = re.sub(r"!\[\[([^\]]+)\]\]", wiki, line)

        # Markdown images and links: ![alt](src "title") / [text](file.png)
        def md(mm: re.Match) -> str:
            bang, label, src, rest = mm.group(1), mm.group(2), mm.group(3), mm.group(4) or ""
            is_image_ref = bang or Path(src.split("?")[0]).suffix.lower() in IMAGE_EXTS
            if not is_image_ref:
                return mm.group(0)
            name = resolve(src)
            if not name:
                if not re.match(r"^[a-z]+://", src, re.I):
                    warnings.append(f"image not found in package: {src}")
                return mm.group(0)
            return f"{bang}[{label}](assets/{name}{rest})"

        line = re.sub(r"(!?)\[([^\]]*)\]\(\s*(<[^>]+>|[^)\s]+)((?:\s+\"[^\"]*\")?)\s*\)", md, line)

        # HTML <img src="...">
        def img(mm: re.Match) -> str:
            name = resolve(mm.group(2))
            if not name:
                if not re.match(r"^[a-z]+://", mm.group(2), re.I):
                    warnings.append(f"image not found in package: {mm.group(2)}")
                return mm.group(0)
            return f"{mm.group(1)}assets/{name}{mm.group(3)}"

        line = re.sub(r"(<img\b[^>]*?\bsrc=[\"'])([^\"']+)([\"'])", img, line, flags=re.I)

        # A bare filename on its own line (optionally labelled or in backticks)
        bm = re.match(
            r"^\s*(?:[-*]\s+)?(?:(?:image|img|gif|figure|fig|visual|diagram|animation)\s*\d*\s*[:\-–—]\s*)?"
            r"`?([^\s`()\[\]]+\.(?:png|gif|webp|svg|jpe?g))`?\s*$",
            line,
            re.I,
        )
        if bm:
            name = resolve(bm.group(1))
            if name:
                line = f"![{alt_from(name)}](assets/{name})"
        out_lines.append(line)
    return "\n".join(out_lines)


def tidy(text: str) -> str:
    lines = text.splitlines()
    # drop leading/trailing horizontal rules and blank lines
    def junk(s: str) -> bool:
        return not s.strip() or bool(re.match(r"^\s*([-*_])(\s*\1){2,}\s*$", s))

    while lines and junk(lines[0]):
        lines.pop(0)
    while lines and junk(lines[-1]):
        lines.pop()
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text + "\n"


def yaml_quote(s: str) -> str:
    if re.search(r"[:#\"'\[\]{}]|^\s|\s$", s):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s


# Companion files that ship next to the article in a package. They are never
# chosen as the article source and never copied into the site.
AUX_NAME_RE = re.compile(
    r"placement|validation|verification|teaser|checklist|readme|changelog|asset[-_ ]?list|manifest|caption|notes?$",
    re.I,
)
PLACEMENT_NAME_RE = re.compile(r"placement|asset", re.I)
# License texts (CODE-LICENSE.txt, PAGES-LC-0274-source-license.txt, LICENSE.md, ...) are never
# article, guide or asset input, whatever their extension.
LICENSE_NAME_RE = re.compile(r"licen[cs]e|^copying$", re.I)


def is_license_file(f: Path) -> bool:
    return bool(LICENSE_NAME_RE.search(f.stem)) or bool(LICENSE_NAME_RE.search(f.name))


def markdown_files(pkg: Path) -> list[Path]:
    return [
        f
        for f in sorted(pkg.rglob("*"))
        if f.is_file()
        and f.suffix.lower() in MD_EXTS
        and not is_license_file(f)
        and not any(part.startswith(".") for part in f.relative_to(pkg).parts)
    ]


def license_files(pkg: Path) -> list[Path]:
    return [
        f
        for f in sorted(pkg.rglob("*"))
        if f.is_file() and is_license_file(f) and not any(part.startswith(".") for part in f.relative_to(pkg).parts)
    ]


def is_aux_markdown(f: Path) -> bool:
    return bool(AUX_NAME_RE.search(f.stem))


def pick_markdown(pkg: Path) -> Path:
    files = markdown_files(pkg)
    if not files:
        raise ImportError_(f"no markdown file found in {pkg}")
    primary = [f for f in files if not is_aux_markdown(f)]
    candidates = primary or files

    def score(f: Path) -> tuple:
        text = f.read_text(encoding="utf-8", errors="replace")
        named_article = bool(re.search(r"article|post|write-?up|deep[-_ ]?dive|solution", f.stem, re.I))
        has_article = bool(re.search(r"^#{1,3}\s.*\b(article|approach|solution|complexity)\b", text, re.I | re.M))
        return (named_article, has_article, len(text.encode("utf-8")), f.name)

    return max(candidates, key=score)


def find_placement_guide(pkg: Path, article_md: Path) -> Path | None:
    files = [f for f in markdown_files(pkg) if f != article_md]
    for pattern in (re.compile(r"placement", re.I), PLACEMENT_NAME_RE):
        for f in files:
            if pattern.search(f.stem):
                return f
    return None


IMAGE_NAME = r"[^\s`*()\[\]|\"'“”‘’<>]+\.(?:png|gif|webp|svg|jpe?g)"

QUOTE_PAIRS = {'"': '"', "'": "'", "“": "”", "‘": "’", "`": "`", "«": "»"}
FIELD_LINE_RE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?(.*)$")
FALLBACK_KIND_RE = re.compile(r"fallback|static|replacement|alternative|trace", re.I)
COVER_KIND_RE = re.compile(r"\b(cover|hero|banner)\b", re.I)
ANIMATED_KIND_RE = re.compile(r"animat|motion", re.I)
INLINE_KIND_RE = re.compile(r"inline|flow|diagram|walkthrough|figure", re.I)


def clean_value(value: str) -> str:
    """Strip markdown emphasis, surrounding quotes/backticks and trailing line-break spaces."""
    v = value.strip()
    v = re.sub(r"^(?:\*\*|__)\s*|\s*(?:\*\*|__)$", "", v).strip()
    for _ in range(2):
        if len(v) >= 2 and v[0] in QUOTE_PAIRS:
            close = QUOTE_PAIRS[v[0]]
            inner = v[1:-1]
            if v[-1] == close and close not in inner and (close == v[0] or v[0] not in inner):
                v = inner.strip()
                continue
        break
    return v


def parse_field(line: str) -> tuple[str, str] | None:
    """Parse a 'Label: value' line (bullet, numbered or plain; label may be bold).

    Returns (normalised label, cleaned value). Parentheticals and ', if ...' clauses are
    dropped from the label: 'Caption, if the destination supports one' -> 'caption'.
    """
    m = FIELD_LINE_RE.match(line)
    body = m.group(1) if m else line
    if ":" not in body:
        return None
    raw_label, _, value = body.partition(":")
    label = re.sub(r"[*_`]", "", raw_label).strip()
    if not label or len(label) > 80 or not re.match(r"^[A-Za-z][A-Za-z0-9 ,'’()/\-]*$", label):
        return None
    label = re.sub(r"\([^)]*\)", " ", label)
    label = label.split(",")[0]
    label = re.sub(r"\s+", " ", label).strip().lower()
    value = clean_value(value)
    if not label or not value:
        return None
    return label, value


def field_kind(label: str) -> tuple[str, str] | None:
    """Map a normalised label to (scope, key); scope is 'self' or 'fallback'."""
    scope = "self"
    lab = re.sub(r"^(?:exact|replacement)\s+", "", label)
    lab = re.sub(r"^(?:exact|replacement)\s+", "", lab)
    if re.match(r"^(?:static\s+)?(?:alternative|fallback)(?:\s+(?:file\s*name|file|image|asset))?$", lab) or re.match(
        r"^static (?:file\s*name|file|image)$", lab
    ):
        return "fallback", "file"
    if lab.startswith("fallback "):
        scope, lab = "fallback", lab[len("fallback "):]
    if re.match(r"^(?:[a-z]+\s+)?(?:file\s*name|file)$", lab):
        return scope, "file"
    if lab in ("alt text", "alt", "alt-text", "alternative text", "image alt text"):
        return scope, "alt"
    if lab in ("caption", "figure caption", "image caption"):
        return scope, "caption"
    return None


@dataclass
class AssetDesc:
    name: str
    kind: str
    order: int
    source: str  # "section" or "table"
    alt: str = ""
    caption: str = ""
    static: str = ""  # explicit static alternative for an animated asset

    def score(self) -> tuple:
        return (self.source == "section", bool(self.alt) + bool(self.caption), -self.order)


def parse_placement_guide(text: str, assets: dict[str, Path], referenced: set[str]) -> dict[str, dict]:
    """Extract per-asset role, placement, alt text and caption from an asset placement guide.

    Recognised shapes (headings at any level, optionally numbered):
        ### Cover: lc80-cover.png                ## Cover / ## 1. Cover (header)
        - Caption (if supported): ...            - Filename: `lc55-cover.png`
        - Alt text: ...                          **Alt text:** "..."
        - Static alternative: other.png          Fallback filename / Fallback caption / ...
    A section that names exactly one asset (in its heading or in a Filename/File/Exact ... file
    field) describes that asset. Overview tables are only used for assets no section describes.
    Roles and placements follow the site convention regardless of guide wording:
      cover -> cover/top; animated GIF -> inline/after-walkthrough with an after-image fallback on
      its static trace; anything else referenced in the article or acting as a static fallback ->
      inline/inline.
    """
    lines = text.replace("\r\n", "\n").splitlines()
    hs = headings(lines)
    by_lower = {name.lower(): name for name in assets}
    by_lower.update({src.name.lower(): name for name, src in assets.items()})

    def lookup(s: str) -> str | None:
        for m in re.finditer(IMAGE_NAME, s, re.I):
            name = by_lower.get(Path(m.group(0).replace("\\", "/")).name.lower())
            if name:
                return name
        return None

    def all_names(s: str) -> list[str]:
        out = []
        for m in re.finditer(IMAGE_NAME, s, re.I):
            name = by_lower.get(Path(m.group(0).replace("\\", "/")).name.lower())
            if name and name not in out:
                out.append(name)
        return out

    fenced = [False] * len(lines)
    fence = None
    for i, line in enumerate(lines):
        fm_ = FENCE_RE.match(line)
        if fm_:
            if fence is None:
                fence = fm_.group(1)[0] * len(fm_.group(1))
            elif line.strip().startswith(fence) and set(line.strip()) <= {fence[0]}:
                fence = None
            fenced[i] = True
        elif fence:
            fenced[i] = True

    descs: dict[str, list[AssetDesc]] = {}
    order = 0

    def add(desc: AssetDesc) -> None:
        descs.setdefault(desc.name, []).append(desc)

    # Per-asset sections.
    for k, (idx, level, title) in enumerate(hs):
        end = hs[k + 1][0] if k + 1 < len(hs) else len(lines)
        label = clean_heading(title)
        heading_names = all_names(label)
        self_fields: dict[str, str] = {}
        fb_fields: dict[str, str] = {}
        for i in range(idx + 1, end):
            line = lines[i]
            if fenced[i] or line.lstrip().startswith("|"):
                continue
            parsed = parse_field(line)
            if not parsed:
                continue
            fk = field_kind(parsed[0])
            if not fk:
                continue
            scope, key = fk
            value = parsed[1]
            if key == "file":
                value = lookup(value) or ""
                if not value:
                    continue
            (fb_fields if scope == "fallback" else self_fields).setdefault(key, value)
        if len(heading_names) == 1:
            name = heading_names[0]
            kind = re.sub(IMAGE_NAME, "", label, flags=re.I)
        elif not heading_names and self_fields.get("file"):
            name = self_fields["file"]
            kind = label
        else:
            continue
        kind = re.sub(r"[\s:\-–—`]+$", "", kind).strip()
        fb_name = fb_fields.get("file", "")
        if fb_name == name:
            fb_name = ""
        if not fb_name:
            # 'Fallback caption' in a section about the fallback itself describes that asset.
            for key in ("alt", "caption"):
                if key in fb_fields:
                    self_fields.setdefault(key, fb_fields[key])
        order += 1
        add(AssetDesc(name, kind, order, "section", self_fields.get("alt", ""), self_fields.get("caption", ""), fb_name))
        if fb_name and (fb_fields.get("alt") or fb_fields.get("caption")):
            order += 1
            add(AssetDesc(fb_name, "fallback", order, "section", fb_fields.get("alt", ""), fb_fields.get("caption", "")))

    # Overview table rows: a fallback source only.
    for i, line in enumerate(lines):
        s = line.strip()
        if fenced[i] or not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells or all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        names = all_names(s)
        if len(names) != 1:
            continue
        order += 1
        kind = re.sub(r"[*_`]", "", cells[0])
        if names[0] in all_names(cells[0]):
            kind = ""
        add(AssetDesc(names[0], kind, order, "table"))

    best: dict[str, AssetDesc] = {}
    for name, ds in descs.items():
        sections = [d for d in ds if d.source == "section"]
        best[name] = max(sections or ds, key=lambda d: d.score())

    def kinds(name: str) -> str:
        return " ".join(d.kind for d in descs.get(name, []))

    def is_animated(name: str) -> bool:
        kind = best[name].kind
        return name.lower().endswith(".gif") or (bool(ANIMATED_KIND_RE.search(kind)) and not FALLBACK_KIND_RE.search(kind))

    def is_cover(name: str) -> bool:
        kind = best[name].kind
        if kind:
            return bool(COVER_KIND_RE.search(kind)) and not FALLBACK_KIND_RE.search(kind)
        return "cover" in name.lower()

    def is_fallback(name: str) -> bool:
        return bool(FALLBACK_KIND_RE.search(kinds(name))) or "trace" in name.lower()

    def static_for(name: str) -> str:
        explicit = best[name].static or next((d.static for d in descs[name] if d.static), "")
        if explicit:
            return explicit
        candidates = [n for n in best if n != name and not is_animated(n) and not is_cover(n)]
        for pred in (lambda n: is_fallback(n) and n not in referenced, is_fallback, lambda n: n not in referenced):
            hit = [n for n in candidates if pred(n)]
            if hit:
                return hit[0]
        return ""

    out: dict[str, dict] = {}
    for name in [n for n in assets if n in best] + [n for n in best if n not in assets]:
        d = best[name]
        entry: dict[str, str] = {}
        if d.alt:
            entry["alt"] = d.alt
        if d.caption:
            entry["caption"] = d.caption
        if is_cover(name):
            entry["role"], entry["placement"] = "cover", "top"
        elif is_animated(name):
            entry["role"], entry["placement"] = "inline", "after-walkthrough"
            static = static_for(name)
            if static:
                entry["fallback"] = f"after-image:{static}"
        elif name in referenced or is_fallback(name):
            entry["role"], entry["placement"] = "inline", "inline"
        elif INLINE_KIND_RE.search(d.kind):
            entry["role"], entry["placement"] = "inline", "after-walkthrough"
        else:
            entry["role"], entry["placement"] = "gallery", "gallery"
        out[name] = {key: entry[key] for key in ("role", "placement", "fallback", "alt", "caption") if key in entry}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Import a solution article package into site/content/<num-slug>/.")
    ap.add_argument("slug", help="problem slug, e.g. 0080-remove-duplicates-from-sorted-array-ii")
    ap.add_argument("package_dir", help="directory containing the exported markdown and images")
    ap.add_argument("--no-build", action="store_true", help="do not rebuild the site afterwards")
    ap.add_argument("--dry-run", action="store_true", help="print what would be done without writing anything")
    args = ap.parse_args(argv)

    slug = args.slug.strip().strip("/")
    if not re.match(r"^\d{4}-[a-z0-9-]+$", slug):
        print(f"error: slug must look like 0080-remove-duplicates-from-sorted-array-ii, got {slug!r}", file=sys.stderr)
        return 2
    known = {p.stem for p in (ROOT / "kotlin").glob("*.kt")} | {p.stem for p in (ROOT / "python").glob("*.py")}
    if slug not in known:
        print(f"error: no solution file matches slug {slug!r}", file=sys.stderr)
        return 2
    pkg = Path(args.package_dir).expanduser()
    if not pkg.is_dir():
        print(f"error: package directory not found: {pkg}", file=sys.stderr)
        return 2
    try:
        md_path = pick_markdown(pkg)
    except ImportError_ as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    raw = md_path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    fm, body = parse_front_matter(raw)
    article, extras = split_package(body)
    article, h1 = strip_leading_h1(article)
    assets = collect_assets(pkg)
    warnings: list[str] = []
    article = tidy(rewrite_images(article, assets, warnings))
    if len(article.strip()) < 40:
        print(f"error: could not find article content in {md_path}", file=sys.stderr)
        return 2

    referenced = set(re.findall(r"assets/([^)\s\"'>]+)", article))
    asset_meta: dict[str, dict] = {}
    guide = find_placement_guide(pkg, md_path)
    if guide is not None:
        asset_meta = parse_placement_guide(guide.read_text(encoding="utf-8", errors="replace"), assets, referenced)

    title = fm_value(fm, "title") or h1
    description = fm_value(fm, "description") or fm_value(fm, "summary")
    cover = fm_value(fm, "cover") or fm_value(fm, "image")
    cover_name = Path(cover).name if cover else ""
    if cover_name and cover_name not in assets:
        cover_name = ""
    if not cover_name:
        cover_name = next((n for n, m in asset_meta.items() if m.get("role") == "cover"), "")
    header = ["---"]
    if title:
        header.append(f"title: {yaml_quote(title)}")
    if description:
        header.append(f"description: {yaml_quote(description)}")
    if cover_name:
        header.append(f"cover: {yaml_quote(cover_name)}")
    header.append(f"source: {yaml_quote(md_path.name)}")
    header.append("---")
    article_text = "\n".join(header) + "\n\n" + article
    if fm:
        extras.setdefault("metadata", []).insert(0, "```yaml\n" + "\n".join(fm) + "\n```")

    dest = CONTENT_DIR / slug
    extras_out = {name: "\n\n".join(chunks).strip() + "\n" for name, chunks in sorted(extras.items()) if chunks}

    print(f"package:  {pkg}")
    print(f"markdown: {md_path.relative_to(pkg)} ({md_path.stat().st_size} bytes)")
    print(f"target:   {dest.relative_to(ROOT)}/")
    existing = dest / "article.md"
    if existing.exists():
        state = "placeholder" if re.search(r"^placeholder:\s*true\s*$", existing.read_text(encoding="utf-8"), re.M | re.I) else "article"
        print(f"replaces existing {state}: {existing.relative_to(ROOT)}")
    print(f"article:  {len(article.splitlines())} lines" + (f", title {title!r}" if title else ""))
    for name, text in extras_out.items():
        print(f"extras:   extras/{name}.md ({len(text.splitlines())} lines)")
    for name, src in assets.items():
        print(f"asset:    {src.relative_to(pkg)} -> assets/{name}")
    if guide is not None:
        print(f"guide:    {guide.relative_to(pkg)} -> assets.json ({len(asset_meta)} assets described)")
        for name, meta in asset_meta.items():
            print(f"          {name}: role={meta.get('role')}, placement={meta.get('placement')}")
    skipped = [f for f in markdown_files(pkg) if f != md_path]
    for f in skipped:
        print(f"skipped:  {f.relative_to(pkg)} (companion file, not published)")
    for f in license_files(pkg):
        print(f"ignored:  {f.relative_to(pkg)} (license file)")
    for w in sorted(set(warnings)):
        print(f"warning:  {w}", file=sys.stderr)

    if args.dry_run:
        print("dry run: nothing written")
        return 0

    for sub in ("assets", "extras"):
        if (dest / sub).exists():
            shutil.rmtree(dest / sub)
    if (dest / "assets.json").exists():
        (dest / "assets.json").unlink()
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "article.md").write_text(article_text, encoding="utf-8")
    if extras_out:
        (dest / "extras").mkdir()
        for name, text in extras_out.items():
            (dest / "extras" / f"{name}.md").write_text(text, encoding="utf-8")
    if assets:
        (dest / "assets").mkdir()
        for name, src in assets.items():
            shutil.copyfile(src, dest / "assets" / name)
    if asset_meta:
        (dest / "assets.json").write_text(json.dumps(asset_meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"imported {slug}: article.md, {len(extras_out)} extras, {len(assets)} assets")

    if args.no_build:
        return 0
    sys.stdout.flush()
    result = subprocess.run([sys.executable, str(SITE_DIR / "build.py")], cwd=ROOT)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
