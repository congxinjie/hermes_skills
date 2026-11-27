#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
示波器截图 → 底部测量栏条带拼接（一次 vision_analyze 读 4~5 张的读数）

用途：用户丢来一堆示波器照片（波形图.zip），说「数据图片里也有，比如峰峰值」。
逐张调 vision 太贵；把每张的**底部测量栏**裁成条带、纵向拼成一张，一次读完。

用法：
    python scope_readings_montage.py <图片目录>            # 全量，每 5 张一张拼图
    python scope_readings_montage.py <图片目录> 34,35,36   # 只挑指定序号（sorted 后）

输出：/tmp/g00.png, /tmp/g05.png, ...（文件名 = 起始序号），
      每张拼图从上到下对应 sorted 后的连续 5 张。

视图中提问模板（照抄给 vision_analyze）：
    「N 条测量栏。逐条读出：测量项名称+数值+单位、V/div 档位、时基、右侧频率读数。
      没有测量项就说"仅档位"。」

要点：
  · 裁切带 0.78~0.99 —— 测量栏在屏幕最下方；0.56~0.76 那条是波形区，裁了没用
  · 宽 1500~1600px 足够看清数字，再大只是浪费 token
  · 同一张拼图里条带顺序 = sorted(files) 顺序，读回来的结果按这个顺序对号入座
"""
import os
import sys

from PIL import Image

TOP, BOT = 0.78, 0.99          # 裁切带（纵向比例）
WIDTH = 1550                   # 输出宽度
PER_SHEET = 5                  # 每张拼图放几条
OUTDIR = "/tmp"


def strip(path: str) -> Image.Image:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    box = (0, int(h * TOP), w, int(h * BOT))
    s = im.crop(box)
    return s.resize((WIDTH, int(WIDTH * (BOT - TOP) * h / w)), Image.LANCZOS)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    d = sys.argv[1]
    files = sorted(f for f in os.listdir(d)
                   if os.path.splitext(f)[1].lower() in (".jpg", ".jpeg", ".png", ".bmp"))

    if len(sys.argv) > 2:
        want = [int(x) for x in sys.argv[2].split(",")]
        picked = [(i, files[i]) for i in want if 0 <= i < len(files)]
    else:
        picked = list(enumerate(files))

    print("图片总数 %d，本次处理 %d 张" % (len(files), len(picked)))
    for gi in range(0, len(picked), PER_SHEET):
        part = picked[gi:gi + PER_SHEET]
        strips = [(i, strip(os.path.join(d, f))) for i, f in part]
        H = sum(s.size[1] for _, s in strips)
        canvas = Image.new("RGB", (WIDTH, H), (255, 255, 255))
        y = 0
        for _, s in strips:
            canvas.paste(s, (0, y))
            y += s.size[1]
        out = os.path.join(OUTDIR, "g%02d.png" % part[0][0])
        canvas.save(out)
        print(out, "-> 对应序号", [i for i, _ in part])
        for i, f in part:
            print("      #%d %s" % (i, f))


if __name__ == "__main__":
    main()
