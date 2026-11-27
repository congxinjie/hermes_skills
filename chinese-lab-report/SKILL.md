---
name: chinese-lab-report
description: "Use when writing a Chinese course lab report (.docx)."
version: 1.0.0
author: hermes-curator
license: CC-BY-4.0
metadata:
  hermes:
    tags: [实验报告, lab-report, docx, python-docx, 三线表, 通信原理, 中文排版]
    related_skills: [docx, comm-principles-waveforms, scientific-modeling-report]
---

# 中文课程实验报告（.docx 生成）

学生课程实验报告：`通信原理`、`物理实验`、`电子线路` 这类**有指导书 + 有示波器实测数据**的实验课。
产物是一份 Word（可另出 PDF），结构固定、格式被老师卡得很死。

## When to Use

- 「现在要开始写实验报告」，并给出**实验编号 + 每个实验写到哪几个实验项目**
- 用户附上**指导书 PDF**（实验平台说明书）
- 用户附上**示波器截图压缩包**（波形图.zip）
- 交付要求出现：A4、宋体小四、1.5 倍行距、黑体标题、三线表、页码

## 第 0 步：先锁定「范围」——这是最容易返工的地方

老师/用户给的范围常常是这种句式：

```
实验一：抽样定理
   实验项目一、实验项目二的1，其余不作要求。
实验七：HDB3编译码（本实验涉及到位同步（实验十九）的知识）
   实验项目一、实验项目三，其余不作要求。
实验十一：BPSK调制解调（涉及到载波同步（实验二十一）、眼图（实验二十五）的知识）
   全部实验项目。
```

**必须做三件事，缺一件就是重写：**

| # | 动作 | 为什么 |
|---|------|--------|
| ① | 把「**其余不作要求**」的项目**从报告里彻底删掉** | 多写不算加分，反而说明没审题 |
| ② | 把「**全部实验项目**」的每个子项目都写进去 | 少写直接扣分 |
| ③ | 括号里点名的**跨实验知识点**必须单独成段展开 | 这是出题人埋的得分点 |

跨实验知识点的落法（实测被认可）：

| 主实验 | 关联实验 | 写到哪、怎么写 |
|--------|---------|--------------|
| HDB3 编译码 | 位同步（实验十九）| 原理节 + 分析节 + 思考题：解释**为什么用单极性码而非双极性码喂锁相环**（双极性码连 0 期无跳变 → 失锁）|
| BPSK | 载波同步（实验二十一）| 科斯塔斯环原理 + **0/π 相位模糊**的成因与 DBPSK 解法 |
| BPSK | 眼图（实验二十五）| 调 W1 为什么眼图会闭合（Δφ → 输出乘 cos Δφ → 判决余量下降）|
| 帧同步 | 时分复用（实验二十三）| 帧同步错位一格 → 所有支路数据错配 |

## 第 1 步：读指导书——先把 PDF 转文本再定位

```bash
pdftotext -layout "指导书.pdf" /tmp/lt.txt
grep -n "抽样定理\|HDB3 码型变换\|BPSK 调制及解调\|帧同步提取" /tmp/lt.txt   # 目录行号
grep -n "实验七 HDB3\|实验十一 BPSK\|实验二十二 帧同步" /tmp/lt.txt | awk -F: '$1>1000'   # 正文行号（跳过目录）
```

拿到行号后按段 `read_file(offset=..., limit=110)`，**只读用得到的实验**。

每份报告从指导书里固定摘这五项：**器材 / 连线 / 主控菜单设置 / 初始状态 / 步骤条目**。
这几项是老师核对"你到底做没做"的依据，要抄得准（端口号 `TH3`、拨码 `0011`、频率 `256K` 一个都不能错）。

## 第 2 步：报告骨架（8 节，一份都不能少）

```
一、实验目的      4 条左右，动词开头（掌握/观测/测量/分析）
二、实验原理      2–6 段，公式 + 物理解释；跨实验知识点放这里
三、实验器材      平台模块 + 仪器 + 连接线
四、实验内容与步骤  按实验项目分小节，每步「连线/设置/观测」写全
五、数据记录与处理  三线表（留空待填）+ 一句处理方法
六、结果分析      逐条对应步骤，讲"看到了什么 → 说明什么"
七、思考题        指导书原题 + 分「答：」段落作答
八、实验结论      一段总结，呼应实验目的
```

