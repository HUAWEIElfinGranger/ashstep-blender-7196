# 合成与编码

原生合成图在源工程的 Finish | Moon glass。Render Layers 的 Image 进 Fog Glow，再进组输出，阈值 1.34，尺寸 0.30，强度 0.57。纸灯亮度在场景内衰减。没有另行调色、字体、外部非编、字幕、音频或补帧。母帧保留 Blender 的 AgX 显示变换。

[分镜表](../shotlist.csv) 是剪辑表。时间码从 00:00:00:00 起，出点不含该帧。第 1 帧对应视频序号 0。第 73、145、217 帧为三处直切。按分镜表顺排 PNG，用 FFmpeg 7.1 的 libx264 编码成 H.264、24 fps、BT.709、有限范围 yuv420p，CRF 15，关键帧对齐切点，启用 faststart。逐镜小样为 640×360、CRF 26。

在包根运行，输出写入相邻新目录。下列路径可替换成自己的空目录。不要将新结果写到原交付文件之上。

```sh
python -I -B 05_edit/assemble.py --out ../Review
blender -b 01_project/AshStep.blend --disable-autoexec --python-exit-code 1 -P 05_edit/render.py -- 112 112 ../OneFrame
```

第一条用已交母帧重建成片、小样和联系表，FFmpeg 需在 PATH 中，或加 `--ffmpeg` 指定其程序路径。第二条单帧默认 CPU。全片重渲把两个帧号改为 `1 288`。如具备可用的 NVIDIA OptiX 设备，可在命令末尾加 `OPTIX` 使用列出的首个设备。把新渲染的根目录作为第一条的 `--render` 参数即可合片。两个脚本均不会回写源工程。批量工具按镜号独立分目录，工程内默认的相对输出前缀指向第二镜，适合手动检查 112 帧。合片只需原图，手动重渲时请先备份原交付。

每镜 match.png 左、中、右依次取自母帧、副本重渲和成片解码。它与两张技能对照图是本次验收记录，合片脚本不会重写这些核对图。
