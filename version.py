# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.2.7"

RELEASE_NOTES = """\
- 🔠 **부분 서식 글자 크기 입력칸 폭 확대**: 3자리 숫자(예: `120`, `400`)도 잘리지 않고
  여유 있게 보이도록 입력칸 너비를 넓혔습니다.
"""
