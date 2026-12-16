# -*- coding: utf-8 -*-
"""
성경 송출 패널 및 우측 레이아웃 개편 테스트

    python test_bible.py
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_TMP = tempfile.mkdtemp(prefix="bgpt_bible_")
os.environ["BGPT_SETTINGS_DIR"] = os.path.join(_TMP, "settings")

from PySide6.QtWidgets import QApplication
import bible_engine

FAILURES = []


def check(label, cond, detail=""):
    if cond:
        print(f"   OK   {label}")
    else:
        print(f"   실패 {label}  {detail}")
        FAILURES.append(label)


def main():
    app = QApplication.instance() or QApplication(sys.argv)

    print("1) 성경 XML 파싱 (개역개정 / NIV / RCPV)")
    files = bible_engine.discover_bible_files()
    names = [n for n, _ in files]
    check("3개 역본(개역개정, NIV, RCPV) 모두 발견",
          all(k in names for k in ("개역개정", "NIV", "RCPV")), str(names))
    for name, path in files:
        b = bible_engine.BibleTranslation(name, path)
        check(f"{name}: 66권 로드", len(b.books()) == 66, str(len(b.books())))
        check(f"{name}: 창세기 1장 31절", len(b.verses(1, 1)) == 31, str(len(b.verses(1, 1))))

    print("\n2) MainWindow UI 개편 및 성경 송출 흐름")
    from main_window import MainWindow
    w = MainWindow()
    check("텍스트 편집 그룹(grp_edit) 숨김", not w.grp_edit.isVisible())
    check("텍스트 숨기기 버튼(btn_clear_text) 제거됨", not hasattr(w, "btn_clear_text"))
    check("라이브러리 하단 힌트 제거됨", not hasattr(w, "lbl_text_files_hint"))
    check("미리보기 하단 설명(lbl_status) 숨김", not w.lbl_status.isVisible())
    check("가로/세로 정렬 버튼이 모두 아이콘으로 표시됨",
          all(not b.icon().isNull() and b.text() == "" for b in w.halign_buttons.values())
          and all(not b.icon().isNull() and b.text() == "" for b in w.valign_buttons.values()))

    check("성경 역본 콤보박스에 3개 역본 로드됨", w.combo_bible_version.count() >= 3)
    check("성경 66권 콤보박스 로드됨", w.combo_bible_book.count() == 66)
    check("창세기 1장 31절 목록 로드됨", w.list_bible_verses.count() == 31)

    # Ctrl/Shift 다중 선택 시뮬레이션: 1절, 3절, 5절 선택 후 송출
    w.list_bible_verses.clearSelection()
    for row in (0, 2, 4):
        w.list_bible_verses.item(row).setSelected(True)
    w._bible_send_selected()
    check("선택한 3개 절이 한 절씩 3개 슬라이드로 생성됨", len(w.paragraphs) == 3, str(len(w.paragraphs)))
    check("첫 번째 선택 절(창세기 1:1)이 즉시 송출됨",
          "창세기 1:1" in w.presenter.text_overlay.text() and "태초에" in w.presenter.text_overlay.text(),
          repr(w.presenter.text_overlay.text()))
    check("두 번째 슬라이드는 창세기 1:3", "창세기 1:3" in w.paragraphs[1], repr(w.paragraphs[1]))
    check("세 번째 슬라이드는 창세기 1:5", "창세기 1:5" in w.paragraphs[2], repr(w.paragraphs[2]))

    # 장 전체 선택 테스트
    w._bible_select_all_verses()
    check("장 전체 선택 → 31절 모두 선택됨", len(w.list_bible_verses.selectedItems()) == 31)
    w._bible_send_selected()
    check("장 전체 송출 → 31개 슬라이드 생성", len(w.paragraphs) == 31)

    # 역본 전환 (NIV -> Genesis)
    niv_idx = w.combo_bible_version.findData("NIV")
    w.combo_bible_version.setCurrentIndex(niv_idx)
    check("NIV 전환 시 책 이름이 영어로 변경됨", w.combo_bible_book.currentText() == "Genesis",
          w.combo_bible_book.currentText())
    w.list_bible_verses.clearSelection()
    w.list_bible_verses.item(0).setSelected(True)
    w._bible_send_selected()
    check("NIV Genesis 1:1 송출", "Genesis 1:1" in w.presenter.text_overlay.text(),
          repr(w.presenter.text_overlay.text()))

    # 역본 전환 (RCPV -> Cebuano)
    rcpv_idx = w.combo_bible_version.findData("RCPV")
    w.combo_bible_version.setCurrentIndex(rcpv_idx)
    w.list_bible_verses.clearSelection()
    w.list_bible_verses.item(0).setSelected(True)
    w._bible_send_selected()
    check("RCPV Genesis 1:1 송출", "Sa pagsugod" in w.presenter.text_overlay.text(),
          repr(w.presenter.text_overlay.text()))

    w.close()
    print()
    if FAILURES:
        print(f"실패 {len(FAILURES)}건: {FAILURES}")
        return 1
    print("전부 통과")
    return 0


if __name__ == "__main__":
    code = main()
    shutil.rmtree(_TMP, ignore_errors=True)
    sys.exit(code)
