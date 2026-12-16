# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.3.9"

RELEASE_NOTES = """\
- 📚 **성경 66권 단축어 한눈에 보기 (`66권` 버튼)**: 성경 권 드롭다운 바로 옆에 **`66권`**
  버튼을 추가했습니다. 누르면 구약(39권)·신약(27권)이 색으로 구분된 66권 단축어 격자
  (`창·출·레…계` / `Gen·Exo…Rev`)가 한 화면에 펼쳐지며, 원하는 권을 클릭하면 즉시 해당 권으로
  이동하고 절 목록 화면으로 돌아옵니다.
"""
