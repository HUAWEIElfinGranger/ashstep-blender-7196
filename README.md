# 影留半步　AshStep 1.1

**人物技能试作　·　12 秒　·　四镜　·　Blender 5.0.0**  
月下的漆桥上，守卫仍朝着灯前的刺客。灯下那个人已经开始化成青灰。第一点火星却从守卫的背甲上亮起。

[观看或下载成片](07_output/AshStep.mp4)　·　[打开源工程](01_project/AshStep.blend)　·　[分镜表](shotlist.csv)　·　[特效及试改](effects.md)　·　[验证](TESTS.md)　·　[授权](rights.md)

![抵甲瞬间，原地残影仍在](04_render/SH02/Ash_0112.png)

## 本版修订

重排了刺客肩、肘、腕和重心的动作，留出短刀转向的空间。守卫屈膝时抬头并外展持枪臂。两段刀光按新轨迹生成。可先在第 97、161、180、235、257、263 帧检查斗笠、护臂与握枪姿势。第 112 帧仍是刀尖首次触及背甲的时刻。

## 先看第二镜

每行都是 3 秒。小样为 640×360 静音 H.264。联系表由左到右为首帧、第 36 帧及尾帧。同帧图依次是原帧、重新渲染、视频解码。

| 镜头 | 时间轴 | 表演 | 预览 |
|---|---|---|---|
| SH01 | 1–72 | 伏身 · 站位与灯影 | [小样](08_preview/SH01/proxy.mp4)　[联系表](08_preview/SH01/contact.png)　[第 34 帧](08_preview/SH01/match.png) |
| SH02 | 73–144 | 离位 · 抵甲 · 灰散 | [小样](08_preview/SH02/proxy.mp4)　[联系表](08_preview/SH02/contact.png)　[第 112 帧](08_preview/SH02/match.png) |
| SH03 | 145–216 | 抽刃 · 卸力 | [小样](08_preview/SH03/proxy.mp4)　[联系表](08_preview/SH03/contact.png)　[第 170 帧](08_preview/SH03/match.png) |
| SH04 | 217–288 | 退步 · 熄灯前 | [小样](08_preview/SH04/proxy.mp4)　[联系表](08_preview/SH04/contact.png)　[第 264 帧](08_preview/SH04/match.png) |

![91 帧离位前、92 帧移位、132 帧消尽](08_preview/blink.png)

## 三分钟核验

1. 选择本次提交的完整 ZIP 或克隆仓库。解压进入含本页的目录。仅查看可先下载成片或源工程。视频预览若受浏览器限制，请用下载原文件功能。
2. 用 Blender **5.0.0** 打开 01_project 下的 AshStep.blend。无需联网、链接库、额外插件或开启自动执行。默认停在第 112 帧，Shift+左箭头回到开头，空格播放。以渲染或成片核对发光与透明效果。机器较慢时按左右键单步。文件菜单的外部数据检查可核对引用情况。
3. 对照 91、92、112、132 四帧。关闭四组 FX 的渲染开关后检查短刃与接缝。在副本里单改 CTRL.Skill 的 Dissolve 曲线，观察旧影和灰烬一起移动消散边界。依据 [动作说明](effects.md) 还原。
4. 如需批量重渲或替换剪辑，见 [合片说明](05_edit/EDIT.md)。先在未改动的包上运行 [文件检查](check_files.py) 和 [场景检查](verify.py)、[动作接触检查](verify_contacts.py)。新结果存到其他目录。

## 交付范围

本件按 1–288 帧、24 fps、1280×720 制作。母帧在 04_render 的四个分镜目录，每张为 RGB 每通道 16 位 PNG。工程使用米制、比例 1、Cycles 24 采样上限、AgX。四个 SH 标记绑定 CAM.01–04，CUE 标记供跳转。无外部后期。详见 [资产](02_assets/INTERNAL.md)、[缓存](03_cache/NO_CACHE.md)、[静音](06_audio/SILENT.md) 和 [版本清单](manifest.json)。

本单为单件试作，文件的委托使用范围及 AI 辅助披露见 [权属链](rights.md)、[第三方清单](third_party.csv) 与 [附件 A](annex.md)。校验值见 [SHA256SUMS.txt](SHA256SUMS.txt)。
