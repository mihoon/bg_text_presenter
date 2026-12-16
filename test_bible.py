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

    # Ctrl/Shift 다중 선택 시뮬레이션: 1절, 3절, 5절 선택 후 왼쪽 목록 추가
    w.list_bible_verses.clearSelection()
    for row in (0, 2, 4):
        w.list_bible_verses.item(row).setSelected(True)
    w._bible_send_selected()
    reg1 = w._get_registered_text_files()
    check("선택한 3개 절이 한 절씩 3개 슬라이드로 생성됨", len(w.paragraphs) == 3, str(len(w.paragraphs)))
    check("왼쪽 라이브러리에 첫 번째 성경 항목이 등록됨",
          len(reg1) == 1 and "창세기 1장 1,3,5절" in os.path.basename(reg1[0]), str(reg1))
    check("두 번째 슬라이드는 창세기 1:3", "창세기 1:3" in w.paragraphs[1], repr(w.paragraphs[1]))
    check("세 번째 슬라이드는 창세기 1:5", "창세기 1:5" in w.paragraphs[2], repr(w.paragraphs[2]))

    # 장 전체 선택 후 추가 → 기존 첫 번째 성경이 지워지지 않고 왼쪽 목록에 함께 유지되는지 확인
    w._bible_select_all_verses()
    check("장 전체 선택 → 31절 모두 선택됨", len(w.list_bible_verses.selectedItems()) == 31)
    w._bible_send_selected()
    reg2 = w._get_registered_text_files()
    check("장 전체 추가 → 31개 슬라이드 생성", len(w.paragraphs) == 31)
    check("두 번째 성경 추가 시 기존 성경이 유지되어 왼쪽 목록에 2개 등록됨",
          len(reg2) == 2 and any("전체" in os.path.basename(p) for p in reg2), str(reg2))

    # 역본 전환 (NIV -> Genesis) + 더블클릭 즉시 송출
    niv_idx = w.combo_bible_version.findData("NIV")
    w.combo_bible_version.setCurrentIndex(niv_idx)
    check("NIV 전환 시 책 이름이 영어로 변경됨", w.combo_bible_book.currentText() == "Genesis",
          w.combo_bible_book.currentText())
    w.list_bible_verses.clearSelection()
    w._on_bible_verse_double_clicked(w.list_bible_verses.item(0))
    check("NIV Genesis 1:1 더블클릭 즉시 송출", "Genesis 1:1" in w.presenter.text_overlay.text(),
          repr(w.presenter.text_overlay.text()))
    check("NIV 추가 후 왼쪽 목록에 3개 성경이 모두 유지됨",
          len(w._get_registered_text_files()) == 3, str(w._get_registered_text_files()))

    # 역본 전환 (RCPV -> Cebuano) + 더블클릭 즉시 송출
    rcpv_idx = w.combo_bible_version.findData("RCPV")
    w.combo_bible_version.setCurrentIndex(rcpv_idx)
    w.list_bible_verses.clearSelection()
    w._on_bible_verse_double_clicked(w.list_bible_verses.item(0))
    check("RCPV Genesis 1:1 더블클릭 즉시 송출", "Sa pagsugod" in w.presenter.text_overlay.text(),
          repr(w.presenter.text_overlay.text()))
    check("RCPV 추가 후 왼쪽 목록에 4개 성경이 모두 유지됨",
          len(w._get_registered_text_files()) == 4, str(w._get_registered_text_files()))
    check("성경 저장 폴더 이름이 영문 'bible_passages'임",
          os.path.basename(os.path.dirname(w._get_registered_text_files()[0])) == "bible_passages",
          w._get_registered_text_files()[0])

    # 절 번호만 보기 ↔ 내용 보기 전환 테스트
    from PySide6.QtWidgets import QListWidget, QAbstractItemView
    check("내용 보기 모드에서 절 사이 빈 줄(spacing) 없음", w.list_bible_verses.spacing() == 0)
    w.btn_bible_num_only.click()
    check("절번호 버튼 클릭 시 격자(IconMode)로 전환됨",
          w.list_bible_verses.viewMode() == QListWidget.ViewMode.IconMode)
    check("절번호 모드에서 항목 텍스트가 숫자만 표시됨",
          w.list_bible_verses.item(0).text() == "1" and w.list_bible_verses.item(9).text() == "10",
          f"{w.list_bible_verses.item(0).text()}, {w.list_bible_verses.item(9).text()}")
    check("절번호 모드에서 Ctrl/Shift 다중 선택(ExtendedSelection) 지원",
          w.list_bible_verses.selectionMode() == QAbstractItemView.SelectionMode.ExtendedSelection)
    # 2~4절 선택 후 다시 내용 보기로 전환해도 선택 유지
    w.list_bible_verses.clearSelection()
    for r in (1, 2, 3):
        w.list_bible_verses.item(r).setSelected(True)
    w.btn_bible_num_only.click()
    check("내용 보기로 되돌려도 선택한 3개 절이 유지됨",
          len(w.list_bible_verses.selectedItems()) == 3,
          str(len(w.list_bible_verses.selectedItems())))

    # 다른 성경 역본 XML 추가 테스트
    sample_xml = os.path.join(_TMP, "쉬운성경.xml")
    with open(sample_xml, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>'
                '<bible translation="Korean Easy Bible">'
                '<testament name="Old"><book number="1"><chapter number="1">'
                '<verse number="1">태초에 하나님께서 하늘과 땅을 창조하셨습니다.</verse>'
                '</chapter></book></testament></bible>')
    bad_xml = os.path.join(_TMP, "잘못된파일.xml")
    with open(bad_xml, "w", encoding="utf-8") as f:
        f.write("<not_a_bible><item>hello</item></not_a_bible>")
    added, errors = w._import_bible_xml_paths([sample_xml, bad_xml])
    check("유효한 성경 XML 역본 추가 성공", added == ["쉬운성경"], str(added))
    check("잘못된 XML 파일은 오류로 걸러냄", len(errors) == 1, str(errors))
    check("추가된 역본이 자동 선택됨", w.combo_bible_version.currentData() == "쉬운성경",
          str(w.combo_bible_version.currentData()))
    check("추가된 역본의 절 본문이 바로 표시됨",
          w.list_bible_verses.count() == 1 and "하늘과 땅을 창조하셨습니다" in w.list_bible_verses.item(0).text(),
          w.list_bible_verses.item(0).text() if w.list_bible_verses.count() else "")

    # PPT 모드에서도 성경 송출 탭으로 전환해 성경을 추가할 수 있는지 검증
    w.current_source_type = "folder"
    w.media_source_kind = "pptx"
    w._update_side_panel_mode()
    check("PPT 모드 진입 시 우측 탭 바가 표시되고 슬라이드 노트 탭이 선택됨",
          w.side_tabs.currentIndex() == 1 and not w.side_tabs.tabBar().isHidden())
    w.side_tabs.setCurrentIndex(0)
    w._update_side_panel_mode()
    check("PPT 모드에서 성경 탭으로 전환하면 강제로 노트로 되돌아가지 않음",
          w.side_tabs.currentIndex() == 0)
    before_cnt = len(w._get_registered_text_files())
    w.list_bible_verses.clearSelection()
    w.list_bible_verses.item(0).setSelected(True)
    w._bible_send_selected()
    check("PPT 모드에서도 성경을 왼쪽 목록에 추가 가능",
          len(w._get_registered_text_files()) == before_cnt + 1)
    check("PPT 모드에서 성경 추가 시 열려 있던 PPT 화면이 유지됨",
          w.current_source_type == "folder" and w.media_source_kind == "pptx")

    # 66권 단축어 격자 보기 테스트
    w.current_source_type = "text"
    w._update_side_panel_mode()
    kor_idx = w.combo_bible_version.findData("개역개정")
    w.combo_bible_version.setCurrentIndex(kor_idx)
    w.btn_bible_books_grid.click()
    check("66권 버튼 클릭 시 66권 단축어 격자 화면으로 전환됨",
          w.bible_body_stack.currentIndex() == 1 and w.list_bible_books_grid.count() == 66)
    check("단축어 표시 확인 (창, 요, 계)",
          w.list_bible_books_grid.item(0).text() == "창"
          and w.list_bible_books_grid.item(42).text() == "요"
          and w.list_bible_books_grid.item(65).text() == "계",
          f"{w.list_bible_books_grid.item(0).text()}, {w.list_bible_books_grid.item(42).text()}, {w.list_bible_books_grid.item(65).text()}")
    # '요'(요한복음, 43번째 = index 42) 클릭 시 드롭다운이 요한복음으로 바뀌고 절 목록으로 자동 복귀
    w._on_bible_book_grid_clicked(w.list_bible_books_grid.item(42))
    check("단축어 클릭 시 해당 권(요한복음) 선택 + 절 목록 자동 복귀",
          w.combo_bible_book.currentText() == "요한복음"
          and w.bible_body_stack.currentIndex() == 0
          and not w.btn_bible_books_grid.isChecked(),
          f"book={w.combo_bible_book.currentText()}, stack={w.bible_body_stack.currentIndex()}")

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
