# -*- coding: utf-8 -*-
"""동영상 소리 맞추기(화면 늦추기) 테스트 - python test_av_sync.py

소리가 화면보다 늦게 나올 때 그만큼 화면을 늦춰 보여 주는지,
늦추는 사이에 동영상을 내리거나 바꾸면 예전 장면이 튀어나오지 않는지,
값을 기억하는지, 실제 동영상을 늦춰서 틀어도 장면이 나오는지 확인한다.
"""
import os
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_TMP = tempfile.mkdtemp(prefix="bgpt_avsync_")
os.environ["BGPT_SETTINGS_DIR"] = os.path.join(_TMP, "settings")
os.environ["BGPT_NO_UPDATE_CHECK"] = "1"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QEventLoop
from PySide6.QtGui import QImage, QColor
from PySide6.QtMultimedia import QVideoFrame

FAILURES = []


def check(label, condition, detail=""):
    print(f"   {'OK  ' if condition else '실패'} {label}  {'' if condition else detail}")
    if not condition:
        FAILURES.append(label)


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    from main_window import MainWindow

    def pump(sec):
        end = time.time() + sec
        while time.time() < end:
            app.processEvents(QEventLoop.ProcessEventsFlag.AllEvents, 20)
            time.sleep(0.005)

    def frame(color):
        img = QImage(64, 36, QImage.Format.Format_RGB32)
        img.fill(QColor(color))
        return QVideoFrame(img)

    def shown_color(p):
        img = p._content_image
        return None if img is None else img.pixelColor(10, 10).name()

    w = MainWindow()
    w.show()
    pump(0.3)
    p = w.presenter

    print("1) 화면 늦추기")
    p._content_active = True
    p.content_path = "a.mp4"
    p.set_av_delay(0)
    p._on_content_frame(frame("#ff0000"))
    check("0초면 바로 보임", shown_color(p) == "#ff0000")
    w.spin_av_sync.setValue(0.30)
    check("단추로 0.30초 → 300ms", p.av_delay() == 300)
    p._on_content_frame(frame("#00ff00"))
    pump(0.15)
    check("0.15초 뒤에는 아직 앞 장면", shown_color(p) == "#ff0000", str(shown_color(p)))
    pump(0.25)
    check("0.3초가 지나면 새 장면", shown_color(p) == "#00ff00", str(shown_color(p)))

    print("\n2) 늦추는 사이에 내리거나 바꾸면 예전 장면은 버림")
    p._on_content_frame(frame("#0000ff"))
    p.content_path = "b.mp4"                    # 다른 동영상으로 바꿈
    pump(0.4)
    check("다른 동영상의 예전 장면이 튀어나오지 않음", shown_color(p) == "#00ff00", str(shown_color(p)))
    p._on_content_frame(frame("#ffff00"))
    p._content_active = False                   # 내림
    pump(0.4)
    check("내린 뒤에는 늦게 온 장면을 그리지 않음", shown_color(p) == "#00ff00")

    print("\n3) 값을 기억함")
    check("설정에 저장", int(w.settings.value("video/av_delay_ms", 0)) == 300)
    w.close()
    pump(0.2)
    w2 = MainWindow()
    w2.show()
    pump(0.3)
    check("다시 켜도 0.30초", abs(w2.spin_av_sync.value() - 0.30) < 1e-6 and w2.presenter.av_delay() == 300)

    print("\n4) 실제 동영상을 늦춰서 틀기")
    video = os.path.join(_TMP, "clip.mp4")
    writer = cv2.VideoWriter(video, cv2.VideoWriter_fourcc(*"mp4v"), 20, (320, 180))
    for i in range(60):
        f = np.zeros((180, 320, 3), np.uint8)
        f[:] = (0, 0, 200) if i < 30 else (200, 0, 0)
        writer.write(f)
    writer.release()
    p2 = w2.presenter
    got = []
    p2.content_frame_updated.connect(lambda img: got.append(time.time()))
    started = time.time()
    p2.play_content_video(video)
    pump(2.5)
    check("늦춰도 장면이 계속 나옴", len(got) > 10, str(len(got)))
    check("재생 중", p2.content_state in ("playing", "ended"), p2.content_state)
    w2.presenter.stop_content_video()
    w2.close()
    shutil.rmtree(_TMP, ignore_errors=True)
    print()
    if FAILURES:
        print(f"실패 {len(FAILURES)}건: {FAILURES}")
        return 1
    print("전부 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
