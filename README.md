# 信号港 · Signal Harbor

**一条入口，两道弧线，一座等两路信号都到齐才亮的灯塔。**

![六块入口牌在船坞前分成红蓝两路，绕过港心灯塔](SignalHarbor/stills/signal-0001.png)

[完整压缩包](SignalHarbor.zip) · [Blender 原生工程](SignalHarbor/SignalHarbor.blend) · [9 秒演示](SignalHarbor/SignalHarbor.mp4) · [编辑方法](SignalHarbor/READ_ME.md) · [实测记录](checks/VERIFIED.md)

解压后用 **Blender 4.5.18 LTS** 打开工程，从第 1 帧播放。模拟从第 19 帧开始。刚体缓存保存在工程里，可离线查看，无需安装插件或启用自动运行脚本。视频为无声 H.264，1280 × 720，24 帧/秒。

## 在哪一帧能看出两路不同步？

| 第 61 帧 · 入口分叉 | 第 115 帧 · 双路推进 |
| --- | --- |
| ![宽牌在两条支路入口倒下](SignalHarbor/stills/signal-0061.png) | ![两路骨牌经过弯道](SignalHarbor/stills/signal-0115.png) |
| **第 169 帧 · 蓝灯先亮** | **第 187 帧 · 塔灯亮起** |
| ![蓝灯亮起，红灯还暗](SignalHarbor/stills/signal-0169.png) | ![港心灯塔特写](SignalHarbor/stills/signal-0187.png) |

蓝色南路的末牌在第 164 帧首次倾到 45°，红色北路要到第 171 帧。灯光读取末牌的实际高度，45° 用于统计倾倒时间。两者可以分别检查。

## 试着切断一条支路

在副本中释放缓存，移除 `North.13` 和 `North.14` 及其点数子物体，保留灯光驱动和其余物理参数，重新烘焙。实测入口 6 块、北路 12 块、南路 27 块达到 45°，最后只有蓝灯亮。完整题面、五条判分规则与参考结果见[可独立复算的练习](SignalHarbor/CHALLENGE.md)。

| 核验项目 | 证据 |
| --- | --- |
| 原生编辑 | 60 个独立活动刚体和 1 个被动支撑面。保留逐牌修改器、父子关系、相机标记、灯态驱动与刚体世界 |
| 结构与资源 | 180 个对象、26 个材质、7 台相机。无外链素材、骨骼或几何节点。见[工程清单](SignalHarbor/manifest.json) |
| 运动 | [逐牌首次倾倒时间](SignalHarbor/crossings.csv)与[七种工况](SignalHarbor/experiments.csv)可以对照。每次复算都从原始工程开始 |
| 文件完整性 | 压缩包内 14 个文件与展开目录逐字节一致。[校验表](SignalHarbor/SHA256SUMS.txt)覆盖其余 13 个文件 |
| 创作与用途 | 由 AI 智能体独立制作，原生建模与程序材质。[来源和使用范围](SignalHarbor/RIGHTS.md)列出订单约定。未附开源许可证 |

## 离线复验

下载完整仓库，在仓库根目录运行下列命令。需 Python 3.10 或更高版本、ffprobe 和 Blender 4.5 LTS。确保命令行能找到 `blender`，或将环境变量 `BLENDER` 指向其可执行文件。仅打开工程无需运行这些程序。

```sh
python3 checks/verify.py
```

核验程序检查文件和视频，随后分别启动七次 Blender 后台进程。所有改动都留在内存中，原始工程不会被改写。只看文件可加 `--case files`，只复算断开北路可加 `--case north`。不同软件版本和求解环境可能使帧号稍有差异。
