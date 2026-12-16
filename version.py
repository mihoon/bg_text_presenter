# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.3.7"

RELEASE_NOTES = """\
- 🅱️ **진하게(B) · 이탤릭(I) · 밑줄(U) 부분 서식 추가**: 텍스트 슬라이드 편집 창과
  직접 입력 탭의 서식 도구 모음에 **`B`(진하게)**, **`I`(이탤릭)**, **`U`(밑줄)** 토글
  버튼을 추가했습니다. 선택한 글자에 즉시 적용되며 편집 창·슬라이드 카드 미리보기·
  송출 화면(테두리 포함 밑줄)에 모두 반영되고 `.txt` 파일로 저장됩니다.
"""
