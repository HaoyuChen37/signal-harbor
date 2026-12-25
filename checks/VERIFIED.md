# 信号港 · 复验记录

## 运行环境

Linux x86_64，Python 3.12.3，ffprobe 6.1.1，Blender 4.5.18 LTS（4b433dc91dcc）。使用 CPU，单次 Blender 进程分配两个线程。工作目录是本仓库根目录。

## 命令

```sh
python3 checks/verify.py
```

## 标准输出

```text
ENV Linux x86_64 Python 3.12.3 ffprobe 6.1.1-3ubuntu5
PACKAGE files=14 matched=14 sha256=a75b8904a961e3460988ec4a43a08a11c6d1ea82bf2f09b725cd27a1db15d402
VIDEO h264 1280x720 fps=24/1 frames=216 seconds=9.000000 stills=5
CHECK Blender=4.5.18 LTS objects=180 materials=26 cameras=7 external=0 active=60 passive=1 cache=19..216
CHECK frame=169 red=0.02 blue=8.02 beacon=0.02
CHECK packed active=60 counts=6/27/27 N45=171 S45=164 lamps=8.02/8.02/8.02 max_delta=0
CHECK intact active=60 counts=6/27/27 N45=171 S45=164 lamps=8.02/8.02/8.02 max_delta=0
CHECK rest active=60 counts=0/0/0 N45=None S45=None lamps=0.02/0.02/0.02 max_delta=0
CHECK fork active=59 counts=5/27/27 N45=194 S45=189 lamps=8.02/8.02/8.02 max_delta=0
CHECK gap active=58 counts=4/0/0 N45=None S45=None lamps=0.02/0.02/0.02 max_delta=0
CHECK north active=58 counts=6/12/27 N45=None S45=164 lamps=0.02/8.02/0.02 max_delta=0
CHECK south active=58 counts=6/27/12 N45=172 S45=None lamps=8.02/0.02/0.02 max_delta=0
PASS all
```

## 如何阅读

- 第一轮读取已打包缓存。其余六轮各自新开进程，释放缓存，原样或改变一个条件后，重新烘焙第 19 至 216 帧。
- `counts` 的顺序是入口、北路、南路。记录每块牌的局部上方向与世界正 Z 的夹角首次达到 45° 的帧。北路和南路末牌分别记为 `N45`、`S45`，未达到记为 `None`。
- `lamps` 为末帧的红灯、蓝灯、塔灯发光强度。检查时还要确认三盏灯的驱动仍分别读取相应末牌的世界坐标高度。
- `max_delta` 为本次测量与[逐牌记录](../SignalHarbor/crossings.csv)间最大的绝对帧差，只比较存在倾倒帧的牌。未发生倾倒及移除的对象单独核对。
- [检查入口](verify.py)逐份核验压缩包、校验表和展开文件，以 ffprobe 解码计帧，再调用[场景测量程序](scene.py)。[练习说明](../SignalHarbor/CHALLENGE.md)给出人工验证时的判分方式。

## 从工程复渲第 169 帧

以下可选检查使用 Cycles CPU 渲染默认第 169 帧，再用 FFmpeg 解码成 RGB24，比较两份未压缩的像素排列。临时图片随检查结束清理。可用 `--frame` 改成其他四个关键帧。不同平台和降噪器可能带来像素差异。

```sh
python3 checks/render_check.py
```

```text
RGB frame=169 channels=2764800 different=0 maximum=0 mean=0.000000
REFERENCE d08292e1fe6665e226d8cb8029b58d06ee3c0c9e12319628d76764d896c94a16
RENDERED  d08292e1fe6665e226d8cb8029b58d06ee3c0c9e12319628d76764d896c94a16
```
