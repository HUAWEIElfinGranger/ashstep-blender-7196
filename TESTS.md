# 第 1.1 版复测记录

2026-12-28，Windows x64 NT 10.0.26300.0。原版 Blender 5.0.0，构建 a37564c4df7a。核对工具为 CPython 3.12.14 和 FFmpeg 7.1 essentials。以下命令从解压后的包根运行。原始输出摘取命令实际返回的行，省略机器路径与速度。可在没有 GPU 的机器复核源文件。

## 1　源工程、动作、技能

```sh
blender -b 01_project/AshStep.blend --disable-autoexec --python-exit-code 1 -P verify.py
```

```text
ASH Blender 5.0.0 external=0 libraries=0 scripts=0 cameras=4 1280x720 RGB16 24fps Cycles24 AgX
ASH Vesper bones=25 skin=9296 sleeve=208 blended=96
ASH Warden bones=15 skin=10872 sleeve=208 blended=96
ASH frames=288 camera_errors=0 socket_max_mm=0.000000 snapshot_max_mm=0.000000
ASH F91_X=-2.400 F92_X=1.000 fixed_echo=1 both_in_frame=21 min_dx_px=716.24
ASH F112_tip_seam_mm=0.000290 F112-145_peak_mm=0.00081 F132_hidden=1 random_seek=PASS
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

成片全长 RGB8 解码逐帧与对应原图的 8 位读数比较，平均绝对差 2.5656 / 255，最大单帧均差 3.4193 / 255 在第 92 帧。四个 proxy 逐个完整解码，每镜 72 帧、3 秒。视频为有损分发版，像素检查请用母帧。文件完整性另用 `python -I -B check_files.py` 核对 SHA-256、分镜首尾、预览映射、PNG 头和各数据块 CRC。

单独重开工程，乱序可定位关键帧。重新渲染下表七帧，按 RGB 每通道 16 位原码值统计与交付原帧的绝对差。成片母帧与此次重渲均使用 RTX 3080 Ti、OptiX、Cycles 自适应上限 24、降噪和 AgX Medium High Contrast。所有数据以 65535 为满量程。

| 帧 | 平均绝对差 | 最大单通道差 |
|---|---:|---:|
| 34 | 1.07921 | 164 |
| 91 | 1.68024 | 331 |
| 92 | 1.78512 | 288 |
| 112 | 1.75424 | 378 |
| 132 | 1.40305 | 386 |
| 170 | 1.45552 | 174 |
| 264 | 1.55903 | 363 |

在同机另建空路径，只复制源工程，用原厂启动、关闭自动脚本和 CPU 降噪另渲 112 帧，结果为 `RENDER 112 CAM.02 Ash_0112.png 3967710`。与 GPU 母帧的 8 位平均绝对差约 1.043 / 255。跨硬件与降噪器重渲会有微差。同机移目录测试不等于在另一台物理电脑实测。

## 3　制作中发现与修正

- 消散末段透明层叠产生暗斑。透明反弹上限调至 96，阈值到 1.28 时关闭残影本体，检查 92、112、132 帧与成片。
- 屈膝时护膝过低。调整屈膝高度与支撑脚姿，复查结尾。原始动作键在守卫骨架内。
- 交付 PNG 清除本地文件路径和自动文本元数据。288 张保留原始 IDAT 数据流，逐张对照。没有覆盖式修图。
- 独立修改 Dissolve 在第 112 帧的值到 0.82 并复渲，对应 [开关与试改对照](08_preview/skill.png)。再用源文件验证移后最后一个消散过渡键，命中不漂移。

## 4　角色、道具与运动复验

```sh
blender -b 01_project/AshStep.blend --disable-autoexec --python-exit-code 1 -P verify_contacts.py
```

```text
CONTACT frames=288 groups=46 unexpected_pairs_by_frame=0 floor_min_mm=0.338
CONTACT blade_armour=112-145 grip_frames=288
MOTION max_step_mm elbow=83.9 blade_socket=96.0 tip=133.9 exempt=91->92
CONTACT PASS
```

按 24 fps 在第 1 至 288 帧求值，检查蒙皮后的四肢、头部与帽檐、两件袖口、布带、披风、刀身、刀柄和长枪等共 46 组网格。以世界空间包围盒排除远离的组，用 BVH 检查剩余各组间三角面相交。相邻关节、衣物缝合、连接件与握持按脚本内列明的设计关系处理。刀身只允许在 112 至 145 帧接触守卫胸背甲组。另查最低点与桥面、双肘及刀的帧间位移。91 到 92 的瞬移只豁免位移限制。

此检查覆盖成片整帧的指定实体组。它不检查组内装饰片、发光粒子、相机投影重叠或两帧之间连续时间的碰撞。更改拓扑、拆组或切点后，应先核准映射与时序再使用脚本。

| 原先相交的部位 | 1.0 帧数 | 1.1 帧数 |
|---|---:|---:|
| 持刀手与右腿甲 | 47 | 0 |
| 刀刃与右腿 | 11 | 0 |
| 刀刃与斗笠 | 13 | 0 |
| 刀柄与斗笠 | 8 | 0 |
| 刀刃与左上臂 | 66 | 0 |
| 刀刃与左前臂 | 53 | 0 |
| 守卫头部与左前臂 | 59 | 0 |
| 守卫头部与左上臂 | 59 | 0 |
| 预定刀尖触甲 | 34 | 34 |

第 1.1 版调整了肩肘控制方向、手腕旋转、持刀半径、握把末端、收刀步法、护甲间距、持枪姿态和机位。主角色保留逐帧姿势，刀光的两段余迹重新采样。首次连渲末段发现金属材质异常变暗，关闭数据复用后重渲 264–288 帧，重新合片并复查。本版随包渲染脚本默认关闭数据复用。
