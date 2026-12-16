# -*- coding: utf-8 -*-
"""
텍스트 파일 문단 처리 유틸리티
- 빈 줄(공백만 있는 줄 포함)을 기준으로 문단을 분리한다.
"""


import re

# 인라인 서식 태그: [color=#FFD700]...[/color], [size=72]...[/size], [size=130%]...[/size],
#                  [bcolor=#000000]...[/bcolor], [bwidth=5]...[/bwidth], [font=궁서]...[/font],
#                  [b]...[/b], [i]...[/i], [u]...[/u]
# 줄 정렬 태그: [align=left|center|right] (선택적 [/align] 포함)
# 일반 대괄호([1절], [후렴] 등)는 건드리지 않도록 정확한 형식만 인식한다.
_STYLE_TAG_RE = re.compile(
    r"\[(color=(?:#[0-9a-fA-F]{3,8}|[a-zA-Z]+)|/color"
    r"|size=\d+(?:\.\d+)?%?|/size"
    r"|bcolor=(?:#[0-9a-fA-F]{3,8}|[a-zA-Z]+)|/bcolor"
    r"|bwidth=\d+(?:\.\d+)?|/bwidth"
    r"|font=[^\[\]]+|/font"
    r"|b|/b|i|/i|u|/u)\]",
    re.IGNORECASE,
)
_LINE_ALIGN_TAG_RE = re.compile(
    r"\[(align=(?:left|center|right)|/align)\]",
    re.IGNORECASE,
)
_LINE_ALIGN_PREFIX_RE = re.compile(
    r"^\s*\[align=(left|center|right)\]",
    re.IGNORECASE,
)


def has_style_tags(text: str) -> bool:
    """텍스트에 인라인 스타일 태그([color=...], [size=...])가 포함되어 있는지"""
    return bool(text) and bool(_STYLE_TAG_RE.search(text))


def has_line_align_tags(text: str) -> bool:
    """텍스트에 줄별 정렬 태그([align=left|center|right])가 포함되어 있는지"""
    return bool(text) and bool(_LINE_ALIGN_TAG_RE.search(text))


def split_line_align(line: str) -> tuple:
    """한 줄에서 [align=left|center|right] 태그를 추출하고 태그를 제거한 줄을 반환한다.

    반환: (align_or_None, clean_line)
    """
    if not line:
        return None, ""
    m = _LINE_ALIGN_PREFIX_RE.match(line)
    align = m.group(1).lower() if m else None
    rest = line[m.end():] if m else line
    # 줄 내부나 끝에 남은 [/align] 또는 중복 [align=...] 정리
    if _LINE_ALIGN_TAG_RE.search(rest):
        if align is None:
            m2 = re.search(r"\[align=(left|center|right)\]", rest, re.IGNORECASE)
            if m2:
                align = m2.group(1).lower()
        rest = _LINE_ALIGN_TAG_RE.sub("", rest)
    return align, rest


def strip_style_tags(text: str) -> str:
    """인라인 스타일·줄 정렬 태그를 제거하고 순수 텍스트만 반환한다."""
    if not text:
        return ""
    return _LINE_ALIGN_TAG_RE.sub("", _STYLE_TAG_RE.sub("", text))