**一份 docx 装多个实验**（用户偏好：一个课程一次交付一份），每个实验用一级标题分章。

## 第 3 步：python-docx 排版（照抄 `templates/docx_helpers.py`）

格式硬指标（本用户已确认）：

| 项 | 值 |
|---|---|
| 纸张/页边距 | A4，左右 2.6 cm、上下 2.5 cm |
| 正文 | 宋体 + Times New Roman、小四(12pt)、**1.5 倍行距**、首行缩进 2 字符、两端对齐 |
| 一级标题 | 黑体三号(16pt) / 二级 黑体四号(14pt) / 三级 黑体小四(12pt) |
| 表格 | **三线表**，表头加粗、五号，无竖线 |
| 页码 | 页脚居中 `PAGE` 域 |

中文字体必须设 `eastAsia`，否则 LibreOffice/Word 回落成别的字体：

```python
r.font.name = "Times New Roman"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
```

### 三线表：只给「顶线 + 表头下线 + 底线」

```python
def bd(cell, top=False, bot=False):
    tcPr = cell._tc.get_or_add_tcPr()
    tcB = tcPr.find(qn("w:tcBorders"))
    if tcB is None:
        tcB = OxmlElement("w:tcBorders"); tcPr.append(tcB)
    for k, on in (("top", top), ("bottom", bot)):
        e = OxmlElement("w:" + k)
        e.set(qn("w:val"), "single" if on else "nil")
        e.set(qn("w:sz"), "12" if on else "0")
        tcB.append(e)
# 表头行 bd(top=True, bot=True)；最后一行 bd(bot=True)；其余 bd()（全 nil）
```

### 表格/图片**不许跨页拆开**

```python
t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))   # 表头跨页重复
for r in t.rows: r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))   # 行不拆分
# 表内除最后一行外全部 keep_with_next → 整表同页
if i < len(rows): p.paragraph_format.keep_with_next = True
# 表题、图片段落也要 keep_with_next，否则「表题在第 2 页、表格在第 3 页」
```

`t.autofit = False` 后**必须显式给列宽** `for c in t.columns: c.width = Cm(15.4/len(head))`，
否则列会塌陷成一列。

## 第 4 步：波形图（用户发 zip 时）

1. `unzip` 后 `ls -1 | sort` —— 文件名本身就编码了归属（`实验七项目三（2）-3.jpg`）
2. **不要按文件名猜内容写图题**。把截图拼成 2×2 九宫格（PIL + 红色编号），
   一次 `vision_analyze` 看 4 张，问"每张是时域还是 FFT？波形特征？屏幕读数？"
3. ⭐ **全部插入，不要替用户筛选**。我曾按"每观测点留 1 张、37 挑 10"交付，
   用户直接驳回：「**我要求你根据图片名把图片插入到报告的相应位置**」。
   → 默认全插；只有用户说"太多了"才筛。
4. 缩到 **1150–1400px** 宽再插入（原图 3000px 会让 docx 涨到 10 MB+；1150px × 37 张 ≈ 6 MB）
5. 图题写**能看见的东西**：`图 7-1　上为基带数据，下为 HDB3 编码输出，可见正负脉冲交替`
   —— 只描述实际看到的，不写"很好地验证了…"这种没依据的话。
   没逐张看图时用中性题 `图 7-3　项目三 第 2 步观测波形`（只陈述步骤，不陈述画面）

### 4.1 按文件名定位插入点

> 现成脚本：`templates/insert_figures.py`（改 CONFIG 里的 `M` 映射表即可，已内置幂等删除、
> 文档顺序编号、同锚点分组三处防坑）。下面是原理，第一次用建议直接抄模板。

文件名本身就是索引：`实验七项目三（2）-3.jpg` = 实验七 / 项目三 / 第 2 步（第 3 张）。

```python
# 图片序号 → (实验, 报告内的项目序号, 步骤号)
M = {4:(1,1,1), 5:(1,1,2), 12:(7,1,6), 13:(7,2,1), 31:(11,1,1), ...}
```

**报告内的项目序号必须在脚本里显式写死**：文件名写「项目三」，报告里可能是 `（二）`
（因为项目二按老师要求没写）。靠数字对齐会全错位。

