<p align="center">
  <a href="https://yxl-lab.github.io/yishui-changming/"><img src="docs/media/poster.jpg" width="100%" alt="福海灯影 · 点击进入《一水长明》官网"></a>
</p>
<h1 align="center">一水长明 · 圆明园</h1>
<p align="center">北京　/　两分钟三维历史短片　/　Blender　/　4K 24 fps</p>
<p align="center">
  <a href="https://yxl-lab.github.io/yishui-changming/"><b>进入官网</b></a>　·　
  <a href="https://yxl-lab.github.io/yishui-changming/#watch"><b>观看正片</b></a>　·　
  <a href="https://yxl-lab.github.io/yishui-changming/#compare"><b>今昔对照</b></a>　·　
  <a href="https://github.com/yxl-lab/yishui-changming/releases/tag/v1.0.0"><b>下载中心</b></a>　·　
  <a href="production/README.md"><b>制作工程</b></a>
</p>

> 在圆明园，最先看见的那座楼，是倒着的。

<a href="https://yxl-lab.github.io/yishui-changming/"><img align="right" width="114" alt="扫码进入手机放映页" src="docs/media/qr.png"></a>

风把水中的屋檐吹散。乌篷船穿桥，水面又慢慢合上。到福海时，镜头随画舫拉远，三座岛从水中显出来。夜色降临，灯火亮起，水里又有了一座园子。

影片以圆明园为题，取景于自建的三维微缩园林。清代盛景和今天的遗址均为艺术推演。场景尺度、空间关系与喷泉形态为镜头做过取舍。参见[史料与素材说明](THIRD_PARTY.md)。

## 六段水路

| 00:00　水中见楼 | 00:24　轻舟过桥 | 00:45　福海三山 |
| --- | --- | --- |
| ![倒影](docs/media/water.jpg) | ![乌篷船](docs/media/bridge.jpg) | ![福海三岛](docs/media/isles.jpg) |
| **01:15　水落长春** | **01:27　灯火入夜** | **01:38　水光仍在** |
| ![海晏堂](docs/media/haiyan.jpg) | ![夜景](docs/media/night.jpg) | ![遗址](docs/media/ruins.jpg) |

[在官网按章节观看](https://yxl-lab.github.io/yishui-changming/#chapters)。[拖动今昔分界线](https://yxl-lab.github.io/yishui-changming/#compare)，从同一机位查看大水法、远瀛观和遗址的三维构图。

## 成片与工程下载

| 文件 | 大小 | 内容 |
| --- | ---: | --- |
| [4K 中文字幕版](https://github.com/yxl-lab/yishui-changming/releases/download/v1.0.0/yishui-4k-zh.mp4) | 931 MB | 3840 × 2160，字幕嵌入画面 |
| [4K 可选字幕版](https://github.com/yxl-lab/yishui-changming/releases/download/v1.0.0/yishui-4k-switchable.mp4) | 1.10 GB | 3840 × 2160，内含可切换的简体中文字幕 |
| [1080p 手机版](https://github.com/yxl-lab/yishui-changming/releases/download/v1.0.0/yishui-1080p.mp4) | 89 MB | 中文旁白混音，画面字幕 |
| [Blender 双工程包](https://github.com/yxl-lab/yishui-changming/releases/download/v1.0.0/yishui-blender.zip) | 134 MB | 原始微缩园林与影片动画工程，内嵌三轨声音 |
| [中文字幕](https://github.com/yxl-lab/yishui-changming/releases/download/v1.0.0/yishui-zh.srt) | 1 KB | 19 条 UTF-8 字幕 |
| [SHA-256](https://github.com/yxl-lab/yishui-changming/releases/download/v1.0.0/SHA256SUMS.txt) | 422 B | 上述五份文件的校验值 |

两份 4K 影片都含两条立体声音轨。默认播放普通话旁白与配乐，切换至第二音轨可单独听配乐与环境声。十一段旁白使用 Qwen3-TTS 合成，分别选录和剪辑。

## 如何复拍

1. 用 Blender 5.3.1 打开工程包中的 `film/blender/一水长明.blend`。文件停在福海段落，回到第 1 帧从头预览。时间轴上有 18 个机位标记，全片 2,880 帧。
2. [制作说明](production/README.md)介绍怎样从建模脚本、入选人声和采样清单重建场景与声音，以及如何导出修改后的工程。
3. [镜头时间表](production/film/src/story.py)确定机位、舟船和光线。[着色器](production/film/src/light.metal)在 Apple Silicon 上渲染倒影、雾和灯光，Blender 原生视口与正片有差异。

[官网源码](docs/)由 GitHub Pages 从 main 分支的 docs 目录发布。网页放映版为 1600 × 900，全长两分钟，保留人声混音和画面字幕。

## 署名与许可

原创程序和网页代码采用 [MIT 许可](LICENSE)。yxl-lab 有权授权的原创影片、模型、美术、音乐和创作文字采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。转载或改编请保留署名、来源和许可链接，说明改动。第三方素材保留各自的许可，见[来源清单](THIRD_PARTY.md)。

建议署名为「[《一水长明》](https://yxl-lab.github.io/yishui-changming/)，yxl-lab，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)」。

系列作品　[琉璃不灭](https://yxl-lab.github.io/liuli-bumie/)　·　[山河初定](https://yxl-lab.github.io/shanhe-chuding/)
