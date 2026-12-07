#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""情报看板雷达 · 取数脚本（免费公开源，零依赖，纯标准库）

用法：
    python scripts/fetch.py --kind hot   --out radar-output/raw-hot.json
    python scripts/fetch.py --kind intel --out radar-output/raw-intel.json

hot  : 用 Hacker News（Algolia 公开 API）统计近7天各 AI 产品的讨论数 → 词云/榜单。
intel: 读取内置额度清单 assets/offers-catalog.json，并发探测官网可达性（HEAD/GET）→ 情报流，
       并刷新时间戳。金额为参考值，以官网为准。
网络异常/取数失败时，自动回退到内置示例数据，保证仍能渲染。

说明：X/Twitter 全量推文需付费 API，此处用 HN 作为免费等效热度来源；如后续有可用数据源，
把本脚本换成你的取数逻辑即可（接口只需输出符合 references/data-schema.md 的 JSON）。
"""
import argparse
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
CACHE_DIR = SKILL / "radar-output" / "cache"
UA = {"User-Agent": "radar-dashboard/1.0 (local tool)"}

# 全局 opener：默认用系统/环境代理；set_proxy() 可显式指定代理
_OPENER = urllib.request.build_opener()
# 强制不走代理的 opener（用于国内源，确保代理挂了也能取数）
_DIRECT = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def set_proxy(proxy):
    """proxy 形如 http://127.0.0.1:7890；传空则用系统/环境代理。"""
    global _OPENER
    if proxy:
        _OPENER = urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    else:
        _OPENER = urllib.request.build_opener()


def _safe_stdout():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def parse_val(v):
    if not v:
        return -1.0
    m = re.sub(r"[^0-9.]", "", str(v))
    try:
        return float(m) if m else -1.0
    except ValueError:
        return -1.0


def http_get(url, timeout=8, maxbytes=400000):
    req = urllib.request.Request(url, headers=UA)
    with _OPENER.open(req, timeout=timeout) as r:
        return r.status, r.read(maxbytes)


def url_reachable(url, timeout=6):
    """HEAD 优先，失败再 GET；2xx~3xx 视为可达。"""
    if not url:
        return False
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers=UA, method=method)
            with _OPENER.open(req, timeout=timeout) as r:
                if 200 <= r.status < 400:
                    return True
        except urllib.error.HTTPError as e:
            if 200 <= e.code < 400:
                return True
            continue
        except Exception:
            continue
    return False


# ---------------- hot ----------------
def hn_count(query, since_ts, timeout=6):
    url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({
        "query": query, "tags": "story", "hitsPerPage": 0,
        "numericFilters": f"created_at_i>{since_ts}",
    })
    last = None
    for _ in range(2):
        try:
            _, raw = http_get(url, timeout=timeout)
            return int(json.loads(raw.decode("utf-8", "replace")).get("nbHits", 0))
        except Exception as e:
            last = e
            time.sleep(0.6)
    raise last


def bing_count(query, timeout=8):
    """Bing 搜索结果量（国内直连，不走代理），作为 hot 热度权重。"""
    url = "https://cn.bing.com/search?" + urllib.parse.urlencode(
        {"q": query + " AI", "setlang": "zh-CN"})
    last = None
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with _DIRECT.open(req, timeout=timeout) as r:
                body = r.read(400000).decode("utf-8", "replace")
            for pat in (r"([\d,]+)\s*条结果", r"约\s*([\d,]+)\s*条",
                        r'"totalEstimatedMatches":\s*"?([\d,]+)'):
                m = re.search(pat, body)
                if m:
                    return int(m.group(1).replace(",", ""))
            return 0
        except Exception as e:
            last = e
            time.sleep(0.4)
    raise last


