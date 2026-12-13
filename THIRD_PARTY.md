# 《一水长明》署名与素材来源

## 转载与改编

原创制作脚本、着色器和网站代码采用 [MIT 许可](LICENSE)。在 yxl-lab 有权授权的范围内，原创影片、三维场景、动画、美术、配乐、音效与创作文字采用 [CC BY 4.0 国际许可](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。转载或改编时请保留作品名、作者、来源和许可链接，并说明所作修改。

> [《一水长明》](https://yxl-lab.github.io/yishui-changming/) · yxl-lab · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

上述许可不覆盖第三方原始采样、语音模型、字体软件、制作工具及参考文献中的文字和图版。它们各自保留原有许可与权利声明。

## 画面与史料

影片用 Blender 搭建园林与遗址场景，以 Metal 渲染水面、倒影和灯光，使用 Codex 辅助编程与制作。福海三岛与临水亭台参考圆明园遗址公园的[蓬岛瑶台](https://www.yuanmingyuanpark.cn/cgll/zyjd/ymy/fhjq/201101/t20110105_231469.html)和[方壶胜境](https://www.yuanmingyuanpark.cn/cgll/zyjd/ymy/fhjq/201101/t20110105_231470.html)介绍。西洋楼取材于故宫博物院藏[《圆明园长春园图》](https://www.dpm.org.cn/ancient/yuanmingqing/160017.html)。历史年月参照[北京市政府的圆明园遗址公园介绍](https://www.beijing.gov.cn/renwen/rwzyd/qxdw/myhdlzqzh/ymyyzhgy/202309/t20230921_3263781.html)。

为便于同框观赏，模型压缩了庭院间距，将海晏堂朝西的主立面转向南。片尾的石柱、残拱和断面也按镜头构图推演。画面仅供艺术欣赏，不宜作为原址测绘或考古复原依据。

## 声音与字体

- **合成旁白**　十一段中文旁白使用 [Qwen3-TTS CustomVoice](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice) 的 Dylan 预设男声，在本机通过 [MLX 社区 4 位量化版](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit/tree/f35faf19b0cc2160865af64ecf0f22f83d335135) 生成，再分句选取和剪辑。未使用真人参考录音，未分发模型权重。版本与文件校验值见[模型清单](production/film/voice/model.json)，另附 [Apache 2.0 许可文本](production/film/voice/APACHE-2.0.txt)。
- **器乐与环境声**　旋律与编配为本片原创。越南筝、竖琴、笛管与弦乐的单音采样来自 Versilian Studios 的 [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 和 [VCSL](https://versilian-studios.com/vcsl/)，均按 CC0 提供。[采样清单](production/film/sound/notes.json)记录了 44 个音频文件的来源和版本。湖水、风、鸟鸣、桨声、喷泉和钟铃由程序合成。
- **片名与字幕**　片名用 [Ma Shan Zheng](https://github.com/googlefonts/mashanzheng) 排印，字体作者为 The Ma Shan Zheng Project Authors，采用 SIL Open Font License 1.1。片尾和画面字幕使用 macOS 宋体。匾额用 STHeiti Medium 排版后转为三维网格。项目未随附系统字体文件。
