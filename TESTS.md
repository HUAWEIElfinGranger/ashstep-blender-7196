# 本版复测记录

2026-12-28，Windows x64 NT 10.0.26300.0。原版 Blender 5.0.0，构建 a37564c4df7a。核对工具为 CPython 3.12.14 和 FFmpeg 7.1 essentials。以下命令从解压后的包根运行。原始输出摘取命令实际返回的行，省略机器路径与速度。可在没有 GPU 的机器复核源文件。

## 1　源工程、动作、技能

```sh
blender -b 01_project/AshStep.blend --disable-autoexec --python-exit-code 1 -P verify.py
```

```text
ASH Blender 5.0.0 external=0 libraries=0 scripts=0 cameras=4 1280x720 RGB16 24fps Cycles24 AgX
ASH Vesper bones=25 skin=9296 sleeve=208 blended=96
ASH Warden bones=15 skin=11202 sleeve=208 blended=96
ASH frames=288 camera_errors=0 socket_max_mm=0.000000 snapshot_max_mm=0.000000
ASH F91_X=-2.400 F92_X=1.000 fixed_echo=1 both_in_frame=21 min_dx_px=718.19
ASH F112_tip_seam_mm=0.000382 F112-145_peak_mm=0.89920 F132_hidden=1 random_seek=PASS
ASH wrist_tip_delta_mm=102.82 glint_delta_mm=97.45 shift_end=132->140 impact=112 PASS
ASH PASS
```

脚本依次检查时间轴与相机、角色权重、挂点、两条消散支路、原位网格和触发。从 1 到 288 顺序求值，再乱序跳帧。屏幕间距由离位时胸骨头端和移位后同名骨骼头端投影到摄影机计算。snapshot 是第 91 帧刺客主蒙皮和旧影对应网格的世界坐标最大差。数值按打印精度取舍。试转手腕及延后阈值只发生在内存，脚本退出不保存。请只使用后台命令执行。

## 2　画面与合片

```sh
ffmpeg -v error -i 07_output/AshStep.mp4 -progress pipe:1 -f null -
```

```text
frame=288
out_time=00:00:12.000000
dup_frames=0
drop_frames=0
progress=end
```

成片全长 RGB8 解码逐帧与对应原图的 8 位读数比较，平均绝对差 2.5099 / 255，最大单帧均差 3.4359 / 255 在第 92 帧。四个 proxy 逐个完整解码，每镜 72 帧、3 秒。视频为有损分发版，像素检查请用母帧。文件完整性另用 `python -I -B check_files.py` 核对 SHA-256、分镜首尾、预览映射、PNG 头和各数据块 CRC。

单独重开工程，乱序可定位关键帧。重新渲染下表七帧，按 RGB 每通道 16 位原码值统计与交付原帧的绝对差。成片母帧与此次重渲均使用 RTX 3080 Ti、OptiX、Cycles 自适应上限 24、降噪和 AgX Medium High Contrast。所有数据以 65535 为满量程。

| 帧 | 平均绝对差 | 最大单通道差 |
|---|---:|---:|
| 34 | 1.05912 | 182 |
| 91 | 1.62092 | 268 |
| 92 | 1.73672 | 219 |
| 112 | 1.73966 | 294 |
| 132 | 1.37370 | 199 |
| 170 | 1.35207 | 196 |
| 264 | 1.48306 | 249 |

在同机另建空路径，只复制源工程，用原厂启动、关闭自动脚本和 CPU 降噪另渲 112 帧，结果为 `RENDER 112 CAM.02 Ash_0112.png 3962573`。与 GPU 母帧的 8 位平均绝对差约 1.097 / 255。跨硬件与降噪器重渲会有微差。同机移目录测试不等于在另一台物理电脑实测。

## 3　制作中发现与修正

- 消散末段透明层叠产生暗斑。透明反弹上限调至 96，阈值到 1.28 时关闭残影本体，检查 92、112、132 帧与成片。
- 屈膝时护膝过低。调整屈膝高度与支撑脚姿，复查结尾。原始动作键在守卫骨架内。
- 交付 PNG 清除本地文件路径和自动文本元数据。288 张保留原始 IDAT 数据流，逐张对照。没有覆盖式修图。
- 独立修改 Dissolve 在第 112 帧的值到 0.82 并复渲，对应 [开关与试改对照](08_preview/skill.png)。再用源文件验证移后最后一个消散过渡键，命中不漂移。
