"""macOS 移植自检：开一次主窗口、截一张图、退出。用法：.venv/bin/python tools/mac_smoke.py [输出.png]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import plat      # noqa: E402

plat.install()

from PySide6.QtCore import QTimer      # noqa: E402
from PySide6.QtWidgets import QApplication      # noqa: E402

from app import gui, proc_job      # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ld_window.png'
app = gui.setup_app(['mac_smoke'])
proc_job.install()
win = gui.MainWindow(None)
win.show()


def snap():
    pm = win.grab()
    pm.save(out)
    print(f'size={win.width()}x{win.height()} dpr={win.devicePixelRatioF()} saved={out} {pm.width()}x{pm.height()}', flush=True)
    app.quit()


QTimer.singleShot(2500, snap)
sys.exit(app.exec())
