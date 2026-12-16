# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.2.8"

RELEASE_NOTES = """\
- 🖍️ **선택 텍스트 개별 테두리 색상·두께 지정**: 문단 편집 창과 직접 입력 탭의 `부분 테두리`
  도구에서 선택한 글자만 따로 테두리 색상과 두께(0 = 테두리 없음)를 설정할 수 있습니다.
  전체 글자 테두리 설정은 그대로 유지되며, 편집 창·슬라이드 카드 미리보기·송출 화면에
  모두 반영되고 `.txt` 파일로 저장됩니다.
"""
