#!/usr/bin/env python3
"""K 段来源登记辅助：抓页面、核对引文逐字一致后追加 sources.tsv。

用法（-I 隔离模式）：
    python3 -I scripts/k_agent.py text <url>            # 打印页面可见文字（截取）
    python3 -I scripts/k_agent.py grep <url> <关键词>    # 打印含关键词的页面文字片段
    python3 -I scripts/k_agent.py render <url>          # 无头浏览器渲染后的可见文字
    python3 -I scripts/k_agent.py add                   # 从 stdin 读 JSON 行数组，逐条核对后追加

add 的输入格式（JSON 数组，每条）：
    {"topic":..., "url":..., "quote":..., "fact":..., "grade":"primary|secondary"}
quote 必须在页面（先 curl，失败再渲染）文字里逐字出现（去空白后比对），否则拒绝并退出码 1。
id 自动从现有 K- 最大编号续起；fetched_at 用今天日期。
"""
import json
import sys
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import check_sources as cs  # noqa: E402

TODAY = date.today().isoformat()


def page_text_of(url: str) -> tuple[str, str]:
    """返回 (页面可见文字, 取文方式)。curl 优先，空/异常再渲染。"""
    code, text = cs.fetch(url)
    if text and cs.page_text(text).strip():
        return cs.page_text(text), f"http({code})"
    dom = cs.render(url)
    return cs.page_text(dom), "render"


def json_strings(obj):
    """递归收集 JSON 里所有字符串值。"""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from json_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from json_strings(v)


def text_with_quote_fallback(url: str, quote: str) -> tuple[str, str]:
    """curl 文字 → JSON 字符串值 → 无头浏览器渲染，三级核对。"""
    code, text = cs.fetch(url)
    how = f"http({code})"
    q = cs.WS.sub("", quote)
    if text:
        t = cs.page_text(text)
        if q in t:
            return t, how
        if text.lstrip().startswith("{"):
            try:
                jt = cs.WS.sub("", cs.page_text(" ".join(json_strings(json.loads(text)))))
            except Exception:  # noqa: BLE001
                jt = ""
            if q in jt:
                return jt, how + "+json"
    dom = cs.render(url)
    t2 = cs.page_text(dom)
    if q in t2:
        return t2, how + "+render"
    return (t if t else t2), how + "+render"


def next_id(existing: set[str]) -> str:
    n = 1
    while f"K-{n:03d}" in existing:
        n += 1
    return f"K-{n:03d}"


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "text":
        t, how = page_text_of(sys.argv[2])
        print(f"[{how}] len={len(t)}")
        print(t[:6000])
    elif cmd == "grep":
        t, how = page_text_of(sys.argv[2])
        kw = sys.argv[3]
        print(f"[{how}] len={len(t)}")
        idx = 0
        hits = 0
        while True:
            i = t.find(kw, idx)
            if i < 0 or hits >= 12:
                break
            print("---")
            print(t[max(0, i - 120):i + 200])
            idx = i + 1
            hits += 1
        if not hits:
            print("(无命中)")
    elif cmd == "render":
        dom = cs.render(sys.argv[2])
        t = cs.page_text(dom)
        print(f"[render] len={len(t)}")
        print(t[:6000])
    elif cmd == "add":
        rows = json.load(sys.stdin)
        src = BASE / "sources.tsv"
        existing = set()
        with src.open(encoding="utf-8") as f:
            for line in f:
                existing.add(line.split("\t", 1)[0])
        added, failed = [], []
        for r in rows:
            url, quote = r["url"], r["quote"]
            try:
                text, how = text_with_quote_fallback(url, quote)
            except Exception as e:  # noqa: BLE001
                failed.append((r["fact"], f"抓取异常 {type(e).__name__}"))
                continue
            q = cs.WS.sub("", quote)
            if not (10 <= len(quote.strip()) <= 100):
                failed.append((r["fact"], f"引文长度 {len(quote.strip())} 不在 10-100"))
                continue
            if q not in text:
                failed.append((r["fact"], f"引文不在页面文字里 [{how}]"))
                continue
            sid = next_id(existing)
            existing.add(sid)
            line = "\t".join([sid, r["topic"], url, quote, r["fact"], TODAY, r.get("grade", "primary")])
            with src.open("a", encoding="utf-8", newline="") as f:
                f.write(line + "\n")
            added.append(f"{sid} <- {r['fact'][:50]}")
        for a in added:
            print("OK", a)
        for fact, why in failed:
            print("REJECT", fact[:50], "|", why)
        return 1 if failed else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
