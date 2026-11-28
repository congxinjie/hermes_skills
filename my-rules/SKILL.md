---
name: my-rules
description: Use for 排班/实验报告/排版 tasks; loads personal hard rules.
version: 1.0.0
author: congxinjie
license: MIT
metadata:
  hermes:
    tags: [personal-rules, experience-learning, scheduling, lab-report, typesetting]
    related_skills: [event-staffing-roster, chinese-lab-report, latex-workflow]
---

# 我的规矩（个人经验规则入口）

## When to Use

命中 `排班` / `实验报告` / `排版` 任一域的任务，**开工前**先加载（读到 `~/经验库/rules/`）。

用户纠正过我一次的事，被沉淀成规则放在 `~/经验库/rules/`。
**开工前先读规则，不要靠"这次我记得"——规则才是记忆。**

## 首次使用（新机器 / 刚装好）

技能自带初始化脚本，跑一次就建好整个目录结构：

```bash
python3 ~/.hermes/skills/productivity/my-rules/scripts/init_library.py
```

会创建 `~/经验库/{traces,待审核,rules,tools}` + README + 规则模板。

脚本三个（都可单独跑）：

| 脚本 | 作用 |
|------|------|
| `init_library.py` | 建目录结构（首次） |
| `log_trace.py` | 记一条纠错 trace |
| `promote.py` | `list` 列草稿 / `ok R01 R02` 转正 / `show 域` 查看 |

**没有工具也能用**：`rules/*.md` 是纯文本，手工写同样生效——脚本只是省事。

## 什么时候必须加载

命中任一域就先读：

| 域 | 触发场景 |
|----|---------|
| **排班** | 值班表、轮班、排岗、活动分工、志愿者分配 |
| **实验报告** | 实验报告、技术报告、数据分析章节、示波器读数 |
| **排版 / 工具** | LaTeX/docx/PDF 交付、格式规范、编译类产出 |

不确定时**默认加载**——读一次成本极低，漏一次代价很高。

## 加载方式

```
read_file("~/经验库/rules/排班.md")
read_file("~/经验库/rules/实验报告.md")
read_file("~/经验库/rules/排版-工具.md")
```

文件名以 `ls ~/经验库/rules/` 的实际输出为准（域名中的斜杠会被替换成 `-`）。目录为空说明还没有规则转正，跳过即可。

## 规则的结构（四要素，缺一即不合格）

| 要素 | 作用 |
|------|------|
| **触发条件** | 什么时候该用这条，防止变成教条 |
| **规则本身** | 具体怎么做，必须能机器判断 |
| **反例** | 最容易犯的错长什么样，防止过度泛化 |
| **复核日期** | 到期待检查是否过时（工具升级会让老规则变害人） |

**只执行触发条件命中的规则**。规则与用户当次指令冲突时，**以用户当次指令为准**，并在回复里点明冲突。

## 闭环维护（用户说"记一条"时）

```
① python3 ~/经验库/tools/log_trace.py -t 任务 -w 错误 -r 正确 -d 域
② 攒够同类 → 起草到 ~/经验库/待审核/YYYY-MM-规则草稿.md（四要素齐全）
③ 用户审 → python3 ~/经验库/tools/promote.py ok R01 R02
④ 转正后进 rules/，下次开工自动加载
```

## 硬边界

- ❌ 不自动爬论坛/群聊生成规则 —— 会把别人的错制度化，且授权不清
- ✅ 只从**用户本人的纠错**、**官方文档**、**用户明确授权的内部群**长经验
- ❌ 不因为"这条规则没被用上"就删除；只在复核日评估
