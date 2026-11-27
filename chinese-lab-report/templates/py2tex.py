#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把按 H()/P()/TBL()/FIG() 组织的 python-docx 内容脚本转成中文 LaTeX 报告。

用法:
    python py2tex.py /tmp/rep.py out.tex
    xelatex -interaction=nonstopmode out.tex && xelatex -interaction=nonstopmode out.tex

内容脚本里只允许这几类顶层调用:
    H(1,"实验一　抽样定理")          # 1/2/3 级标题，参数顺序可反
    P("正文段落")                    # 紧邻 TBL 且以 "表 " 开头者会被吞成表题
    TBL(["表头1","表头2"],[["a","b"]],10)
    FIG("/abs/path.jpg","图 1-1　说明")
"""
import re
import sys
import ast

PRE = r"""\documentclass[12pt,a4paper]{ctexart}
\usepackage[a4paper,top=3.0cm,bottom=2.4cm,left=2.5cm,right=2.5cm,headheight=15pt]{geometry}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{array}
\usepackage{amsmath}
\usepackage[font=small,labelsep=quad]{caption}
\usepackage{fancyhdr}
\usepackage{setspace}
\setstretch{1.667}
\setlength{\parindent}{2em}
\setlength{\parskip}{0pt}
\ctexset{
  section={format={\songti\bfseries\zihao{-3}},beforeskip=18pt,afterskip=18pt},
  subsection={format={\songti\bfseries\zihao{4}},beforeskip=12pt,afterskip=12pt},
  subsubsection={format={\songti\bfseries\zihao{-4}},beforeskip=6pt,afterskip=6pt},
}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\ifodd\value{page}\zihao{5}HEADER_ODD_L\else\zihao{5}HEADER_EVEN_L\fi}
\fancyhead[R]{\ifodd\value{page}\zihao{5}HEADER_ODD_R\else\zihao{5}HEADER_EVEN_R\fi}
\fancyfoot[L]{\ifodd\value{page}\else\zihao{5}\thepage\fi}
\fancyfoot[R]{\ifodd\value{page}\zihao{5}\thepage\else\fi}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}
\captionsetup{font={small},justification=centering,labelformat=empty}
\begin{document}
"""

MAP = [
    ("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
    ("#", r"\#"), ("_", r"\_"),
    ("\u2265", r"$\geq$"), ("\u2264", r"$\leq$"), ("\u2260", r"$\neq$"),
    ("\u00b1", r"$\pm$"), ("\u00d7", r"$\times$"), ("\u00f7", r"$\div$"),
    ("\u00b7", r"$\cdot$"), ("\u2212", r"$-$"), ("\u2248", r"$\approx$"),
    ("\u2192", r"$\rightarrow$"), ("\u03a3", r"$\Sigma$"),
    ("\u221a", r"$\sqrt{\ }$"), ("\u00b5", r"$\mu$"),
    ("\u00b0", r"$^{\circ}$"), ("\u03c0", r"$\pi$"),
]


def esc(t):
    t = str(t)
    for a, b in MAP:
        t = t.replace(a, b)
    return t


def build(src, hdr=("报告名", "学院名", "学院名", "报告名")):
    out = []
    for line in open(src, encoding="utf-8"):
        m = re.match(r"^(H|P|TBL|FIG)\((.*)\)\s*$", line.strip())
        if not m:
            continue
        fn, a = m.group(1), m.group(2)
        if fn == "H":
            A = ast.literal_eval("(" + a + ")")
            lv, txt = (A[0], A[1]) if isinstance(A[0], int) else (A[1], A[0])
            out.append({1: r"\section*", 2: r"\subsection*",
                        3: r"\subsubsection*"}[lv] + "{" + esc(txt) + "}")
            out.append("")
        elif fn == "P":
            m2 = re.match(r'^"((?:[^"\\]|\\.)*)"', a)   # 只抠第一个字符串
            txt = ast.literal_eval('"' + m2.group(1) + '"') if m2 else a
            out.append("@@TAB@" + txt if txt.startswith("表 ") else esc(txt))
            out.append("")
        elif fn == "TBL":
            A = ast.literal_eval("(" + a + ")")
            head, rows = A[0], A[1]
            out += [r"\begin{table}[htbp]", r"\centering", "@CAP@", r"\small",
                    r"\begin{tabular}{" + "c" * len(head) + "}",
                    r"\toprule",
                    " & ".join(r"\textbf{" + esc(h) + "}" for h in head) + r" \\",
                    r"\midrule"]
            for r in rows:
                out.append(" & ".join(esc(c) for c in r) + r" \\")
            out += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
        elif fn == "FIG":
            A = ast.literal_eval("(" + a + ")")
            out += [r"\begin{figure}[htbp]", r"\centering",
                    r"\includegraphics[width=0.92\textwidth]{" + A[0] + "}",
                    r"\caption*{" + esc(A[1]) + "}", r"\end{figure}", ""]
    # 表题并入 \caption*
    res, pend = [], None
    for l in out:
        if l.startswith("@@TAB@"):
            pend = l[6:]
            continue
        if l == "@CAP@":
            res.append(r"\caption*{" + esc(pend or "") + "}")
            pend = None
            continue
        res.append(l)
    pre = PRE.replace("HEADER_ODD_L", hdr[0]).replace("HEADER_EVEN_L", hdr[1]) \
             .replace("HEADER_ODD_R", hdr[2]).replace("HEADER_EVEN_R", hdr[3])
    return pre + "\n".join(res) + "\n\\end{document}\n"


if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else "out.tex"
    open(dst, "w", encoding="utf-8").write(build(src))
    print("wrote", dst)