def fetch_hot(source="bing"):
    catalog = load_json(ASSETS / "products-catalog.json")
    source = (source or "bing").lower()
    results = []

    if source == "hn":
        week = int(time.time()) - 7 * 86400
        fails = 0
        for p in catalog:
            try:
                n = hn_count(p.get("q") or p["name"], week)
                fails = 0
            except Exception:
                n, fails = 0, fails + 1
            results.append((p, n))
            time.sleep(0.08)
            if fails >= 3 and all(r[1] == 0 for r in results):
                raise RuntimeError("Hacker News 连续请求失败")
        if not any(r[1] > 0 for r in results):
            raise RuntimeError("HN 近7天无匹配")
        src_name, mention_label = "Hacker News", "次提及"
        title = "热门产品 · Hacker News"
        period = "近7天 · 数据源：Hacker News 讨论量"
        footer = "数据源：Hacker News 近7天 story 匹配数（海外源，需能访问外网/代理）"
        hot_label = "近7天相关讨论"
    else:
        fails = 0
        for p in catalog:
            try:
                n = bing_count(p.get("q") or p["name"])
                fails = 0
            except Exception:
                n, fails = 0, fails + 1
            results.append((p, n))
            time.sleep(0.25)
            if fails >= 4 and all(r[1] == 0 for r in results):
                raise RuntimeError("Bing 连续请求失败")
        if not any(r[1] > 0 for r in results):
            raise RuntimeError("Bing 无结果")
        src_name, mention_label = "Bing", "条结果"
        title = "热门产品 · 搜索热度"
        period = "搜索热度 · 数据源：Bing（国内直连，无需代理）"
        footer = "数据源：Bing 搜索结果量（国内直连，可无人值守自动更新）"
        hot_label = "搜索热度合计"

    results.sort(key=lambda x: -x[1])
    hit = [x for x in results if x[1] > 0]
    total = sum(n for _, n in results)
    words = [{"text": p["name"], "weight": n} for p, n in hit]
    ranking = []
    for i, (p, n) in enumerate(hit[:8], 1):
        ranking.append({"rank": i, "name": p["name"], "tag": p.get("tag", ""),
                        "desc": p.get("desc", ""), "mentions": n})
    stats = [
        {"label": "监控 AI 产品词", "value": len(catalog), "unit": "个", "icon": "target",
         "sub": f"数据源：{src_name}"},
        {"label": hot_label, "value": f"{total:,}", "unit": "条", "icon": "bolt",
         "sub": "各产品合计"},
        {"label": "有数据的产品", "value": len(hit), "unit": "个", "icon": "eye",
         "sub": f"占 {len(hit) * 100 // max(1, len(catalog))}%"},
        {"label": "榜首", "value": f"{results[0][1]:,}", "unit": "条", "icon": "trend",
         "sub": results[0][0]["name"]},
    ]
    return {
        "type": "hot",
        "meta": {"title": title, "period": period, "updated": now_str(),
                 "footer": footer, "mention_label": mention_label},
        "stats": stats, "words": words, "ranking": ranking,
    }


# ---------------- intel ----------------
def fetch_intel():
    cat = load_json(ASSETS / "offers-catalog.json")

    def check(item):
        return item, url_reachable(item.get("url", ""), timeout=8)

    reach = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(check, it) for it in cat]
        for f in as_completed(futs):
            try:
                it, ok = f.result()
                reach[id(it)] = ok
            except Exception:
                pass

    items, reachable = [], 0
    maxv, maxitem = -1.0, None
    for it in cat:
        ok = reach.get(id(it), False)
        tags = list(it.get("tags") or [])
        if ok:
            reachable += 1
            if "官网可达" not in tags:
                tags.append("官网可达")
        items.append({
            "category": it.get("category", ""), "tags": tags, "title": it["title"],
            "value": it.get("value", ""),
            "value_label": it.get("value_label", "参考值·以官网为准"),
            "region": it.get("region", ""), "deadline": it.get("deadline", ""),
            "verified_at": now_str() if ok else "",
            "desc": it.get("desc", ""), "conditions": it.get("conditions", ""),
            "warning": it.get("warning", ""), "status": it.get("status", ""),
            "collected": False, "url": it.get("url", ""),
        })
        nv = parse_val(it.get("value"))
        if nv > maxv:
            maxv, maxitem = nv, it

    # 置顶：优先 featured，否则取额度最高的
    featured = next((it for it in cat if it.get("featured")), None)
    spot_item = featured or maxitem
    spotlight = None
    if spot_item is not None:
        spotlight = {"title": spot_item["title"], "badge": "推荐可领",
                     "value": spot_item.get("value", ""), "desc": spot_item.get("desc", ""),
                     "source": "精选羊毛 · 以官网为准"}
    no_card = sum(1 for it in cat if "免信用卡" in (it.get("tags") or []))
    domestic = sum(1 for it in cat if "国内可领" in (it.get("tags") or []))
    free_tier = sum(1 for it in cat if "免费" in (it.get("category") or ""))
    stats = [
        {"label": "收录 AI 羊毛", "value": len(cat), "unit": "条", "icon": "target",
         "sub": "精选可领清单"},
        {"label": "免信用卡", "value": no_card, "unit": "条", "icon": "star",
         "sub": "注册即可领"},
        {"label": "国内直领", "value": domestic, "unit": "条", "icon": "eye",
         "sub": "无需外币卡"},
        {"label": "长期免费层", "value": free_tier, "unit": "条", "icon": "clock",
         "sub": "非限时·长期可用"},
    ]
    return {
        "type": "intel",
        "meta": {"title": "当前可领 AI 羊毛", "scan_interval": "每 2 小时自动扫描",
                 "updated": now_str(),
                 "footer": "数据源：内置精选 AI 模型羊毛清单 · “官网可达”为本机探活结果，受网络影响；额度与活动以各官网为准"},
        "stats": stats, "spotlight": spotlight,
        "filters": ["全部", "新用户赠额", "免费层", "免费模型", "国内可领",
                    "免信用卡", "限时活动", "我的收藏"],
        "items": items,
    }


