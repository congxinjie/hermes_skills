#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量 OCR 示波器截图的测量栏，用于交叉校验人工读数。

依赖:
    pip install -i https://pypi.tuna.tsinghua.edu.cn/simple rapidocr-onnxruntime

用法:
    python ocr_scope.py <图片目录> [图片文件名...]
    python ocr_scope.py ~/wave                      # 目录下全部
    python ocr_scope.py ~/wave "实验一（1）.jpg"     # 指定几张

输出: 每张一行  "文件名 :: 识别文本 | 识别文本 | ..."

要点（别改）:
  * 裁切纵向 0.78–0.99 —— 示波器测量栏就在这一条，裁高了会把波形区噪声带进来
  * 放大 2 倍再 OCR —— 实测识别率从"勉强"到"基本全对"
  * 只做校验，不做首次提取 —— FFT 光标频率常漏认，细体 "?" 会认成 n / ？
"""
import os
import sys

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR


def main():
    d = sys.argv[1]
    want = sys.argv[2:]
    files = want if want else sorted(os.listdir(d))
    ocr = RapidOCR()
    for fn in files:
        p = os.path.join(d, fn)
        if not os.path.isfile(p):
            continue
        im = Image.open(p).convert("RGB")
        w, h = im.size
        crop = im.crop((0, int(h * 0.78), w, int(h * 0.99)))
        crop = crop.resize((w * 2, crop.size[1] * 2), Image.LANCZOS)
        res, _ = ocr(np.array(crop))
        txt = " | ".join(r[1] for r in (res or []))
        print(f"{fn} :: {txt}")


if __name__ == "__main__":
    main()
