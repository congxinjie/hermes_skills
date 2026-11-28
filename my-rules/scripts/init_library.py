#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""初始化经验库目录结构（首次使用跑一次）。

用法：
    python3 init_library.py            # 默认建在 ~/经验库
    python3 init_library.py /path/to   # 自定义位置
"""
import os, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/经验库")

README = """# 经验库（L1 人在环闭环）

AI 不缺知识，缺**你的约束**。这套闭环把"你每次纠正我"变成"永久生效的规则"。

## 目录

```
经验库/
├── traces/      原始纠错记录（jsonl，只追加不改）
├── 待审核/      起草的规则草稿，等人审
├── rules/       审核通过的正式规则（会被自动加载）
├── tools/       脚本
└── README.md
```

## 闭环

① 纠错发生 -> `tools/log_trace.py` 记一条
② 每周聚类 -> 起草规则到 `待审核/`
③ 人审一句 -> 对 / 不对 / 加条件
④ 转正 -> `tools/promote.py ok R01 R02`
⑤ 季度复核 -> 淘汰失效规则

## 规则四要素（缺一不可）

- **触发条件**：什么时候该用（防止变教条）
- **规则本身**：能机器判断的具体做法
- **反例**：最容易犯的错（防过度泛化）
- **复核日期**：到期待检查（工具升级会让老规则害人）

## 硬边界

- 不自动爬论坛/群聊生成规则（会把别人的错制度化，且授权不清）
- 只从本人纠错、官方文档、明确授权的内部群长经验
"""

SCHEMA = """# 规则草稿（YYYY-MM）— 待审核

> 审核方式：每条写 ✅通过 / ❌不要 / ✏️改（说明）

## 一、示例域

### R01　示例规则名
- **触发**：什么场景下生效
- **规则**：具体怎么做（必须能机器判断）
- **反例**：最容易犯的错长什么样
- **复核**：YYYY-MM-DD
- **审核**：☐
"""

def main():
    for d in ["traces", "待审核", "rules", "tools"]:
        os.makedirs(os.path.join(BASE, d), exist_ok=True)
    open(os.path.join(BASE, "README.md"), "w", encoding="utf-8").write(README)
    open(os.path.join(BASE, "rules", ".gitkeep"), "w").write("规则转正后放这里\n")
    open(os.path.join(BASE, "待审核", "示例-规则草稿.md"), "w", encoding="utf-8").write(SCHEMA)
    print("已初始化：", BASE)
    for root, dirs, files in os.walk(BASE):
        lv = root.replace(BASE, "").count(os.sep)
        print("  " * lv + os.path.basename(root) + "/")
        for f in files:
            print("  " * (lv + 1) + f)

if __name__ == "__main__":
    main()
