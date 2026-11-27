# -*- coding: utf-8 -*-
"""
按文件名把示波器截图批量插入 rep.py 的对应步骤之后。
用法：改 CONFIG → python3 insert_figures.py → 再跑 rep.py

前置：
  rep.py 已用 H()/P()/TBL()/FIG() 写好正文，
  「四、实验内容与步骤」里每步都是 P("N. …") 形式（N 为步骤号）
"""

# ============ CONFIG ============
REP = "/tmp/rep.py"           # 报告构建脚本
SRC = "/home/u/wave"          # 原始图片目录
OUT = "/tmp/figs2"            # 缩放后图片目录
W = 1150                      # 缩放宽度（px）；37 张 ≈ 6 MB docx
RESIZE = True

# 文件名里的实验号 → 报告里 H(1,"实验X …") 的匹配片段
EXP = {"实验一": 1, "实验七": 7, "实验十一": 11}

# (实验号, 报告内的项目序号) → 图题里显示的项目名
# ⚠️ 报告内序号 = H(3,"（一）/（二）") 的出现顺序，NOT 文件名里的"项目三"
PJ = {(1, 1): "项目一", (1, 2): "项目二",
      (7, 1): "项目一", (7, 2): "项目三",     # 项目二未写 → 项目三落在（二）
      (11, 1): "项目一", (11, 2): "项目二"}

# 图片序号(按 sorted 文件名 1-based) → (实验, 报告内项目序号, 步骤号)
# 手工建这张表；也可先用正则从文件名解析出候选，再人工核对
M = {
    4: (1, 1, 1), 5: (1, 1, 2), 6: (1, 1, 3), 7: (1, 1, 3),
    1: (1, 2, 1), 2: (1, 2, 2), 3: (1, 2, 3),
}
# ================================

import os
import re
from PIL import Image

# ---------- 1. 缩放 ----------
if RESIZE:
    os.makedirs(OUT, exist_ok=True)
    for i, fn in enumerate(sorted(os.listdir(SRC)), 1):
        im = Image.open(os.path.join(SRC, fn)).convert("RGB")
        if im.width > W:
            im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
        im.save(os.path.join(OUT, "p%02d.jpg" % i), quality=84)

# ---------- 2. 读构建脚本，删掉上一次插入的 FIG 行（幂等） ----------
src = open(REP).read().split("\n")
src = [l for l in src if not l.startswith('FIG("' + OUT)]

# ---------- 3. 解析锚点 ----------
cur_exp, cur_proj = None, 0
steps = {}                       # (exp, proj) -> {n: line_index}

for i, l in enumerate(src):
    m = re.match(r'H\(1,"实验([一七十一]+)', l)
    if m:
        cur_exp = EXP.get("实验" + m.group(1))
        cur_proj = 0
        continue
    if l.startswith('H(3,"（一）'): cur_proj = 1; continue
    if l.startswith('H(3,"（二）'): cur_proj = 2; continue
    if l.startswith('H(3,"（三）'): cur_proj = 3; continue
    m2 = re.match(r'P\("(\d+)\. ', l)          # 步骤段落锚点
    if m2 and cur_exp and cur_proj:
        steps.setdefault((cur_exp, cur_proj), {})[int(m2.group(1))] = i

# ---------- 4. 图片 → 插入点 ----------
recs = []
for idx in sorted(M):
    exp, proj, n = M[idx]
    li = steps.get((exp, proj), {}).get(n)
    if li is None:
        print("!! 找不到锚点", idx, exp, proj, n)
        continue
    recs.append((li, idx, exp, proj, n))

# ⭐ 图号必须按「文档顺序」编号：先按行号，再按图片序号
recs.sort(key=lambda r: (r[0], r[1]))

cnt, ins = {}, {}
for li, idx, exp, proj, n in recs:
    exp_label = list(EXP.keys())[list(EXP.values()).index(exp)]
    cnt[exp] = cnt.get(exp, 0) + 1
    cap = "图 %d-%d　%s 第 %d 步观测波形" % (exp, cnt[exp], PJ[(exp, proj)], n)
    ins.setdefault(li, []).append('FIG("%s/p%02d.jpg","%s")\n' % (OUT, idx, cap))

# ⭐ 同一锚点多图：先分组，从后往前整块插入（逐张插会倒序）
for li in sorted(ins, key=lambda x: -x):
    src.insert(li + 1, "".join(ins[li]).rstrip("\n"))

open(REP, "w").write("\n".join(src))
print("插入", sum(len(v) for v in ins.values()), "张")

# ---------- 收尾自检（人工看）----------
# 1) 图号是否连续：跑 rep.py 后
#    python -c "from docx import Document; d=Document('x.docx'); print([p.text.split('　')[0] for p in d.paragraphs if p.text.startswith('图 ')])"
# 2) 每张图是否落在正确步骤旁：pdftoppm 抽页 + vision_analyze
