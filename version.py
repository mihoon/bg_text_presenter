# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.3.6"

RELEASE_NOTES = """\
- 📂 **성경 역본·구절 저장 폴더 정리**:
  - `+` 버튼으로 추가한 성경 XML 파일이 기본 역본(`개역개정.xml`, `NIV.xml`, `RCPV.xml`)이
    들어 있는 같은 `bibles` 폴더에 함께 저장되도록 변경했습니다.
  - 성경 구절을 추가해 생성되는 `.txt` 파일 저장 폴더 이름을 영문 **`bible_passages`**로 변경했습니다.
"""
