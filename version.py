# -*- coding: utf-8 -*-
"""
프로그램 버전

새 버전을 내보낼 때는 APP_VERSION 숫자를 올리고 RELEASE_NOTES 에 바뀐 점을 적은 뒤
GitHub 에 올린다. 그러면 GitHub Actions(.github/workflows/release.yml)가 exe 를
만들어 Releases 에 올리고, 이미 설치된 프로그램은 켤 때 업데이트 창을 띄운다.
"""

APP_VERSION = "1.2.3"

RELEASE_NOTES = """\
- 🎨 **편집창 위지윅(WYSIWYG) 부분 서식**: 문단 편집 창과 직접 입력 탭에서 `[color=...]` 같은
  태그 명령어 대신 **실제 바뀐 색상과 글씨 크기가 그대로 보이도록** 개선했습니다.
  (저장할 때만 내부적으로 `.txt` 파일에 호환되게 자동 기록됩니다.)
- 🔠 **부분 글씨 크기 적용 버그 수정**: `크기 [적용]` 버튼을 눌렀을 때 크기가 바뀌지 않던
  문제를 수정했습니다.
"""
