# 一水长明 · 声音工程

`ME.wav` 是 120 秒无对白混合轨。所有 WAV 分轨从 0 秒开始，采用 48 kHz 双声道 32 位浮点格式。正片旁白与人声闪避由视频总混负责。

| 分轨 | 声音 |
| --- | --- |
| 01_Silk.wav | 越南筝与竖琴，拨弦、滑音和揉弦 |
| 02_Breath.wav | 长笛与低音竖笛，延迟入音、倚音与连奏 |
| 03_Strings.wav | 大提琴、中提琴与小提琴组 |
| 04_Water.wav | 湖水、鸟鸣、风、船桨、脚步、喷泉、铃钟与夜虫 |

旋律以 G、D、E、A、G 五个音起句。画舫驶出时弦乐展开，三岛出现时笛声将原句抬高八度。黄昏的拨弦在最后一个音前中断，98 至 107 秒间仅保留风声和很轻的低弦。镜头回到今天，湖水和鸟声引回开头的旋律。

## 重建

从 `production/film/` 运行。首次获取采样后，全部制作步骤都可离线完成。Python 依赖详见[制作工程](../../README.md)。

```bash
source env.sh
"$PY" sound/fetch.py
"$PY" sound/score.py
"$PY" sound/field.py
"$PY" sound/master.py
"$PY" sound/verify.py
```

分轨已带各自的空间和滤波处理。生成的 `master.json` 记录各轨增益曲线、拨弦附加增益、总线增益、逐秒均方根与 EBU R128 测量。曲线按秒与分贝交替排列，分贝值线性插值。重新运行 `master.py` 只更新总线和测量结果。

## 采样来源

旋律与编配为本片原创。乐器单音来自 Versilian Studios 公开的 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) 和 [VCSL](https://github.com/sgossner/VCSL)。[清单](notes.json) 保留仓库、修订版本、路径、字节数与 Git blob SHA，公开源码未打包这 44 个采样。已有采样可放入 `sound/samples/` 并运行 `"$PY" sound/fetch.py --check` 验证。相关许可见[第三方说明](../../../THIRD_PARTY.md)。环境与拟音由 [field.py](field.py) 合成。
