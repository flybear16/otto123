#!/usr/bin/env python3
"""S6 专用：抓一个商品页（curl 或无头 chrome 渲染），存 pages/，打印含价格数字的上下文。

用法：
    python3 -I s6_fetch.py <url> <prefix> [--curl]        # 默认用无头 chrome 渲染
    python3 -I s6_fetch.py <url> <prefix> --curl --mobile # curl + 手机 UA
输出：
    pages/<prefix>.html   渲染后的 DOM / curl 原始 HTML
    pages/<prefix>.url    网址
    pages/<prefix>.txt    可见文字（与 check_sources.py 同一抽取逻辑）
并打印：标题行、含 ¥/$/价格的文字行（行首标 index 便于引用）。
"""
import argparse
import html.parser
import re
import subprocess
import tempfile
import sys
from pathlib import Path

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
UA_MOBILE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
             "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
WS = re.compile(r"[\s\u3000\u00a0\u200b\ufeff]+")


def decode(body: bytes) -> str:
    for enc in ("utf-8", "gb18030"):
        try:
            return body.decode(enc)
        except UnicodeDecodeError:
            continue
    # 与 check_sources.py 相同的兜底：GBK 页面有脏字节时按 GBK 忽略解码。
    return body.decode("gb18030", "ignore")


class TextExtractor(html.parser.HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skipping = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skipping += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skipping:
            self.skipping -= 1

    def handle_data(self, data):
        if not self.skipping:
            self.parts.append(data)


def page_text(raw: str) -> str:
    p = TextExtractor()
    p.feed(raw)
    p.close()
    return "".join(p.parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("prefix")
    ap.add_argument("--curl", action="store_true")
    ap.add_argument("--mobile", action="store_true")
    a = ap.parse_args()

    base = Path(__file__).resolve().parent.parent / "pages"
    base.mkdir(exist_ok=True)

    if a.curl:
        ua = UA_MOBILE if a.mobile else UA
        p = subprocess.run(
            ["curl", "-sL", "--http1.1", "-m", "40", "--compressed", "-A", ua,
             "-H", "Accept-Language: zh-CN,zh;q=0.9,en;q=0.8", a.url],
            capture_output=True, timeout=60)
        raw = decode(p.stdout)
    else:
        with tempfile.TemporaryDirectory(prefix="s6chk-") as prof:
            p = subprocess.run(
                ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
                 f"--user-data-dir={prof}", "--virtual-time-budget=15000",
                 "--timeout=30000", f"--user-agent={UA}", "--dump-dom", a.url],
                capture_output=True, timeout=90)
        raw = decode(p.stdout)

    if len(raw) < 500:
        print(f"抓取失败：仅 {len(raw)} 字节", file=sys.stderr)
        return 1

    (base / f"{a.prefix}.html").write_text(raw, encoding="utf-8")
    (base / f"{a.prefix}.url").write_text(a.url, encoding="utf-8")
    text = page_text(raw)
    (base / f"{a.prefix}.txt").write_text(text, encoding="utf-8")

    m = re.search(r"<title>([^<]{0,200})", raw)
    if m:
        print("TITLE:", html.parser.unescape(m.group(1)).strip()[:150])
    # 打印含价格线索的行
    for i, line in enumerate(line.strip() for line in text.splitlines()):
        if not line:
            continue
        if re.search(r"[¥￥]\s*[0-9]|[0-9]\s*[¥￥]|价格|￥[0-9]", line):
            print(f"[{i}] {line[:180]}")
    print(f"OK: {len(raw)} 字节 -> pages/{a.prefix}.html/.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
