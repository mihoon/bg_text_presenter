# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.2.4"

RELEASE_NOTES = """\
- 🖥️ **듀얼 모니터 재연결 시 자동 복귀 개선**: HDMI/USB-C 등 듀얼 모니터 연결이 끊겼다가
  다시 연결될 때 Windows가 모니터 번호(`DISPLAY2` → `DISPLAY3` 등)를 바꾸거나 디스플레이
  배치가 늦게 잡혀도 송출 화면이 자동으로 듀얼 모니터로 복귀하도록 수정했습니다.
"""