def parse_rich_runs(text: str) -> list:
    """텍스트를 인라인 스타일 조각 리스트(색상·크기·테두리색·테두리두께·글꼴·굵게·기울임·밑줄)로 파싱한다.

    반환: [(segment_text, color, size_spec, bcolor, bwidth, font, bold, italic, underline), ...]
    """
    if not text:
        return []
    color_stack = []
    size_stack = []
    bcolor_stack = []
    bwidth_stack = []
    font_stack = []
    bold_depth = 0
    italic_depth = 0
    underline_depth = 0
    runs = []
    pos = 0
    for m in _STYLE_TAG_RE.finditer(text):
        if m.start() > pos:
            runs.append((
                text[pos:m.start()],
                color_stack[-1] if color_stack else None,
                size_stack[-1] if size_stack else None,
                bcolor_stack[-1] if bcolor_stack else None,
                bwidth_stack[-1] if bwidth_stack else None,
                font_stack[-1] if font_stack else None,
                bold_depth > 0,
                italic_depth > 0,
                underline_depth > 0,
            ))
        tag = m.group(1)
        lower = tag.lower()
        if lower.startswith("color="):
            color_stack.append(tag[6:].strip())
        elif lower == "/color":
            if color_stack:
                color_stack.pop()
        elif lower.startswith("size="):
            raw_val = tag[5:].strip()
            try:
                if raw_val.endswith("%"):
                    pct = float(raw_val[:-1]) / 100.0
                    if pct > 0:
                        size_stack.append(("pct", max(0.2, min(5.0, pct))))
                else:
                    pt = float(raw_val)
                    if pt > 0:
                        size_stack.append(("pt", max(6.0, min(400.0, pt))))
            except ValueError:
                pass
        elif lower == "/size":
            if size_stack:
                size_stack.pop()
        elif lower.startswith("bcolor="):
            bcolor_stack.append(tag[7:].strip())
        elif lower == "/bcolor":
            if bcolor_stack:
                bcolor_stack.pop()
        elif lower.startswith("bwidth="):
            raw_val = tag[7:].strip()
            try:
                bw = float(raw_val)
                if bw >= 0:
                    bwidth_stack.append(max(0.0, min(30.0, bw)))
            except ValueError:
                pass
        elif lower == "/bwidth":
            if bwidth_stack:
                bwidth_stack.pop()
        elif lower.startswith("font="):
            ff = tag[5:].strip()
            if ff:
                font_stack.append(ff)
        elif lower == "/font":
            if font_stack:
                font_stack.pop()
        elif lower == "b":
            bold_depth += 1
        elif lower == "/b":
            bold_depth = max(0, bold_depth - 1)
        elif lower == "i":
            italic_depth += 1
        elif lower == "/i":
            italic_depth = max(0, italic_depth - 1)
        elif lower == "u":
            underline_depth += 1
        elif lower == "/u":
            underline_depth = max(0, underline_depth - 1)
        pos = m.end()
    if pos < len(text):
        runs.append((
            text[pos:],
            color_stack[-1] if color_stack else None,
            size_stack[-1] if size_stack else None,
            bcolor_stack[-1] if bcolor_stack else None,
            bwidth_stack[-1] if bwidth_stack else None,
            font_stack[-1] if font_stack else None,
            bold_depth > 0,
            italic_depth > 0,
            underline_depth > 0,
        ))
    return runs


def parse_styled_runs(text: str) -> list:
    """텍스트를 인라인 스타일 조각 리스트(색상·크기)로 파싱한다 (하위 호환용)."""
    return [(t, c, s) for (t, c, s, _bc, _bw, _ff, _b, _i, _u) in parse_rich_runs(text)]


def split_paragraphs(text: str) -> list:
    """텍스트를 빈 줄 기준으로 문단 리스트로 분리한다.

    - 빈 줄: 공백/탭만 있는 줄 포함
    - 각 문단은 좌우 공백을 제거하고, 문단 내부 줄은 유지한다.
    """
    paragraphs = []
    current = []
    for raw_line in text.splitlines():
        if raw_line.strip() == "":
            if current:
                paragraphs.append("\n".join(current).strip())
                current = []
        else:
            current.append(raw_line.rstrip())
    if current:
        paragraphs.append("\n".join(current).strip())
    return paragraphs


def join_paragraphs(paragraphs: list) -> str:
    """문단 리스트를 빈 줄로 구분된 원본 텍스트로 다시 조립한다."""
    return "\n\n".join(paragraphs)


def load_text_file(file_path: str) -> list:
    """텍스트 파일을 읽어 문단 리스트를 반환한다. (인코딩 자동 감지)"""
    for encoding in ("utf-8-sig", "utf-8", "cp949", "euc-kr", "latin-1"):
        try:
            with open(file_path, "r", encoding=encoding) as f:
                return split_paragraphs(f.read())
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise ValueError(f"파일을 읽을 수 없습니다: {file_path}")


def preview_of(paragraph: str, max_chars: int = 24) -> str:
    """문단 목록에 표시할 한 줄 미리보기 문자열."""
    one_line = strip_style_tags(paragraph).replace("\n", " ").strip()
    if len(one_line) > max_chars:
        return one_line[: max_chars - 1] + "…"
    return one_line