锚点是正文里 `P("N. …")` 那一行 —— 所以第 2 步的步骤必须用 `1. 2. 3.` 前缀：

```python
cur_exp, cur_proj = None, 0
for i, l in enumerate(src):
    m = re.match(r'H\(1,"实验([一七十一]+)', l)   # 切实验
    if m: cur_exp = EXP["实验"+m.group(1)]; cur_proj = 0; continue
    if l.startswith('H(3,"（一）'): cur_proj = 1; continue
    if l.startswith('H(3,"（二）'): cur_proj = 2; continue
    m2 = re.match(r'P\("(\d+)\. ', l)              # 识别步骤锚点
    if m2 and cur_exp and cur_proj:
        steps[(cur_exp, cur_proj)][int(m2.group(1))] = i
```

### 4.2 ⭐⭐ 图号按「文档顺序」编号，不是按图片序号

踩过两次：① 图 7-9 印在图 7-8 **上面**；② 图 1-1 落到第 4 页、图 1-8 在第 2 页。
编号必须**排完位置后再编**：

```python
recs.sort(key=lambda r: (r[0], r[1]))        # 先按插入行号，再按图片序号
cnt = {}
for li, idx, exp, proj, n in recs:
    cnt[exp] = cnt.get(exp, 0) + 1
    cap = "图 %d-%d　%s 第 %d 步观测波形" % (exp, cnt[exp], PJ[(exp,proj)], n)
```

### 4.3 ⭐⭐ 同一锚点的多张图：先分组、整块插入

逐张 `insert` 会**倒序**（后插的在上面）。正确做法：

```python
ins.setdefault(li, []).append(txt)                    # 按锚点分组
for li in sorted(ins, key=lambda x: -x):              # 从后往前，索引不失效
    src.insert(li+1, "".join(ins[li]).rstrip("\n"))   # 整块拼好一次插入
```

```python
def FIG(path, cap, w=14.2):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True          # 图 + 图题不分离
    p.add_run().add_picture(path, width=Cm(w))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(cap); r.font.size = Pt(10.5)
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
```

## 第 4.5 步：从示波器截图里提取测量读数（用户说「数据图片里也有」）

插完图之后，用户常补一句：「**数据的话，图片中也有，比如峰峰值**」——
示波器屏幕底部那一行就是测量栏，峰-峰值 / 周期 / 平均值 / 频率全在里面。

### 一次读 4–5 张，别一张一张看

37 张逐张调 `vision_analyze` 太贵。把每张**底部测量栏**裁成条带、纵向拼成一张再读：

- 裁切带：**纵向 0.78–0.99**（`int(h*0.78)` → `int(h*0.99)`），宽度取满
- 缩放：宽 1500–1600 px
- 拼接：4–5 条纵向叠一张 → **37 张只需 8 次 vision 调用**

现成脚本：`scripts/scope_readings_montage.py`（用法 `python scope_readings_montage.py <图片目录> [34,35,36]`；
不给序号就全量；输出 `/tmp/gNN.png`，每张 5 条，并打印每条的序号↔文件名对应）。提问模板：

> 「5 条测量栏。逐条读出：测量项名称+数值+单位、V/div 档位、时基、右侧频率读数。」

### 能读到的四类数

| 位置 | 内容 | 例 |
|------|------|-----|
| 左下两行 | **测量项**：峰-峰值 / 周期 / 平均值 / 频率 | `峰-峰值 3.52V`、`频率 8.000kHz` |
| 中下 | **档位**：CH1/CH2 的 V/div | `CH1 2.00V　CH2 5.00V` |
| 中下 | **时基** | `M 25.0us` |
| 右下 | 触发源 + 光标频率 + 时间戳 | `CH1 ↕1.69V　8.53280kHz` / `2026年11月25日 08:59` |

FFT 截图换成：`FFT CH1 20.0dB | 500Hz(100kS/s) | 平顶窗 | 2.99999kHz`。
**窗函数是判据**：平顶窗 → 测幅度；汉宁窗 → 看频谱形状。

### ⚠️ 测量项可能整排是 `?`

实测 3 张「实验一项目二」全部显示 `频率 ?`、`峰-峰值 ?`、`平均值 ?`（未自动测量），
屏幕上只剩档位 `CH2 1.00V` 和 `31.9997kHz`。
→ 这类**明确写「测量项未测出，仅有档位」**，**绝不要用档位去换算 Vpp 冒充测量值**。

