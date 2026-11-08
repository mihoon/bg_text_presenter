# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.2.1"

RELEASE_NOTES = """\
- 🔊 **동영상 소리 맞추기**: 소리가 화면보다 늦게 나오면 동영상 조작 막대의
  `소리 맞추기: 화면 [ ] 초 늦추기` 를 소리가 늦은 만큼(예: 0.50) 올리세요.
  화면을 그만큼 늦춰 입 모양과 소리를 맞춥니다. 한 번 맞추면 기억합니다.
"""
