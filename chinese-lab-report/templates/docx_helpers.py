# -*- coding: utf-8 -*-
"""
中文实验报告 docx 构建器（已在本机 python-docx 1.2.0 + LibreOffice 渲染验证）

用法：
    from docx_helpers import new_doc, H, P, TBL, FIG, save
    doc = new_doc()
    H(1, "实验一　抽样定理")
    H(2, "一、实验目的")
    P("1. 掌握抽样定理的基本原理……")
    P("表 1-1　幅频特性测量记录", ind=False, bold=True, size=10.5)
    TBL(["频率/kHz", "幅度/V", "归一化", "dB"],
        [["5.0", "", "", ""], ["4.5", "", "", ""]], 10)
    FIG("/tmp/figs/f1.jpg", "图 1-1　自然抽样波形")
    save("/home/xxx/实验报告.docx")

注意：H/P/TBL/FIG 都是模块级函数，内部引用全局 doc，
      所以必须先 new_doc() 再调用。
"""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BODY_CN = "宋体"
HEAD_CN = "黑体"
LATIN = "Times New Roman"

doc = None
sec = None


def _cn(run, font):
    """中文字体必须单独设 eastAsia，否则渲染时回落。"""
    run.font.name = LATIN
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)


def new_doc(margin_lr=2.6, margin_tb=2.5):
    """A4 + 页边距 + 正文样式 + 页脚页码。"""
    global doc, sec
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(margin_lr)
    sec.top_margin = sec.bottom_margin = Cm(margin_tb)

    st = doc.styles["Normal"]
    st.font.name = LATIN
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_CN)

    _add_page_number()
    return doc


def _add_page_number():
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    for e in (f1, it, f2):
        run._r.append(e)


def H(t, lv):
    """标题。容忍参数顺序写反：H(1, "标题") 与 H("标题", 1) 都行。"""
    if isinstance(t, int):
        t, lv = lv, t
    sz = {1: 16, 2: 14, 3: 12}[lv]
    p = doc.add_paragraph()
    r = p.add_run(t)
    _cn(r, HEAD_CN)
    r.font.size = Pt(sz)
    r.bold = True
    p.paragraph_format.space_before = Pt(10 if lv == 1 else 6)
    p.paragraph_format.space_after = Pt(6)
    return p


def P(t, ind=True, bold=False, size=12):
    """正文：宋体小四 / 1.5 倍行距 / 首行缩进 2 字符 / 两端对齐。"""
    p = doc.add_paragraph()
    r = p.add_run(t)
    _cn(r, BODY_CN)
    r.font.size = Pt(size)
    r.bold = bold
    f = p.paragraph_format
    f.line_spacing = 1.5
    f.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    f.first_line_indent = Pt(24) if ind else None
    return p


def _bd(cell, top=False, bot=False):
    """三线表：只描顶/底，其余设 nil 去掉竖线。"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcB = tcPr.find(qn("w:tcBorders"))
    if tcB is None:
        tcB = OxmlElement("w:tcBorders")
        tcPr.append(tcB)
    for k, on in (("top", top), ("bottom", bot)):
        e = OxmlElement("w:" + k)
        e.set(qn("w:val"), "single" if on else "nil")
        e.set(qn("w:sz"), "12" if on else "0")
        tcB.append(e)


def _cell_fmt(c, text, fs, bold=False):
    c.text = ""
    r = c.paragraphs[0].add_run(str(text))
    r.font.size = Pt(fs)
    r.bold = bold
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # 关键：单元格不吃 Normal 的 1.5 倍行距，否则行高翻倍
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    return p


def TBL(head, rows, fs=10.5, total_width=15.4):
    """三线表 + 表头跨页重复 + 行不拆分 + 整表 keep_with_next。"""
    t = doc.add_table(rows=1 + len(rows), cols=len(head))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for c in t.columns:                       # 不给列宽会塌成一列
        c.width = Cm(total_width / len(head))

    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for r in t.rows:
        r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))

    for j, h in enumerate(head):
        c = t.cell(0, j)
        p = _cell_fmt(c, h, fs, bold=True)
        p.paragraph_format.keep_with_next = True
        _bd(c, top=True, bot=True)

    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            p = _cell_fmt(c, v, fs)
            _bd(c, bot=(i == len(rows)))
            if i < len(rows):
                p.paragraph_format.keep_with_next = True
    doc.add_paragraph()


def FIG(path, cap, w=14.2):
    """居中插图 + 五号图题，二者 keep_with_next 不分离。"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(w))

    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(cap)
    _cn(r, BODY_CN)
    r.font.size = Pt(10.5)
    c.paragraph_format.space_after = Pt(10)


def bind_captions():
    """保存前调用：把「表 X-Y…」这类表题钉住下一段（表格）。"""
    for p in doc.paragraphs:
        if p.text.startswith("表 "):
            p.paragraph_format.keep_with_next = True


def save(path):
    bind_captions()
    doc.save(path)
    return path


# 交付前自检：soffice 转 pdf → pdfinfo 看页数 → pdftoppm 渲染 → 肉眼看版式
#   soffice --headless --convert-to pdf --outdir ~ report.docx
#   pdfinfo report.pdf | grep -E "Pages|Page size"
