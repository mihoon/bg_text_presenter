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
from main_window import (
    InlineStyleToolbar, _clear_editor_inline_tags,
    load_styled_text_into_editor, export_styled_text_from_editor,
    ParagraphCardDelegate,
)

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

    print("\n3) 편집기 위지윅(WYSIWYG) 도구 모음 (드래그 선택 → 색상/크기 버튼 클릭 → 저장/불러오기 → 해제)")
    ed = QTextEdit()
    ed.setPlainText("하나님은 사랑이시라")
    bar = InlineStyleToolbar(ed, lang="ko", default_size=72, base_size_getter=lambda: 48)
    cur = ed.textCursor()
    cur.setPosition(5)
    cur.setPosition(7, cur.MoveMode.KeepAnchor)  # "사랑"
    ed.setTextCursor(cur)

    # 프리셋 색상 버튼 클릭
    bar._preset_btns[0][0].click()
    check("편집창에 태그 명령어가 보이지 않음", ed.toPlainText() == "하나님은 사랑이시라", repr(ed.toPlainText()))
    check("내보내기 시 색상 태그 생성",
          export_styled_text_from_editor(ed) == "하나님은 [color=#FFD700]사랑[/color]이시라",
          repr(export_styled_text_from_editor(ed)))

    # 크기 스핀박스 값을 바꾸면 전체 기본 크기(48) 대비 비율(%)로 즉시 반영
    bar.spin_size.setValue(96)  # 96 / 48 = 200%
    exported = export_styled_text_from_editor(ed)
    check("크기 숫자 변경 시 전체 대비 비율(200%)로 즉시 반영",
          exported == "하나님은 [color=#FFD700][size=200%]사랑[/size][/color]이시라",
          repr(exported))

    # 실제 편집창 글자 서식(색상 & 크기)이 시각적으로 바뀌었는지 확인
    check_cur = ed.textCursor()
    check_cur.setPosition(6)  # "사랑" 내부
    fmt_styled = check_cur.charFormat()
    check_cur.setPosition(1)  # "하나님은" 내부
    fmt_plain = check_cur.charFormat()
    check("편집창에서 실제 노란색으로 보임", fmt_styled.foreground().color() == QColor("#FFD700"),
          fmt_styled.foreground().color().name())
    check("편집창에서 실제 글자 크기가 더 크게 보임",
          fmt_styled.fontPointSize() > fmt_plain.fontPointSize(),
          f"{fmt_styled.fontPointSize()} vs {fmt_plain.fontPointSize()}")

    # 불러오기 왕복(round-trip) 테스트
    ed2 = QTextEdit()
    load_styled_text_into_editor(ed2, exported, editor_base_pt=16.0, presenter_base_pt=48.0)
    check("불러오기 후에도 편집창에 태그가 보이지 않음", ed2.toPlainText() == "하나님은 사랑이시라", repr(ed2.toPlainText()))
    check("불러오기 → 내보내기 왕복 일치", export_styled_text_from_editor(ed2) == exported,
          repr(export_styled_text_from_editor(ed2)))

    # 서식 지우기 (블록 선택 시 해당 블록만, 선택 없으면 전체 초기화)
    ed_part = QTextEdit()
    load_styled_text_into_editor(
        ed_part,
        "[align=left][color=#FFD700][size=150%]하나님[/size][/color]은 [color=#FF5252]사랑[/color]이시라",
        default_halign="center",
    )
    bar_part = InlineStyleToolbar(ed_part, lang="ko", default_size=72, base_size_getter=lambda: 48)
    # "사랑"만 블록 선택 후 서식 지우기 클릭 → "사랑"만 초기화, "하나님" 서식과 줄 정렬은 유지
    cp_sel = ed_part.textCursor()
    cp_sel.setPosition(5)
    cp_sel.setPosition(7, cp_sel.MoveMode.KeepAnchor)  # "사랑"
    ed_part.setTextCursor(cp_sel)
    bar_part.btn_clear.click()
    check("블록 선택한 부분만 서식 초기화 (나머지 글자 서식 및 줄 정렬 유지)",
          export_styled_text_from_editor(ed_part) == "[align=left][color=#FFD700][size=150%]하나님[/size][/color]은 사랑이시라",
          repr(export_styled_text_from_editor(ed_part)))
    # 선택 해제 후 서식 지우기 클릭 → 슬라이드 전체 초기화
    cp_sel.clearSelection()
    ed_part.setTextCursor(cp_sel)
    bar_part.btn_clear.click()
    check("선택 없이 서식 지우기 클릭 시 슬라이드 전체 초기화",
          export_styled_text_from_editor(ed_part) == "하나님은 사랑이시라",
          repr(export_styled_text_from_editor(ed_part)))

    # 비율 크기([size=150%])가 전역 글자 크기 변경에 비례해 커지는지 확인
    h_base36 = ink_height("[size=150%]가나다[/size]")  # base 36 -> 54pt
    im72 = QImage(800, 300, QImage.Format.Format_ARGB32)
    im72.fill(QColor(0, 0, 0))
    pt72 = QPainter(im72)
    draw_text_overlay(pt72, QRect(0, 0, 800, 300), "[size=150%]가나다[/size]",
                      TextStyle(size=72, color=QColor("#FFFFFF"), border_enabled=False))
    pt72.end()
    ys72 = [y for y in range(im72.height())
            if any(im72.pixelColor(x, y).red() > 100 for x in range(0, im72.width(), 4))]
    h_base72 = (max(ys72) - min(ys72)) if ys72 else 0
    check("전역 글자 크기를 키우면 비율 크기 글자도 함께 비례 확대됨",
          h_base72 > h_base36 * 1.4, f"{h_base36} vs {h_base72}")

    _clear_editor_inline_tags(ed)
    check("서식 지우기 후 순수 텍스트로 복원",
          export_styled_text_from_editor(ed) == "하나님은 사랑이시라",
          repr(export_styled_text_from_editor(ed)))

    print("\n4) 가로 정렬 (전역 좌/가운데/우 + 편집창 줄별 정렬)")
    def ink_center_x(txt, halign="center"):
        im = QImage(800, 200, QImage.Format.Format_ARGB32)
        im.fill(QColor(0, 0, 0))
        pt = QPainter(im)
        draw_text_overlay(pt, QRect(0, 0, 800, 200), txt,
                          TextStyle(size=40, color=QColor("#FFFFFF"), border_enabled=False, halign=halign))
        pt.end()
        xs = [x for x in range(0, im.width(), 2)
              if any(im.pixelColor(x, y).red() > 100 for y in range(0, im.height(), 2))]
        return (min(xs) + max(xs)) / 2.0 if xs else -1

    cx_left = ink_center_x("짧은글", halign="left")
    cx_center = ink_center_x("짧은글", halign="center")
    cx_right = ink_center_x("짧은글", halign="right")
    check("전역 가로 정렬 위치 (왼쪽 < 가운데 < 오른쪽)",
          0 < cx_left < cx_center - 150 and cx_center + 150 < cx_right < 800,
          f"left={cx_left}, center={cx_center}, right={cx_right}")

    # 줄별 정렬 태그 렌더링 확인
    cx_tag_left = ink_center_x("[align=left]짧은글", halign="center")
    cx_tag_right = ink_center_x("[align=right]짧은글", halign="center")
    check("줄별 [align=left] 이 기본 가운데 정렬을 덮어씀",
          cx_tag_left < cx_center - 150, f"tag_left={cx_tag_left}, center={cx_center}")
    check("줄별 [align=right] 이 기본 가운데 정렬을 덮어씀",
          cx_tag_right > cx_center + 150, f"tag_right={cx_tag_right}, center={cx_center}")

    # 편집창에서 특정 줄만 정렬 변경 → 위지윅 표시 → 저장/불러오기 왕복
    ed3 = QTextEdit()
    load_styled_text_into_editor(ed3, "첫째 줄\n둘째 줄\n셋째 줄", default_halign="center")
    bar3 = InlineStyleToolbar(ed3, lang="ko", default_size=72, default_halign_getter=lambda: "center")
    # 첫째 줄에 커서 놓고 왼쪽 정렬 클릭
    c3 = ed3.textCursor()
    c3.setPosition(1)
    ed3.setTextCursor(c3)
    bar3._align_btns["left"].click()
    # 셋째 줄에 커서 놓고 오른쪽 정렬 클릭
    c3 = ed3.textCursor()
    c3.movePosition(c3.MoveOperation.End)
    ed3.setTextCursor(c3)
    bar3._align_btns["right"].click()

    exp3 = export_styled_text_from_editor(ed3)
    check("편집창에 [align=...] 명령어가 보이지 않음",
          ed3.toPlainText() == "첫째 줄\n둘째 줄\n셋째 줄", repr(ed3.toPlainText()))
    check("줄별 정렬 내보내기 정확함",
          exp3 == "[align=left]첫째 줄\n둘째 줄\n[align=right]셋째 줄", repr(exp3))
    ed4 = QTextEdit()
    load_styled_text_into_editor(ed4, exp3, default_halign="center")
    check("줄별 정렬 불러오기 → 내보내기 왕복 일치",
          export_styled_text_from_editor(ed4) == exp3, repr(export_styled_text_from_editor(ed4)))
    check("strip_style_tags 가 [align=...] 도 깔끔히 제거",
          strip_style_tags(exp3) == "첫째 줄\n둘째 줄\n셋째 줄", repr(strip_style_tags(exp3)))

    print("\n5) 도구 모음 UI 및 슬라이드 카드 미리보기 렌더링")
    check("크기 입력칸에 'pt' 접미사 없음", bar3.spin_size.suffix() == "", repr(bar3.spin_size.suffix()))
    check("좌/가운데/우 정렬 버튼에 일관된 벡터 아이콘 설정됨",
          all(not bar3._align_btns[k].icon().isNull() and bar3._align_btns[k].text() == ""
              for k in ("left", "center", "right")))

    # 슬라이드 카드 미리보기(ParagraphCardDelegate._draw_card_styled_text) 색상 + 정렬 검증
    card_img = QImage(320, 140, QImage.Format.Format_ARGB32)
    card_img.fill(QColor("#262626"))
    cp = QPainter(card_img)
    ParagraphCardDelegate._draw_card_styled_text(
        cp, QRect(10, 10, 300, 120),
        "[align=left][color=#FFD700]노란 왼쪽[/color]",
        ed3.font(), 48.0, "center", QColor("#f0f0f0"),
    )
    cp.end()
    check("슬라이드 카드 미리보기에 부분 노란색 반영", has_color_near(card_img, QColor("#FFD700")))
    yellow_xs = [x for x in range(0, card_img.width(), 2)
                 if any(abs(card_img.pixelColor(x, y).red() - 255) < 40
                        and abs(card_img.pixelColor(x, y).green() - 215) < 40
                        and card_img.pixelColor(x, y).blue() < 60
                        for y in range(0, card_img.height(), 2))]
    check("슬라이드 카드 미리보기에 왼쪽 정렬 반영", bool(yellow_xs) and min(yellow_xs) < 40,
          f"min_x={min(yellow_xs) if yellow_xs else None}")

    print("\n6) 선택 글자 개별 테두리 색상·두께 (bcolor / bwidth)")
    ed5 = QTextEdit()
    ed5.setPlainText("주의 말씀은 내 발에 등")
    bar5 = InlineStyleToolbar(ed5, lang="ko", default_size=72)
    c5 = ed5.textCursor()
    c5.setPosition(3)
    c5.setPosition(5, c5.MoveMode.KeepAnchor)  # "말씀"
    ed5.setTextCursor(c5)
    bar5._bpreset_btns[2][0].click()  # 빨강(#D32F2F) 테두리
    bar5.spin_bwidth.setValue(8)
    exp5 = export_styled_text_from_editor(ed5)
    check("편집창에 테두리 태그 명령어가 보이지 않음",
          ed5.toPlainText() == "주의 말씀은 내 발에 등", repr(ed5.toPlainText()))
    check("개별 테두리 색·두께 즉시 반영 및 내보내기 정확함",
          exp5 == "주의 [bcolor=#D32F2F][bwidth=8]말씀[/bwidth][/bcolor]은 내 발에 등",
          repr(exp5))
    ed6 = QTextEdit()
    load_styled_text_into_editor(ed6, exp5)
    check("개별 테두리 불러오기 → 내보내기 왕복 일치",
          export_styled_text_from_editor(ed6) == exp5, repr(export_styled_text_from_editor(ed6)))

    # 실제 송출 렌더링: 전역 테두리는 검정(2px)인데 선택 구간만 빨강(#D32F2F, 8px) 테두리가 그려지는지
    bimg = QImage(800, 260, QImage.Format.Format_ARGB32)
    bimg.fill(QColor(0, 0, 0))
    bp = QPainter(bimg)
    draw_text_overlay(
        bp, QRect(0, 0, 800, 260), exp5,
        TextStyle(size=54, color=QColor("#FFFFFF"), border_enabled=True,
                  border_width=2, border_color=QColor("#000000")),
    )
    bp.end()
    check("송출 화면에 선택 구간 빨강 테두리(#D32F2F) 픽셀이 그려짐",
          has_color_near(bimg, QColor("#D32F2F"), tol=45))
    # 테두리 없음 버튼 검증
    bar5.btn_bno_border.click()
    exp_noborder = export_styled_text_from_editor(ed5)
    check("테두리 없음 버튼 클릭 시 [bwidth=0] 적용",
          exp_noborder == "주의 [bwidth=0]말씀[/bwidth]은 내 발에 등", repr(exp_noborder))
    _clear_editor_inline_tags(ed5)
    check("서식 지우기 시 개별 테두리도 함께 제거",
          export_styled_text_from_editor(ed5) == "주의 말씀은 내 발에 등",
          repr(export_styled_text_from_editor(ed5)))

    print("\n7) 선택 글자 부분 글꼴 변경 ([font=...])")
    ed7 = QTextEdit()
    ed7.setPlainText("여호와는 나의 목자시니")
    bar7 = InlineStyleToolbar(ed7, lang="ko", default_size=72)
    c7 = ed7.textCursor()
    c7.setPosition(5)
    c7.setPosition(7, c7.MoveMode.KeepAnchor)  # "나의"
    ed7.setTextCursor(c7)
    bar7.apply_font("Batang")
    exp7 = export_styled_text_from_editor(ed7)
    check("편집창에 [font=...] 태그가 보이지 않음",
          ed7.toPlainText() == "여호와는 나의 목자시니", repr(ed7.toPlainText()))
    check("부분 글꼴 내보내기 정확함",
          exp7 == "여호와는 [font=Batang]나의[/font] 목자시니", repr(exp7))
    check("strip_style_tags 가 [font=...] 도 깔끔히 제거",
          strip_style_tags(exp7) == "여호와는 나의 목자시니", repr(strip_style_tags(exp7)))
    ed8 = QTextEdit()
    load_styled_text_into_editor(ed8, exp7)
    check("부분 글꼴 불러오기 → 내보내기 왕복 일치",
          export_styled_text_from_editor(ed8) == exp7, repr(export_styled_text_from_editor(ed8)))
    bar7.btn_clear.click()
    check("블록 선택 서식 지우기 시 부분 글꼴도 초기화",
          export_styled_text_from_editor(ed7) == "여호와는 나의 목자시니",
          repr(export_styled_text_from_editor(ed7)))

    print("\n8) 진하게(B) · 이탤릭(I) · 밑줄(U) 스타일")
    ed9 = QTextEdit()
    ed9.setPlainText("믿음 소망 사랑")
    bar9 = InlineStyleToolbar(ed9, lang="ko", default_size=72)
    c9 = ed9.textCursor()
    c9.setPosition(6)
    c9.setPosition(8, c9.MoveMode.KeepAnchor)  # "사랑"
    ed9.setTextCursor(c9)
    bar9.btn_bold.click()
    bar9.btn_italic.click()
    bar9.btn_underline.click()
    exp9 = export_styled_text_from_editor(ed9)
    check("편집창에 [b]/[i]/[u] 태그가 보이지 않음", ed9.toPlainText() == "믿음 소망 사랑", repr(ed9.toPlainText()))
    check("B/I/U 내보내기 정확함", exp9 == "믿음 소망 [b][i][u]사랑[/u][/i][/b]", repr(exp9))
    check("strip_style_tags 가 [b]/[i]/[u] 도 제거", strip_style_tags(exp9) == "믿음 소망 사랑")
    ed10 = QTextEdit()
    load_styled_text_into_editor(ed10, exp9)
    check("B/I/U 불러오기 → 내보내기 왕복 일치",
          export_styled_text_from_editor(ed10) == exp9, repr(export_styled_text_from_editor(ed10)))
    # 송출 화면에서 밑줄이 실제로 그려지는지(밑줄 없는 텍스트보다 아래쪽 잉크가 더 내려오는지)
    im_no_u = QImage(500, 200, QImage.Format.Format_ARGB32)
    im_no_u.fill(QColor(0, 0, 0))
    p_nu = QPainter(im_no_u)
    draw_text_overlay(p_nu, QRect(0, 0, 500, 200), "사랑",
                      TextStyle(size=60, color=QColor("#FFFFFF"), border_enabled=False))
    p_nu.end()
    im_u = QImage(500, 200, QImage.Format.Format_ARGB32)
    im_u.fill(QColor(0, 0, 0))
    p_u = QPainter(im_u)
    draw_text_overlay(p_u, QRect(0, 0, 500, 200), "[u]사랑[/u]",
                      TextStyle(size=60, color=QColor("#FFFFFF"), border_enabled=False))
    p_u.end()
    max_y_nu = max(y for y in range(200) if any(im_no_u.pixelColor(x, y).red() > 100 for x in range(0, 500, 2)))
    max_y_u = max(y for y in range(200) if any(im_u.pixelColor(x, y).red() > 100 for x in range(0, 500, 2)))
    check("송출 화면에 밑줄이 실제로 그려짐", max_y_u > max_y_nu, f"{max_y_nu} vs {max_y_u}")
    bar9.btn_clear.click()
    check("블록 선택 서식 지우기 시 B/I/U 도 초기화",
          export_styled_text_from_editor(ed9) == "믿음 소망 사랑",
          repr(export_styled_text_from_editor(ed9)))

    print()
    if FAILURES:
        print(f"실패 {len(FAILURES)}건: {FAILURES}")
        return 1
    print("전부 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
