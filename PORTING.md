# macOS 移植说明

上游 `MoyerZhang-Claude/link-downloader` 只做 Windows 和安卓（README 第 469 行写明了 macOS 不在计划内，
相关 PR 也不会合并）。这份是本地移植分支：**基线 v2.8.0，分支 `macos-port`**，只改了平台相关的那几层，
业务逻辑（解析、下载、网盘协议、界面）一行没动。

## 怎么启动

```sh
./启动.command          # 在 Finder 里双击也行
```

或者手动：

```sh
.venv/bin/python main.py
```

自检（不开界面，检查 ffmpeg / 浏览器 / 加密 / 内核版本）：

```sh
.venv/bin/python main.py --selftest /tmp/st.txt
```

开发用的两个小工具：

```sh
.venv/bin/python tools/mac_smoke.py /tmp/win.png          # 开一次主窗口并截图
.venv/bin/python tools/mac_download_test.py <链接> <目录>  # 走应用自己的解析器 + 下载管理器真下一个
```

## 目录里是什么

| 路径 | 内容 |
| --- | --- |
| `.venv/` | Python 3.13 虚拟环境（PySide6 6.12 / yt-dlp 2026.12.12） |
| `ffmpeg/ffmpeg`、`ffmpeg/ffprobe` | 静态构建的 ffmpeg 6.1.1 + ffprobe 4.0.2（x86_64） |
| `pan/bin/pan-engine` | 网盘引擎，用 `cd pan && go build -o bin/pan-engine ./cmd/pan-engine` 编出来的 darwin 版 |
| `~/Library/Application Support/VideoDownloader` | 数据目录：设置、历史、登录信息、内核更新 |
| `~/Downloads/链接解析下载器` | 默认下载目录 |

整个文件夹可以整体拷走（venv 里是符号链接 + 相对路径，挪位置后照样能跑）。

## 改了哪些文件

| 文件 | 改动 |
| --- | --- |
| `app/plat.py`（新增） | 平台垫片：`os.startfile`（macOS 用 `open`）、结束进程（`kill` / 进程组）、`Popen` 的进程组参数、`.exe` 后缀 |
| `app/config.py` | 数据目录改到 `~/Library/Application Support/VideoDownloader`；`ffmpeg_dir()` 认不带 `.exe` 的文件和 PATH 里的 ffmpeg；新增 `ffmpeg_bin()` |
| `app/browser.py` | Edge / Chrome / Brave 改成扫 `/Applications` 和 `~/Applications`；进程枚举用 `ps`（原来是注册表 + PowerShell），结束进程走 `plat.terminate`；浏览器单独开进程组 |
| `app/secure_store.py` | 登录信息加密：macOS 用钥匙串里的 32 字节主密钥 + AES-256-GCM（原来只有 Windows DPAPI 和安卓 Keystore） |
| `app/single_instance.py` | 单实例锁：macOS 用 `flock` 文件锁（原来是命名 Mutex） |
| `app/pan.py` | 网盘引擎文件名不带 `.exe` |
| `app/core.py`、`app/danmaku.py`、`app/gif.py`、`app/library_ui.py` | ffmpeg / ffprobe 路径改成 `ffmpeg_bin()` / `plat.exe()`；内置浏览器的 Cookie 刷新在 macOS 上也开放 |
| `app/theme.py` | 中文字体微软雅黑 → 苹方；等宽字体 Consolas → Menlo |
| `app/gui.py` | macOS 上不注册全局热键（原来每次启动都弹「注册失败」） |
| `app/app_update.py` | 关闭软件自更新检查（官方只发 Windows / 安卓包） |
| `app/settings_dialog.py`、`app/help_guide.py` | 文案去掉「跟随 Windows」「Ctrl+Alt+D」这类只在 Windows 成立的说明 |
| `main.py` | 启动时先 `plat.install()` 装上 `os.startfile` 垫片 |

`pan/go.mod` 是 `go build -mod=mod` 自己整理的依赖归类，不是手改的。

## 这台机器上验证过的

- 主窗口、侧边栏、设置面板、新手引导正常渲染（中文字体、图标、深浅色）
- B站 解析：`BV1GJ411x7h7` 拿到 1080P / 720P / 480P / 360P / 三档仅音频
- 下载：360P 走 yt-dlp DASH 分离流 + ffmpeg 合并 → h264 640x360 + aac，15.4 MB，封面已嵌入
- 仅音频：1.1 MB m4a，multipart 8 连接下载
- 内置浏览器：找到 Microsoft Edge，用独立配置目录起 CDP，读到 Cookie
- 登录信息：钥匙串主密钥 + AES-GCM 加解密往返成功
- 网盘引擎：darwin 版启动、握手 `{"event":"ready"}`、版本 1.1.0、设置回传正常

## 二进制的来源和校验值

| 文件 | 来源 | sha256 |
| --- | --- | --- |
| `ffmpeg/ffmpeg` | `ffmpeg-static` npm 包（binaries.ffmpeg.org 的 tessus 构建，6.1.1，x86_64） | `ebdddc936f61e14049a2d4b549a412b8a40deeff6540e58a9f2a2da9e6b18894` |
| `ffmpeg/ffprobe` | `ffprobe-static` npm 包（4.0.2，x86_64） | `90fddf93d25a520bbda09e02f1f53a91f04acd1ef9b79e6dc602dc4dc6951f67` |
| `pan/bin/pan-engine` | 本机 `go build`（go1.27.4 darwin/amd64），源码就是仓库里的 `pan/` | `6055235726dcc9cf394f52b81f09caf7cf446f7cefe584e0f46e265122dcc10e` |

想换更新的 ffmpeg：把新二进制放进 `ffmpeg/`（名字就叫 `ffmpeg` / `ffprobe`，带执行权限）即可，代码会自动认。

## 能力对照

| 功能 | macOS 移植版 |
| --- | --- |
| 视频解析 / 下载 / 多连接 / 合并 / 封面 / 字幕 | 正常 |
| 网站登录、网页嗅探（Edge / Chrome / Brave） | 正常（走 CDP，和 Windows 同一套） |
| 网盘分享（百度 / 夸克 / 123 / Mega） | 引擎能起、能列文件；**账号登录没实测**（引擎内部的账号加密原本依赖 Windows DPAPI，macOS 上可能存明文或失败） |
| 全局快捷键 | 没有（要辅助功能权限，没做） |
| 软件自更新 | 关闭 |
| Deno 内核自动下载 | 不支持（YouTube 走系统里的 node / bun） |
| 删到回收站 | 没实现（`gdrive.to_recycle_bin` 直接返回 False） |
| 子进程 Job Object | 没有；正常退出会由应用自己关掉引擎和浏览器，异常崩溃可能留下 `pan-engine` 或 Edge 进程 |
| 单实例唤起 | 只有互斥（第二个实例直接退出），不会把已有窗口顶到前面 |

## 升级到上游新版

```sh
git fetch upstream --tags
git checkout -b macos-port-<新版本> v<新版本>
# 把上面「改了哪些文件」里的改动重新套一遍（大多是 sys.platform 分支，冲突不多）
```

上游要是把 `os.startfile` 换成 `QDesktopServices.openUrl`、或者给 `browser.py` 加平台抽象，移植量会更小。
