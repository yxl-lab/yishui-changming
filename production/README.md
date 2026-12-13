# 《一水长明》制作工程

本目录保留圆明园微缩模型、电影镜头、着色器、旁白、配乐、拟音和字幕的源文件。影片长 120 秒，3840 × 2160，24 帧每秒。园林尺度、景物位置和遗址残高经过艺术取舍。

## 打开 Blender 工程

从 [v1.0.0 发布页](https://github.com/yxl-lab/yishui-changming/releases/tag/v1.0.0) 下载 [yishui-blender.zip](https://github.com/yxl-lab/yishui-changming/releases/download/v1.0.0/yishui-blender.zip)，将压缩包内容解压至 `production/`，保留文件夹结构。两个工程均在 Blender 5.3.1 中制作。

| 解压后的路径 | 观看方法 |
| --- | --- |
| `圆明园·秋日盛景.blend` | 微缩沙盘。第 1 帧鸟瞰，第 8 帧俯视，左右方向键切换 10 个固定机位。 |
| `film/blender/一水长明.blend` | 第 1 至 2880 帧为 18 个镜头。第 2353 帧切换到遗址。声音已打包，默认播放混音。 |

直接打开工程即可查看网格、材质和动画。镜头中的水面反射、喷泉、灯火、薄雾和景深由 [Metal 着色器](film/src/light.metal) 渲染，Blender 视口与成片有差异。标题与字幕在合成时叠加。

## 选择重建步骤

- 调整已有镜头，按下面的环境说明设置工具路径，随后进入「导出镜头与渲染」。
- 从脚本重建整片，依次生成沙盘、声音和电影工程，再渲染与封装。此路线无需下载 Blender 压缩包。
- 只做配音或字幕，可直接从「旁白和字幕」开始，无需 Blender、语音模型或乐器采样。

重新生成会覆盖同名输出。请先备份手工调整的文件，尤其是两个 Blender 工程。以下命令从仓库根目录开始，在同一个 Bash 会话中执行。

### 环境

音频用 Python 3.12、NumPy、SciPy 和带有 `ebur128` 的 FFmpeg。字幕试排与烧录要求 FFmpeg 支持 libass。完整电影输出使用 Apple 芯片 Mac、Metal、Clang 和带 VideoToolbox 的 FFmpeg。其他平台可使用 Blender 模型、声音脚本和字幕，不包含跨平台版电影渲染器。

```bash
cd production
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
source film/env.sh
"$PY" --version
"$B" --version
"$FF" -version
```

[env.sh](film/env.sh) 优先使用环境变量 `PY`、`B`、`FF`。未指定时，从 PATH 查找 python3、blender 和 ffmpeg，并检查 macOS 的标准 Blender 安装位置。自定义变量建议使用可执行文件的绝对路径。

### 重建沙盘

已解压发布版沙盘时可跳过此步。脚本在 `production/` 内生成 `圆明园·秋日盛景.blend`。匾额文字默认取本机 STHeiti Medium，也可事先将 `YMY_SIGN_FONT` 设为有权使用的中文字体路径。找不到字体时保留匾框并略过文字。详见[建模说明](studio/建模说明.md)。

```bash
"$B" -b --factory-startup --python-exit-code 1 -P studio/build.py
```

### 旁白和字幕

从此处至文末的命令均在 `production/film/` 中执行。用随附的 11 条 Dylan 合成原声生成干声、19 条字幕与声音时间表。选段和语音模型说明见[旁白工程](film/voice/README.md)。

```bash
cd film
source env.sh
"$PY" voice/edit.py
"$PY" voice/verify.py
"$PY" type/captions.py --check "$FF"
```

已包含 [片头](film/type/title.png)、[片尾](film/type/end.png) 两张透明 PNG，无需重新绘字。字幕默认使用宋体 Songti SC。没有该字体时可指定本机中文字体族，例如 `YMY_CAPTION_FONT="Noto Serif CJK SC" "$PY" type/captions.py --check "$FF"`。仅生成 ASS 可省略 `--check "$FF"`。如需重绘片名，另装 Pillow，设置 `YMY_BRUSH` 和 `YMY_SONG` 指向自备的中文书法与宋体字体文件，再运行 `"$PY" type/titles.py --proof`。字体集合中的字面序号由 `YMY_SONG_INDEX` 控制。仓库不含字体文件。

### 配乐、拟音与混音

首次运行 `fetch.py` 从固定版本的上游采样库按清单下载 44 个单音，约 86 MiB，逐一核对长度和 Git blob SHA。已有完整的 `sound/samples/` 时可用 `--check` 仅做离线校验。来源与分轨见[声音工程](film/sound/README.md)。

```bash
"$PY" sound/fetch.py
"$PY" sound/score.py
"$PY" sound/field.py
"$PY" sound/master.py
"$PY" sound/verify.py
"$PY" src/mix.py
```

`voice/DX.wav` 是单声道旁白，`sound/ME.wav` 是无对白音乐和环境声，`voice/MIX.wav` 是带旁白的立体声混音。三轨均以 48 kHz 从零秒对齐。

### 导出镜头与渲染

先编译影片渲染器。只需生成 Blender 工程时可跳过编译。

```bash
bash src/compile.sh
```

选择以下两条路线之一生成 `work/park.*`。

**从沙盘生成电影工程。** 运行 `prepare.sh` 会用沙盘重建并覆盖电影工程。随后用 `finish_blend.py` 验证机位、遗址切换并打包三条音轨。

```bash
bash src/prepare.sh
"$B" -b blender/一水长明.blend --python-exit-code 1 -P src/finish_blend.py
```

**保留电影工程中的编辑。** 直接导出发布版或修改过的电影工程。请保留原来的 18 个镜头、船只运动编号和帧范围。改动切点时需同步调整[分镜表](film/src/story.py)、声音与字幕。单独重导网格和镜头无需改动工程内已有的音轨。

```bash
"$B" -b blender/一水长明.blend --python-exit-code 1 -P src/export.py
```

先做三张低分辨率样图和一个短片段。渲染器帧号从 0 开始，Blender 对应帧号需加 1。

```bash
bash src/inspect.sh 52,1845,2460
bash src/print.sh 24 qa/intro.mp4
bash src/package.sh proof
```

完整输出需要重新生成磁盘上的声音文件，即使原来的电影工程已经内嵌声音。两种 4K 版本均有普通话与无对白两条音轨，另生成一份单音轨 1080p 文件。

```bash
bash src/print.sh
bash src/package.sh
bash src/mobile.sh
"$PY" src/check.py
```

成片在 `deliverables/`，中间文件在 `work/`。如需逐帧与音画检查，分别运行 `"$PY" src/audit.py main`、`"$PY" src/audit.py alt`、`"$PY" src/audit.py mobile`。

## 使用许可

制作代码适用仓库的 [MIT 许可](../LICENSE)。原创影片和创作素材的 CC BY 4.0 署名说明见[项目主页](../README.md)。外部采样库、语音模型及字体的适用条款见[第三方说明](../THIRD_PARTY.md)。