### 落表前先决定「写哪儿」

| 方案 | 适用 |
|------|------|
| **A. 独立附表**「示波器实测读数汇总」（图号 / 测量项 / 读数 / 档位 / 时基）| 最安全，推荐默认 |
| B. 图题里带读数 | `图 1-1　…（Vpp=3.92V，f=85.32kHz）`，省一张表 |
| C. 填进正文三线表 | 仅当**数值与表的物理量一一对应**时才用 |

B 和 C 都要先把「图号 ↔ 物理量」对好，否则数据挂错行。

## 第 4.6 步：OCR 交叉校验读数（reproducible，强烈建议）

肉眼读 37 张会错位（实测两次：1-9/1-10/1-11 整组错位、11-4~11-7 整体位移）。
OCR 能把"读错"变"可核"。

**装什么**：`tesseract` 装不了（`pkexec` 常无授权代理，超时），用免 root 的 rapidocr：

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple rapidocr-onnxruntime
# 直连 pypi 会 ReadTimeout，必须走国内镜像
```

**用法（关键：裁剪测量栏 + 放大 2 倍）**：

```python
from rapidocr_onnxruntime import RapidOCR
import numpy as np
from PIL import Image
ocr = RapidOCR()
im = Image.open(p).convert("RGB"); w, h = im.size
crop = im.crop((0, int(h*0.78), w, int(h*0.99)))          # 测量栏
res, _ = ocr(np.array(crop.resize((w*2, crop.size[1]*2))))  # 放大 2 倍显著提准
```

实测识别率：`峰-峰值 4.16V`、`平均值 -1.20mV`、`M-500us`、`CH2 -70.0uV`、时间戳 全对；
弱项是 **FFT 光标频率容易漏认**、细体 `?` 会认成 `n`／`？`。
→ OCR 用来**校验**，首次提取仍靠带图号标签的拼图（见上节）。

## 第 5 步：必须验证渲染，不能只看脚本跑通

```bash
soffice --headless --convert-to pdf --outdir ~ report.docx
pdfinfo report.pdf | grep -E "Pages|Page size"        # 确认 A4 + 页数
pdftotext -layout report.pdf /tmp/c.txt
python3 -c "
s=open('/tmp/c.txt').read().split('\f')
[print('page',i) for i,p in enumerate(s,1) if '表 1-1' in p or '图 1-1' in p]"
pdftoppm -f 3 -l 3 -r 90 -png report.pdf /tmp/p3      # 渲染成图
```

然后 `vision_analyze` 看那一页：**中文有没有豆腐块 / 表格有没有跨页 / 图题跟图有没有分开 / 行高是否被 1.5 倍行距撑爆**。

## 第 6 步：用户说「最好用 latex 写」→ 从同一份内容转 .tex

**不要重写内容**。内容已经是一串 `H()/P()/TBL()/FIG()` 调用，写个 parser 把它转成 LaTeX 即可，
docx 和 tex 两版永远同源。现成脚本：`templates/py2tex.py`（改 `IN/OUT` 路径就能跑）。

### 解析要点

```python
m = re.match(r'^(H|P|TBL|FIG)\((.*)\)\s*$', line.strip())
# H(1,"实验一…") 参数顺序可能反 → 用 isinstance(A[0], int) 判断
# P("…",ind=False,bold=True) 有关键字参数 → 别用 literal_eval 整串，只抠第一个字符串
m2 = re.match(r'^"((?:[^"\\]|\\.)*)"', a)
```

### 南理工毕业设计（论文）格式硬指标

| 项 | 值 |
|---|---|
| 纸张 / 页边距 | A4；**上 30 / 下 24 / 左 25 / 右 25 mm**（对称页边距）|
| 页眉 / 页脚 | 各 **20 mm** |
| 一级标题 | **小 3 号（15pt）宋体加粗**，段前段后 18 磅，居左 |
| 二级 / 三级 | 4 号（14pt）/ 小 4 号（12pt）宋体加粗，段前后 12 / 6 磅 |
| 正文 | 小 4 号宋体，**行距 20 磅**，首行缩进 2 字符，两端对齐 |
| 图名 | **图下方**，5 号宋体；表名 **表上方**，5 号宋体 |
| 页眉 | 小 5 号；奇数页「报告名…题目」，偶数页「章节名…报告名」 |
| 页码 | 页面底端**外侧**（奇右偶左）|
| 数字字母 | Times New Roman |

### 对应 LaTeX 写法

```latex
\documentclass[12pt,a4paper]{ctexart}            % 注意：twoside 对 ctexart 无效，见下
\usepackage[a4paper,top=3.0cm,bottom=2.4cm,left=2.5cm,right=2.5cm,headheight=15pt]{geometry}
\usepackage{graphicx,booktabs,array,amsmath}
\usepackage[font=small,labelsep=quad]{caption}
\usepackage{fancyhdr,setspace}
\setstretch{1.667}                 % 12pt × 1.667 ≈ 20 磅行距
\setlength{\parindent}{2em}
\ctexset{                          % ⚠️ 只有 ctexart/ctexbook 类支持这些 key
  section={format={\songti\bfseries\zihao{-3}},beforeskip=18pt,afterskip=18pt},
  subsection={format={\songti\bfseries\zihao{4}},beforeskip=12pt,afterskip=12pt},
  subsubsection={format={\songti\bfseries\zihao{-4}},beforeskip=6pt,afterskip=6pt},
}
\pagestyle{fancy}\fancyhf{}
% ⭐ 用 \ifodd 手动镜像，替代不生效的 twoside
\fancyhead[L]{\ifodd\value{page}\zihao{5}报告名\else\zihao{5}学院名\fi}
\fancyhead[R]{\ifodd\value{page}\zihao{5}学院名\else\zihao{5}报告名\fi}
\fancyfoot[L]{\ifodd\value{page}\else\zihao{5}\thepage\fi}
\fancyfoot[R]{\ifodd\value{page}\zihao{5}\thepage\else\fi}
\captionsetup{font={small},justification=centering,labelformat=empty}
```

因为图号/表号是**手写在题注文本里**（`图 1-1 …`），用 **`\caption*{}`** 关掉自动编号，
否则会出现「图 12: 图 1-1 …」双编号。

### ⚠️ Unicode 数学符号会静默丢失

`≥ ≤ ± × ÷ · − ≈ → Σ √ µ ° π` 在 XeLaTeX 下**直接消失**（`fs ≥ 2fmax` 渲染成 `fs  2fmax`，
不报错，极易漏检）。转义函数必须带上：

```python
("\u2265", r"$\geq$"), ("\u2264", r"$\leq$"), ("\u00b1", r"$\pm$"),
("\u00b7", r"$\cdot$"), ("\u2212", r"$-$"), ("\u03a3", r"$\Sigma$"),
("\u00b5", r"$\mu$"), ("\u03c0", r"$\pi$"), ...
```

### 编译与验证

```bash
xelatex -interaction=nonstopmode r.tex && xelatex -interaction=nonstopmode r.tex
grep -cE "^!" r.log          # 必须是 0
pdfinfo r.pdf | grep Pages
pdftoppm -f 1 -l 1 -r 85 -png r.pdf /tmp/p1   # 再 vision 看首页/偶数页
```

必查三处：**≥ 等符号在不在**、**偶数页页码是否在左下**、**图题是否紧跟图下**。

### LaTeX 侧踩过的坑

| 现象 | 原因 | 解法 |
|---|---|---|
| `! Package caption Error: \caption outside float` | 表题被解析成了普通段落、`\caption` 跑到 `table` 外 | 让 parser 把紧邻的「表 X-Y …」段落吞进 `\caption*{}` |
| 偶数页页码不镜像、页眉不镜像 | **`ctexart` 不转发 `twoside`**（`\@twosidetrue` 也被覆盖）| 用 `\ifodd\value{page}` 手写镜像，别依赖 twoside |
| `! LaTeX3 Error: The key 'ctex/section' is unknown` | 用了 `article + \usepackage{ctex}`，该组合不认 `\ctexset{section=}` | 改回 `ctexart` |
| `≥` 变成空白 | Unicode 数学符号未转义 | 见上表 |

## 数据诚实（硬规矩）

- **没有实测数据就不编**。三线表排好版留空，交付时明说"表已排好，实验课边测边填"
- 需要"参考值"时标注为 **理论值**，不要写成测量值
- 用户发来示波器读数时，**先问清哪个数是测量值**再填行，避免填错行

## 坑

1. ⚠️ **helper 函数参数顺序写反**：`def H(t, lv)` 但调用写 `H(1, "实验一…")` → `KeyError: '实验一…'`。
   救法：函数内做 `if isinstance(t, int): t, lv = lv, t`，比回头改 40 处调用快。
2. ⚠️ **用字符串 `replace` 打补丁改缩进敏感代码会破坏缩进**（8 空格模式会匹配到 12 空格行的尾部）。
   → 改 docx helper 时**整块替换函数体**（`s.index("def TBL(")` 到下一个锚点），不要逐行 replace。
3. ⚠️ **Table 单元格继承 Normal 的 1.5 倍行距** → 表格行高翻倍、5 行的表占大半页。
   单元格段落要单独设 `line_spacing = 1.0`、`space_before/after = Pt(1)`。
4. ⚠️ **三线表留空的列看起来像没有列**（无竖线时空白格不可辨）。
   交付时说明"表格第二至四列留空待填"，或填 `／` 占位。
5. ⚠️ **一次 `execute_code` 写长内容会被截断**（参数里出现 `[truncated]`、甚至截断在字符串中间）。
   → 大脚本改用 `write_file` 写**分片文件**（每片 2–7 KB 都可以），再
   `cat f1.py f2.py f3.py >> build.py` 拼起来跑。实测一次写 7 KB 没问题，`execute_code` 传长参数反而容易断。
6. ⚠️ 报告里别留 `±0.5%`、`约 200 Mbps` 这类没来源的数字。指导书没写就不写。
7. ⚠️ **插图脚本要幂等**：重跑前先删掉上一次插入的行，否则图越插越多：
   ```python
   src = [l for l in src if not l.startswith('FIG("/tmp/figs')]
   ```
8. ⚠️ **不是每个实验都有波形图**。「帧同步」这类靠**三色指示灯**观察的实验本来就不出波形，
   压缩包里自然缺图 —— **不要硬凑一张充数**，在交付说明里点明「该实验靠指示灯观察，无波形截图」。
9. ⚠️ **图号带实验前缀**（图 1-x / 7-x / 11-x），正文引用保持同一前缀；
   交付时给一张「图号 ↔ 原文件名 ↔ 插入位置」对照表，用户才能逐张核对。
10. ⭐⭐ **文件名和画面内容可能对不上 —— 插图位置照文件名，但图题和读数必须依画面**。
    实测同一个 zip：`实验一（1）` 画面是 **85.32 kHz 数字波形**（不是 3K+1K 模拟信号），
    `实验七（1）` 是 **FFT 2.99999 kHz**（不是 HDB3 编码），而 HDB3 双极性波形反而在 `实验十一项目X` 里。
    → 先把每张的「时域 / FFT + 读数」读出来，和文件名的实验名对一遍；
      对不上就**停下来问用户**「这些文件名是不是张冠李戴了」，
      不要照文件名写图题、更不要把读数硬填进对应实验的表。
    用户明确要求「按文件名插」时，**位置照做**（那是可回滚的），但**内容描述与数据必须以画面为准**。
11. ⭐ **用户的图可能只能做「频谱」，做不出「扫频幅频特性」**。
    表 1-1 要的是「输入频率 → 输出幅度」的扫频点，而截图给的是 FFT 光标读数 —— 补不出来。
    → 交付时直说「这条曲线用现有图补不出，需要课上补测扫频」，
      **不要拿 FFT 峰值冒充扫频数据**。
12. ⭐ **多图插入后必须核对图号顺序与图题归属**：批量插入 37 张时，
    编号逻辑和插入逻辑是两段代码，任何一段用错排序键（图片序号 vs 文档行号）都会让图题与图片错位。
    → 交付前抽 2 页渲染出来，肉眼确认「图上图题紧跟其下、编号递增」。

## 交付话术

- 附 **docx + pdf 两份**（docx 方便改，pdf 方便看格式）
- 主动给一张**范围核对表**：`实验七 | 只写项目一+项目三 | 项目二未写 ✓`
- 主动给**字数/页数**：`1.03 万字 / 21 页 A4 / 10 张图`
- 结尾问：`要不要补数据 / 要不要画理论波形示意图 / 要不要改成单实验分文件`
