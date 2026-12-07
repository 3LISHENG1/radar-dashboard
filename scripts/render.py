#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""情报看板雷达 · 渲染器
把标准 JSON + HTML 模板渲染成「单个自包含 HTML」（CSS/JS/数据全内联）。

用法：
    python render.py --template hot   --data my-hot.json   --out ./radar-output/hot.html
    python render.py --template intel --data my-intel.json --out ./radar-output/intel.html
省略 --data 时使用内置示例数据，方便先看效果。
省略 --out  时默认输出到 ./radar-output/<template>.html
"""
import argparse
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS = SKILL_DIR / "assets"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def render(template: str, data_path: Path, out_path: Path) -> Path:
    tmpl_path = ASSETS / f"template-{template}.html"
    if not tmpl_path.exists():
        sys.exit(f"[错误] 找不到模板：{tmpl_path}")

    if data_path is None:
        data_path = ASSETS / f"sample-{template}.json"
        using_sample = True
    else:
        data_path = Path(data_path)
        using_sample = False
    if not data_path.exists():
        sys.exit(f"[错误] 找不到数据文件：{data_path}")

    data = load_json(data_path)
    dtype = data.get("type")
    if dtype and dtype != template:
        print(f"[提示] 数据 type='{dtype}' 与模板 '{template}' 不一致，已按模板渲染。",
              file=sys.stderr)

    html = tmpl_path.read_text(encoding="utf-8")

    css = (ASSETS / "styles.css").read_text(encoding="utf-8")
    html = html.replace("{{STYLES}}", css)

    if "{{WORDCLOUD_JS}}" in html:
        wc = ASSETS / "wordcloud.js"
        html = html.replace("{{WORDCLOUD_JS}}", wc.read_text(encoding="utf-8") if wc.exists() else "")

    data_json = json.dumps(data, ensure_ascii=False)
    # 防止数据中出现 </script> 提前闭合脚本标签
    data_json = data_json.replace("</", "<\\/")
    html = html.replace("{{DATA}}", data_json)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")

    tag = "（示例数据）" if using_sample else ""
    if template == "hot":
        detail = f"词 {len(data.get('words', []))} / 榜 {len(data.get('ranking', []))}"
    else:
        detail = f"情报 {len(data.get('items', []))} 条"
    print(f"[OK] {template} {tag} {detail} -> {out_path}")
    return out_path


def main():
    ap = argparse.ArgumentParser(description="情报看板雷达渲染器")
    ap.add_argument("--template", choices=["hot", "intel"], required=True, help="看板模板")
    ap.add_argument("--data", default=None, help="标准 JSON 路径；省略则用内置示例")
    ap.add_argument("--out", default=None, help="输出 HTML 路径；默认 ./radar-output/<template>.html")
    args = ap.parse_args()

    out = args.out or str(Path.cwd() / "radar-output" / f"{args.template}.html")
    render(args.template, args.data, out)


if __name__ == "__main__":
    main()
