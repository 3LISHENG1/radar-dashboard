#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""情报看板雷达 · 数据标准化（可选辅助）
把 CSV / Excel 转成看板用的标准 JSON。JSON 输入则直接校验、美化。

用法示例：
    # 情报列表（每条一行）
    python normalize.py --kind intel --input deals.csv  --out intel.json
    # 词云词表（text,weight）
    python normalize.py --kind words --input words.csv  --out hot.json
    # 榜单（rank,name,tag,desc,mentions）
    python normalize.py --kind ranking --input rank.csv --out hot.json
    # JSON 直接校验
    python normalize.py --kind intel --input data.json --out data.clean.json

Excel 读取需要 openpyxl（pip install openpyxl）；否则请先另存为 CSV。
tags 多值用 | 或 、 或 , 分隔。表头中英文均可（见 ALIASES）。
"""
import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

# 每类字段的表头别名（小写比对）
ALIASES = {
    "intel": {
        "category": ["category", "分类", "类别", "类型"],
        "tags": ["tags", "标签"],
        "title": ["title", "标题", "名称", "情报"],
        "value": ["value", "价值", "额度", "金额"],
        "value_label": ["value_label", "价值标签"],
        "region": ["region", "地区", "区域"],
        "deadline": ["deadline", "截止", "截止时间", "有效期"],
        "verified_at": ["verified_at", "验证", "验证时间", "核对时间"],
        "desc": ["desc", "描述", "简介", "说明"],
        "conditions": ["conditions", "条件", "参与条件", "门槛"],
        "warning": ["warning", "注意", "提醒", "风险"],
        "status": ["status", "状态"],
        "url": ["url", "链接", "官网", "活动页"],
    },
    "words": {"text": ["text", "词", "关键词", "word"], "weight": ["weight", "权重", "热度", "频次"], "color": ["color", "颜色"]},
    "ranking": {
        "rank": ["rank", "排名", "序号"],
        "name": ["name", "名称", "产品"],
        "tag": ["tag", "标签", "分类"],
        "desc": ["desc", "描述", "简介"],
        "mentions": ["mentions", "提及", "次数", "提及数"],
        "url": ["url", "链接"],
    },
}


def norm_headers(row):
    """把原始行按别名映射成规范键的小写字典。"""
    low = {str(k).strip().lower(): v for k, v in row.items()}
    return low


def pick(row_low, aliases):
    for key in aliases:
        if key.lower() in row_low:
            val = row_low[key.lower()]
            return str(val).strip() if val is not None else ""
    return ""


def split_tags(v):
    if not v:
        return []
    for sep in ["|", "、", "，", ",", ";", "；"]:
        v = v.replace(sep, "|")
    return [t.strip() for t in v.split("|") if t.strip()]


def read_rows(path: Path):
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm", ".xls"):
        try:
            import openpyxl  # type: ignore
        except ImportError:
            sys.exit("[错误] 读取 Excel 需要 openpyxl：pip install openpyxl（或先另存为 CSV）")
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        ws = wb.active
        data = list(ws.iter_rows(values_only=True))
        if not data:
            return []
        headers = [str(c).strip() if c is not None else "" for c in data[0]]
        out = []
        for r in data[1:]:
            d = {h: ("" if v is None else str(v).strip()) for h, v in zip(headers, r)}
            if any(d.values()):
                out.append(d)
        return out
    else:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))


def build_intel(rows):
    items = []
    for r in rows:
        low = norm_headers(r)
        item = {}
        for field, al in ALIASES["intel"].items():
            v = pick(low, al)
            if field == "tags":
                v = split_tags(v)
            if v:
                item[field] = v
        if item.get("title") or item.get("value"):
            items.append(item)
    return {
        "type": "intel",
        "meta": {"title": "当前有效情报", "scan_interval": "每 2 小时自动扫描",
                 "updated": datetime.now().strftime("%Y-%m-%d %H:%M")},
        "stats": [],
        "filters": ["今日最新", "价值排行", "AI专区", "VPS / 云安区", "软件专区", "即将截止", "已结束档案", "我的收藏"],
        "items": items,
    }


def build_words(rows):
    words = []
    for r in rows:
        low = norm_headers(r)
        text = pick(low, ALIASES["words"]["text"])
        if not text:
            continue
        w = pick(low, ALIASES["words"]["weight"]) or "1"
        try:
            w = float(w)
        except ValueError:
            w = 1
        rec = {"text": text, "weight": int(w) if w == int(w) else w}
        color = pick(low, ALIASES["words"]["color"])
        if color:
            rec["color"] = color
        words.append(rec)
    return {"type": "hot", "meta": {"title": "热点雷达", "updated": datetime.now().strftime("%Y-%m-%d %H:%M")},
            "stats": [], "words": words}


def build_ranking(rows):
    ranking = []
    for i, r in enumerate(rows, 1):
        low = norm_headers(r)
        name = pick(low, ALIASES["ranking"]["name"])
        if not name:
            continue
        item = {"rank": pick(low, ALIASES["ranking"]["rank"]) or i, "name": name}
        for f in ("tag", "desc", "url"):
            v = pick(low, ALIASES["ranking"][f])
            if v:
                item[f] = v
        m = pick(low, ALIASES["ranking"]["mentions"])
        if m:
            try:
                item["mentions"] = int(float(m))
            except ValueError:
                item["mentions"] = m
        ranking.append(item)
    return {"type": "hot", "meta": {"title": "7天热门产品榜", "updated": datetime.now().strftime("%Y-%m-%d %H:%M")},
            "stats": [], "ranking": ranking}


def main():
    ap = argparse.ArgumentParser(description="情报看板雷达数据标准化")
    ap.add_argument("--kind", choices=["intel", "words", "ranking"], required=True)
    ap.add_argument("--input", required=True, help="CSV / Excel / JSON 文件")
    ap.add_argument("--out", required=True, help="输出 JSON 路径")
    args = ap.parse_args()

    inp = Path(args.input)
    if not inp.exists():
        sys.exit(f"[错误] 找不到输入文件：{inp}")

    if inp.suffix.lower() == ".json":
        data = json.loads(inp.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or "type" not in data:
            sys.exit("[错误] JSON 需包含 'type' 字段（hot / intel）。请参考 references/data-schema.md")
    else:
        rows = read_rows(inp)
        if args.kind == "intel":
            data = build_intel(rows)
        elif args.kind == "words":
            data = build_words(rows)
        else:
            data = build_ranking(rows)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    n = len(data.get("items") or data.get("words") or data.get("ranking") or [])
    print(f"[OK] {args.kind} -> {out}（{n} 条）")
    if args.kind == "intel" and data.get("stats") == []:
        print("[提示] stats/spotlight 为空，可手动补充顶部统计卡与置顶情报后再渲染。")


if __name__ == "__main__":
    main()
