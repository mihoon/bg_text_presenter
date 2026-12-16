# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.3.8"

RELEASE_NOTES = """\
- 📖 **파워포인트(PPT)·사진 모드에서도 성경 추가 가능**: PPT나 이미지 폴더를 열어
  슬라이드 노트가 표시될 때, 우측 상단에 **`📖 성경 송출`** / **`📝 슬라이드 노트`**
  탭이 나타나 언제든 성경 탭으로 전환해 성경 구절을 왼쪽 목록에 추가할 수 있습니다.
  (PPT 화면을 닫거나 방해하지 않고 왼쪽 목록에만 조용히 추가됩니다.)
"""