# ---------------- proxy check ----------------
COMMON_PROXY_PORTS = (7890, 7891, 1080, 1087, 10808, 10809, 7897, 8080, 8888, 2080)


def probe_local_proxies():
    found = []
    for p in COMMON_PROXY_PORTS:
        s = socket.socket()
        s.settimeout(0.3)
        try:
            s.connect(("127.0.0.1", p))
            found.append(p)
        except Exception:
            pass
        finally:
            s.close()
    return found


def _one_hn(timeout=6):
    """单次 HN 请求（不走重试），用于连通性测试。"""
    url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({
        "query": "Claude", "tags": "story", "hitsPerPage": 0,
        "numericFilters": f"created_at_i>{int(time.time()) - 7 * 86400}",
    })
    _, raw = http_get(url, timeout=timeout)
    return int(json.loads(raw.decode("utf-8", "replace")).get("nbHits", 0))


def do_check(proxy):
    global _OPENER
    print("== 代理与连通性检查 ==")
    print("当前生效代理:", proxy or "(无，使用系统/环境代理)")
    envs = {k: v for k, v in os.environ.items()
            if k.lower() in ("http_proxy", "https_proxy", "all_proxy")}
    print("环境变量代理:", envs or "(无)")
    local = probe_local_proxies()
    print("本机常见代理端口开放:", [f"127.0.0.1:{p}" for p in local] or "(无)")
    cands = [("直连/系统", None)] + [(f"127.0.0.1:{p}", f"http://127.0.0.1:{p}") for p in local]
    print("测试访问 Hacker News：")
    for label, px in cands:
        old = _OPENER
        set_proxy(px)
        try:
            n = _one_hn(timeout=6)
            print(f"  [{label}] OK 连通  nbHits={n}")
        except Exception as e:
            print(f"  [{label}] 失败 {type(e).__name__}: {str(e)[:50]}")
        finally:
            _OPENER = old
    print("\n若某个 127.0.0.1:端口 显示 OK，把它填进 config.json 的 \"proxy\"（如 http://127.0.0.1:7890），")
    print("或设置环境变量 HTTPS_PROXY。之后定时任务就会走代理取真实数据。")


# ---------------- main ----------------
def main():
    _safe_stdout()
    ap = argparse.ArgumentParser(description="情报看板雷达取数脚本")
    ap.add_argument("--kind", choices=["hot", "intel"], help="hot 或 intel")
    ap.add_argument("--out", help="输出 JSON 路径")
    ap.add_argument("--check", action="store_true", help="只做代理/连通性自检，不取数")
    args = ap.parse_args()

    # 解析代理：环境变量优先，其次 config.json 的 proxy 字段（空则用系统/环境代理）
    cfg = {}
    try:
        cfg = load_json(SKILL / "config.json")
    except Exception:
        pass
    proxy = (os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
             or os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy")
             or cfg.get("proxy") or "").strip()
    set_proxy(proxy)

    if args.check:
        do_check(proxy)
        return
    if args.kind not in ("hot", "intel"):
        ap.error("--kind hot|intel 必填")
    if not args.out:
        ap.error("--out 必填（或使用 --check 只做自检）")

    cache_file = CACHE_DIR / f"{args.kind}.json"
    try:
        hot_source = os.environ.get("RADAR_HOT_SOURCE") or cfg.get("hot_source", "bing")
        data = fetch_hot(hot_source) if args.kind == "hot" else fetch_intel()
        try:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
        print("[OK] 在线取数成功（已缓存）", file=sys.stderr)
    except Exception as e:
        if cache_file.exists():
            data = load_json(cache_file)
            data.setdefault("meta", {})["updated"] = now_str()
            data["meta"]["footer"] = f"⚠ 在线取数失败，显示上次成功数据；{e}"
            print(f"[warn] 在线取数失败，使用缓存：{e}", file=sys.stderr)
        else:
            data = load_json(ASSETS / f"sample-{args.kind}.json")
            data.setdefault("meta", {})["updated"] = now_str()
            data["meta"]["footer"] = "⚠ 在线取数失败且无缓存，当前为示例数据，请检查网络/数据源"
            print(f"[warn] 在线取数失败且无缓存，回退示例：{e}", file=sys.stderr)

    out = Path(args.out)
    if not out.is_absolute():
        out = SKILL / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.kind == "hot":
        detail = f"词 {len(data.get('words', []))} / 榜 {len(data.get('ranking', []))}"
    else:
        detail = f"情报 {len(data.get('items', []))} 条"
    print(f"[OK] fetch {args.kind} {detail} -> {out}")


if __name__ == "__main__":
    main()
