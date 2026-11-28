#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""审核通过后，把规则草稿转成正式规则。

用法：
    python promote.py list                          # 看草稿里有哪些规则
    python promote.py ok R01 R02 R06                # 通过这几条 -> rules/<域>.md
    python promote.py show 排班                      # 看某域已通过的规则
"""
import os, re, sys, datetime, glob

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEND = os.path.join(BASE, "待审核")
RULES = os.path.join(BASE, "rules")

def parse(path):
    """返回 [(域, id, block)]"""
    txt = open(path, encoding="utf-8").read()
    out, dom = [], "未分类"
    for sec in re.split(r"^## ", txt, flags=re.M)[1:]:
        head, _, body = sec.partition("\n")
        m = re.match(r"[一二三四五六七八九十]+、(.+?)(域)?$", head.strip())
        if m:
            dom = m.group(1).strip()
        for b in re.split(r"^### ", body, flags=re.M)[1:]:
            mm = re.match(r"(R\d+)", b.strip())
            if mm:
                out.append((dom, mm.group(1), "### " + b.strip()))
    return out

def latest():
    fs = sorted(glob.glob(os.path.join(PEND, "*.md")))
    return fs[-1] if fs else None

def main():
    args = sys.argv[1:]
    if not args or args[0] == "list":
        p = latest()
        if not p:
            print("没有草稿"); return
        print("草稿：", os.path.basename(p))
        for dom, rid, block in parse(p):
            first = block.split("\n")[0]
            print(f"  [{dom}] {first[:60]}")
        return

    if args[0] == "show":
        d = args[1] if len(args) > 1 else ""
        for f in glob.glob(os.path.join(RULES, "*.md")):
            if d in os.path.basename(f):
                print(open(f, encoding="utf-8").read())
        return

    if args[0] == "ok":
        ids = set(args[1:])
        p = latest()
        got = 0
        for dom, rid, block in parse(p):
            if rid not in ids:
                continue
            os.makedirs(RULES, exist_ok=True)
            safe = dom.replace(" / ", "-").replace("/", "-").strip()
            dest = os.path.join(RULES, safe + ".md")
            if not os.path.exists(dest):
                open(dest, "w", encoding="utf-8").write(f"# {dom}——已生效规则\n\n")
            with open(dest, "a", encoding="utf-8") as f:
                f.write(f"\n<!-- 通过于 {datetime.date.today()} -->\n")
                f.write(block + "\n")
            print(f"✅ {rid} -> rules/{safe}.md")
            got += 1
        print(f"共转正 {got} 条")
        return

    print(__doc__)

if __name__ == "__main__":
    main()
