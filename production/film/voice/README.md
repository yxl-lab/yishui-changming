# 《一水长明》旁白

[11 条入选音频](takes/) · [台词与情绪提示](score.py) · [声音时间表](timeline.tsv) · [19 条字幕](zh.srt)

旁白由本地 Qwen3-TTS 1.7B CustomVoice 的内置男声 Dylan 合成，未使用真人参考录音。`dylan` 保留模型默认的北京口音，`dylan_cn` 沿用同一音色并指定普通话语言码。两种读法均可能留有合成语音的痕迹。

## 用入选原声重建

从 `production/film/` 执行。剪辑依赖 NumPy 和 SciPy，校验只需 Python 标准库。

```bash
source env.sh
"$PY" voice/edit.py
"$PY" voice/verify.py
```

脚本生成 120 秒的 `DX.wav`，格式为 48 kHz 单声道 16 位 PCM，并同步更新字幕及时间表。它使用 24 kHz 单声道浮点原声，保留音高和语速。在「十月」后增加 0.57 秒停顿，保留「英法联军」前的自然换气。

[剪辑参数](selection.json) 保存各句的文件名、SHA-256 摘要、原始文字、语气指令、种子和温度。`segments` 按顺序列出保留的原声区间。起点为 `null` 时，第二个数为插入的静音秒数。`breaks` 是相对于该句入点的字幕换行时间。`at` 指定开口位置，未指定时取允许时间窗的中间。更换录音后请检查剪辑点和字幕，再更新对应的 SHA-256 摘要。

## 可选补录

只在需要重新合成声音时准备模型。在 Apple 芯片 Mac 的独立 Python 3.12 环境中安装 MLX Audio 0.6.10、MLX 0.32.5、Transformers 5.27.1 以及本项目的 NumPy 和 SciPy。按 [模型清单](model.json) 的版本和目录结构，将 [MLX 4 位模型](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit) 放入 `voice/.local/model/`。脚本离线读取本机文件，仓库不含模型权重。

```bash
"$PY" voice/record.py new_take --voices dylan --cues EJ --seed 7721 --temperature .69
```

以上命令创建 `voice/new_take/`，录制 E、J 两句备选。种子对应原始试录批次，同样设置下仍可能因批次顺序、硬件和软件版本不同而有差异。完全复用原有声音请使用随附的入选音频。语音模型的许可信息见 [Apache-2.0](APACHE-2.0.txt) 和[第三方说明](../../../THIRD_PARTY.md)。
