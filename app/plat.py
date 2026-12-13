"""平台差异收口（macOS 移植版新增）。

上游只做 Windows / 安卓，Windows 专属的那几件事散在各处：os.startfile、taskkill、
注册表 App Paths、可执行文件的 .exe 后缀、Job Object。这里给每件事写一份 macOS 的实现，
调用方按平台分叉，尽量不动原来的流程。

入口：main.py 一开始调用 install()，补上 macOS 没有的 os.startfile。
"""
import os
import subprocess
import sys

IS_WIN = sys.platform == 'win32'
IS_MAC = sys.platform == 'darwin'


def exe(name):
    """同一个可执行文件在 Windows 上带 .exe，其它平台不带。传 'ffmpeg' 不要传 'ffmpeg.exe'。"""
    return name + '.exe' if IS_WIN else name


def install():
    """补上 macOS 没有的 os.startfile（22 处调用都能直接沿用）。"""
    if hasattr(os, 'startfile'):
        return

    def startfile(path, operation=None, arguments=None, cwd=None, show_cmd=None):
        # Windows 的 operation / show_cmd 没有对应概念，直接忽略；arguments 只在自更新里用到
        target = os.fspath(path)
        if arguments:
            subprocess.Popen(['open', '-a', target, '--args', *str(arguments).split()])
            return
        subprocess.Popen(['open', target], cwd=cwd or None)

    os.startfile = startfile


def terminate(pid, force=False):
    """结束一个进程（Windows: taskkill / macOS: kill）。"""
    if IS_WIN:
        args = ['taskkill', '/F', '/T', '/PID', str(pid)] if force else ['taskkill', '/PID', str(pid)]
        subprocess.run(args, capture_output=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        return
    import signal
    try:
        os.kill(pid, signal.SIGKILL if force else signal.SIGTERM)
    except OSError:
        pass


def terminate_tree(pid, force=True):
    """连子进程一起结束（macOS 上浏览器是多进程的，用进程组）。
    只有目标进程自己是一个进程组组长时才按组杀：万一它继承的是本程序的进程组，killpg 会把自己也杀了。"""
    if IS_WIN:
        terminate(pid, force)
        return
    import signal
    try:
        pgid = os.getpgid(pid)
        if pgid != pid or pgid == os.getpgid(0):
            terminate(pid, force)
            return
        os.killpg(pgid, signal.SIGKILL if force else signal.SIGTERM)
    except OSError:
        terminate(pid, force)


def popen_kwargs():
    """启动子进程时的平台参数：macOS 上单独开一个进程组，方便连子进程一起收掉。"""
    return {} if IS_WIN else {'start_new_session': True}
