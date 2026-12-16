# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.3.5"

RELEASE_NOTES = """\
- ➕ **다른 성경 역본 XML 추가 기능**: 성경 송출 칸의 역본 선택 옆에 **`+`** 버튼을
  추가했습니다. 같은 형식의 성경 XML 파일(예: 새번역, 쉬운성경, ESV 등)을 고르면
  `bibles` 폴더에 자동 복사되어 바로 역본 목록에 추가되고 즉시 사용할 수 있습니다.
"""
