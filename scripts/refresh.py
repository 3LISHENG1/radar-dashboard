#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""情报看板雷达 · 定时刷新流水线

读取 config.json，对每个 board 依次执行：
  1) 若有 pre_command → 先运行它（取数，例如调用你的抓取脚本）
  2) 输入若是 csv/xlsx → 调用 normalize.py 归一化成标准 JSON
  3) 调用 render.py 渲染成 HTML
每个 board 独立 try/except，一个失败不影响其他。日志写 radar-output/logs/refresh-YYYYMM.log

单独手动跑：python scripts/refresh.py
计划任务会按间隔调用它。
"""
import json
import os
import subprocess
import sys
import traceback
from datetime import datetime
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG = SKILL_DIR / "config.json"
LOG_DIR = SKILL_DIR / "radar-output" / "logs"


def _safe_stdout():
    """Windows 控制台默认 GBK，遇到 ▶/❌ 等符号 print 会崩，尽量切到 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # py3.7+
        except Exception:
            pass


def log(msg):
    line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    try:
        print(line)
    except Exception:
        pass  # 控制台编码不支持时忽略，文件日志仍完整
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with (LOG_DIR / f"refresh-{datetime.now():%Y%m}.log").open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def resolve(p):
    p = Path(p)
    return p if p.is_absolute() else (SKILL_DIR / p)


def run_cmd(cmd):
    """统一以 UTF-8 运行子进程，避免中文乱码/解码报错。返回 (code, stdout, stderr)。"""
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    r = subprocess.run(
        cmd, shell=isinstance(cmd, str), cwd=str(SKILL_DIR),
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
    )
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def run_board(b, idx):
    name = b.get("name") or f"board{idx}"
    tmpl = b.get("template")
    if tmpl not in ("hot", "intel"):
        log(f"[{name}] ❌ template 必须是 hot/intel，得到: {tmpl}")
        return False
    input_path = resolve(b["input"])
    output_path = resolve(b["output"])

    # 1) 取数
    pre = (b.get("pre_command") or "").strip()
    if pre:
        pre = pre.replace("{python}", f'"{sys.executable}"')
        log(f"[{name}] ▶ 取数: {pre}")
        code, out, err = run_cmd(pre)
        if out:
            log(f"[{name}]   stdout: {out[:800]}")
        if code != 0:
            log(f"[{name}]   ⚠ 取数命令退出码 {code}: {err[:800]}")
            if not input_path.exists():
                log(f"[{name}] ❌ 无可用输入，跳过")
                return False
            log(f"[{name}]   继续使用已有输入文件")

    if not input_path.exists():
        log(f"[{name}] ❌ 输入文件不存在: {input_path}，跳过")
        return False

    # 2) 归一化（csv/xlsx）
    data_file = input_path
    ext = input_path.suffix.lower()
    if ext in (".csv", ".xlsx", ".xls", ".xlsm"):
        kind = b.get("normalize_kind") or ("intel" if tmpl == "intel" else "words")
        norm_out = SKILL_DIR / "radar-output" / f".{name}.normalized.json"
        log(f"[{name}] ▶ 归一化 {ext} -> 标准 JSON（kind={kind}）")
        code, out, err = run_cmd([sys.executable, str(SKILL_DIR / "scripts/normalize.py"),
                                   "--kind", kind, "--input", str(input_path), "--out", str(norm_out)])
        if code != 0:
            log(f"[{name}] ❌ 归一化失败: {err[:800]}")
            return False
        data_file = norm_out

    # 3) 渲染
    log(f"[{name}] ▶ 渲染 template={tmpl}")
    code, out, err = run_cmd([sys.executable, str(SKILL_DIR / "scripts/render.py"),
                               "--template", tmpl, "--data", str(data_file), "--out", str(output_path)])
    if code != 0:
        log(f"[{name}] ❌ 渲染失败: {err[:800]}")
        return False
    log(f"[{name}] ✅ 产出: {output_path}")
    return True


def main():
    _safe_stdout()
    if not CONFIG.exists():
        log(f"❌ 找不到配置文件: {CONFIG}")
        sys.exit(2)
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    except Exception as e:
        log(f"❌ config.json 解析失败: {e}")
        sys.exit(2)

    boards = cfg.get("boards", [])
    log(f"===== 开始刷新，共 {len(boards)} 个看板 =====")
    ok = 0
    for i, b in enumerate(boards, 1):
        try:
            if run_board(b, i):
                ok += 1
        except Exception:
            log(f"[board{i}] ❌ 异常:\n{traceback.format_exc()}")
    log(f"===== 完成：成功 {ok}/{len(boards)} =====")
    sys.exit(0 if ok == len(boards) else 1)


if __name__ == "__main__":
    main()
