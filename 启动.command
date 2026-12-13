#!/bin/sh
# 链接解析下载器（macOS 移植版）：在 Finder 里双击本文件即可启动。
# 用的是项目自带的 .venv 和 ffmpeg/，不需要系统里另外装 Python。
cd "$(dirname "$0")" || exit 1
exec .venv/bin/python main.py "$@"
