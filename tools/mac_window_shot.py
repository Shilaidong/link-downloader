"""截一张「用户真正看到的样子」：连 macOS 原生标题栏一起，用 screencapture 按窗口 frame 抓。
用法：.venv/bin/python tools/mac_window_shot.py [输出.png]"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import plat      # noqa: E402

plat.install()

from PySide6.QtCore import QTimer      # noqa: E402

from app import gui, proc_job      # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ld_frame.png'
app = gui.setup_app(['mac_window_shot'])
proc_job.install()
win = gui.MainWindow(None)
win.show()
win.raise_()
win.activateWindow()


def snap():
    fg = win.frameGeometry()
    rect = f'{fg.x()},{fg.y()},{fg.width()},{fg.height()}'
    r = subprocess.run(['screencapture', '-x', f'-R{rect}', out], capture_output=True, text=True)
    print(f'frame={rect} rc={r.returncode} {r.stderr.strip()} saved={out}', flush=True)
    app.quit()


QTimer.singleShot(2500, snap)
sys.exit(app.exec())
