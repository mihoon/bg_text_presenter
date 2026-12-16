# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.3.4"

RELEASE_NOTES = """\
- 🔤 **선택 텍스트 부분 글꼴 변경**: 문단 편집 창과 직접 입력 탭의 서식 도구 모음에
  `글꼴:` 선택 칸을 추가했습니다. 원하는 글자만 드래그해 글꼴을 바꾸면 편집 창·슬라이드
  카드 미리보기·송출 화면에 즉시 반영되고 `.txt` 파일로 저장됩니다.
"""
