"""macOS 移植自检：走应用自己的解析器 + 下载管理器，真下一个文件。
用法：.venv/bin/python tools/mac_download_test.py <链接> [下载目录]
"""
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import plat      # noqa: E402

plat.install()

from app import core      # noqa: E402
from app.config import Settings      # noqa: E402

URL = sys.argv[1] if len(sys.argv) > 1 else 'https://www.bilibili.com/video/BV1GJ411x7h7'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/ld_dl'

settings = Settings.load()
core.preload()

log = lambda level, msg: print(f'[{level}] {msg}', flush=True)
parsed = {}
gate = threading.Event()


def on_ok(url, video):
    parsed['video'] = video
    gate.set()


def on_err(url, msg, raw):
    parsed['err'] = f'{msg} | {raw[:200]}'
    gate.set()


parser = core.Parser(lambda: settings, log)
parser.submit(URL, on_ok, on_err, lambda url, subs: None)
if not gate.wait(180) or 'video' not in parsed:
    print('PARSE FAILED:', parsed.get('err'))
    sys.exit(1)

video = parsed['video']
print(f"parsed: {video.title} | options={len(video.options)}", flush=True)
vids = [o for o in video.options if 'P' in o.label and '仅音频' not in o.label]
option = min(vids or video.options, key=lambda o: o.size or 10 ** 12)
print(f'picked: {option.label} size={option.size}', flush=True)

manager = core.DownloadManager(lambda: settings, lambda t: None, log)
task = core.DownloadTask(video, option, OUT)
manager.add(task)

deadline = 600
waited = 0
while waited < deadline and task.status not in ('done', 'exists', 'failed', 'canceled'):
    threading.Event().wait(1)
    waited += 1
print(f'status={task.status} waited={waited}s file={task.filepath!r} err={task.error!r}', flush=True)
if task.filepath and os.path.exists(task.filepath):
    print(f'size={os.path.getsize(task.filepath)} bytes', flush=True)
    sys.exit(0 if task.status in ('done', 'exists') else 1)
sys.exit(1)
