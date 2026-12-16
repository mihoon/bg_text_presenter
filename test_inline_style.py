# -*- coding: utf-8 -*-
"""
텍스트 부분 색상·크기 (인라인 태그) 파싱, 렌더링, 편집기 도구 모음 테스트

    python test_inline_style.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QRect
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication, QTextEdit

from text_engine import has_style_tags, parse_styled_runs, strip_style_tags, preview_of
from presenter_window import TextStyle, draw_text_overlay
from main_window import InlineStyleToolbar, _clear_editor_inline_tags

FAILURES = []


def check(label, cond, detail=""):
    if cond:
        print(f"   OK   {label}")
    else:
        print(f"   실패 {label}  {detail}")
        FAILURES.append(label)


def has_color_near(img: QImage, target: QColor, tol: int = 35) -> bool:
    for y in range(0, img.height(), 2):
        for x in range(0, img.width(), 2):
            c = img.pixelColor(x, y)
            if (abs(c.red() - target.red()) <= tol
                    and abs(c.green() - target.green()) <= tol
                    and abs(c.blue() - target.blue()) <= tol):
                return True
    return False


def main():
    app = QApplication.instance() or QApplication(sys.argv)

    print("1) 파서 및 태그 제거")
    s1 = "[1절] 주님은 [color=#FFD700]나의 목자[/color]시니 [size=80]부족함이[/size] 없으리로다"
    check("태그 감지", has_style_tags(s1))
    check("일반 대괄호는 태그 아님", not has_style_tags("[1절] 주님은 나의 목자시니"))
    check("태그 제거 시 일반 대괄호 유지",
          strip_style_tags(s1) == "[1절] 주님은 나의 목자시니 부족함이 없으리로다",
          repr(strip_style_tags(s1)))
    check("미리보기에서 태그 제거됨",
          preview_of("[color=#FF0000]강조[/color] 말씀", 20) == "강조 말씀",
          repr(preview_of("[color=#FF0000]강조[/color] 말씀", 20)))

    runs = parse_styled_runs("앞[color=#FFD700][size=150%]중간[/size][/color]뒤")
    check("중첩 태그 파싱",
          runs == [
              ("앞", None, None),
              ("중간", "#FFD700", ("pct", 1.5)),
              ("뒤", None, None),
          ],
          repr(runs))

    print("\n2) 실제 렌더링 (부분 색상 + 부분 크기)")
    img = QImage(800, 300, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 0))
    p = QPainter(img)
    style = TextStyle(size=44, color=QColor("#FFFFFF"), border_enabled=True, border_width=2)
    draw_text_overlay(
        p, QRect(0, 0, 800, 300),
        "기본 흰색 [color=#FFD700][size=72]노란 강조[/size][/color] 끝",
        style,
    )
    p.end()
    check("기본 흰색 픽셀이 그려짐", has_color_near(img, QColor("#FFFFFF")))
    check("부분 노란색(#FFD700) 픽셀이 그려짐", has_color_near(img, QColor("#FFD700")))

    # 크기 비교: [size=96] 이 기본 36pt 보다 세로로 더 큰 영역을 차지하는지
    def ink_height(txt):
        im = QImage(800, 300, QImage.Format.Format_ARGB32)
        im.fill(QColor(0, 0, 0))
        pt = QPainter(im)
        draw_text_overlay(pt, QRect(0, 0, 800, 300), txt,
                          TextStyle(size=36, color=QColor("#FFFFFF"), border_enabled=False))
        pt.end()
        ys = [y for y in range(im.height())
              if any(im.pixelColor(x, y).red() > 100 for x in range(0, im.width(), 4))]
        return (max(ys) - min(ys)) if ys else 0

    h_small = ink_height("가나다")
    h_big = ink_height("[size=96]가나다[/size]")
    check("부분 큰 글씨가 실제로 더 크게 그려짐", h_big > h_small * 1.5, f"{h_small} vs {h_big}")

    print("\n3) 편집기 도구 모음 (드래그 선택 → 색상/크기 연속 적용 → 해제)")
    ed = QTextEdit()
    ed.setPlainText("하나님은 사랑이시라")
    bar = InlineStyleToolbar(ed, lang="ko", default_size=72)
    cur = ed.textCursor()
    cur.setPosition(5)
    cur.setPosition(7, cur.MoveMode.KeepAnchor)  # "사랑"
    ed.setTextCursor(cur)

    bar.apply_color("#FFD700")
    check("색상 태그 감싸기", ed.toPlainText() == "하나님은 [color=#FFD700]사랑[/color]이시라",
          repr(ed.toPlainText()))
    # 방금 감싼 범위가 유지되어 바로 크기 적용 가능
    bar.apply_size(80)
    check("연속 크기 태그 감싸기",
          ed.toPlainText() == "하나님은 [size=80][color=#FFD700]사랑[/color][/size]이시라",
          repr(ed.toPlainText()))
    # 다른 색상으로 다시 바꾸면 color 태그가 중복 중첩되지 않음
    bar.apply_color("#FF5252")
    check("색상 변경 시 중복 태그 방지",
          ed.toPlainText() == "하나님은 [color=#FF5252][size=80]사랑[/size][/color]이시라",
          repr(ed.toPlainText()))
    _clear_editor_inline_tags(ed)
    check("서식 지우기", ed.toPlainText() == "하나님은 사랑이시라", repr(ed.toPlainText()))

    print()
    if FAILURES:
        print(f"실패 {len(FAILURES)}건: {FAILURES}")
        return 1
    print("전부 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
