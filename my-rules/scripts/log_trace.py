#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""记一条纠错 trace（只追加，不改历史）。

用法：
    python log_trace.py -t "星火杯值班表" -w "把表内空白当成全天有空" -r "空白=没空"

    -t  任务是什么
    -w  我做错了什么（越具体越好）
    -r  正确做法
    -s  来源（用户纠正 / 自查发现 / 第二种方法验证），默认「用户纠正」
    -d  领域（排班 / 实验报告 / LaTeX / 硬件 / 检索…）
    -n  补充说明（可选）
"""
import argparse, json, os, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(BASE, "traces")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-t", "--task", required=True)
    ap.add_argument("-w", "--wrong", required=True)
    ap.add_argument("-r", "--right", required=True)
    ap.add_argument("-s", "--src", default="用户纠正")
    ap.add_argument("-d", "--domain", default="未分类")
    ap.add_argument("-n", "--note", default="")
    a = ap.parse_args()

    os.makedirs(TR, exist_ok=True)
    now = datetime.datetime.now()
    rec = {
        "ts": now.strftime("%Y-%m-%dT%H:%M:%S"),
        "domain": a.domain,
        "task": a.task,
        "wrong": a.wrong,
        "right": a.right,
        "src": a.src,
        "note": a.note,
        "status": "raw",
    }
    path = os.path.join(TR, now.strftime("%Y-%m") + ".jsonl")
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("已记录 ->", path)
    print(json.dumps(rec, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
