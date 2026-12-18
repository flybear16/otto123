#!/usr/bin/env python3
"""重新抓取 sources.tsv 里的每个网址，检查引文是否逐字出现在页面文字里。

用法：
    python3 -I check_sources.py                 # 检查全部
    python3 -I check_sources.py --only S2       # 只检查 id 以 S2 开头的行
    python3 -I check_sources.py --no-render     # 不用无头浏览器兜底

输出 verify-report.tsv（与 sources.tsv 同目录），任何一行不是 PASS 或 MANUAL 则退出码为 1。
匹配前两边都去掉空白字符，所以换行和空格差异不算失败。
扫描件 PDF 走 OCR，OCR 结果的标点不可靠，这一类额外做一次忽略标点的比对。
自动检查过不了、但已由人工用别的办法核对过的行，登记在 manual-verify.tsv
（列：id、办法、核对者、时间、说明），报告里标 MANUAL，不计入失败。
"""
import argparse
import csv
import hashlib
import html.parser
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
WS = re.compile(r"[\s\u3000\u00a0\u200b\ufeff]+")
_PUNCT_MAP = {
    "，": ",", "。": ".", "、": ",", "：": ":", "；": ";", "（": "(", "）": ")",
    "“": '"', "”": '"', "‘": "'", "’": "'", "！": "!", "？": "?", "—": "-",
    "–": "-", "《": "<", "》": ">", "【": "[", "】": "]", "\u3000": " ",
}
PUNCT = str.maketrans(_PUNCT_MAP)


def decode(body: bytes) -> str:
    for enc in ("utf-8", "gb18030"):
        try:
            return body.decode(enc)
        except UnicodeDecodeError:
            continue
    return body.decode("utf-8", "ignore")


class TextExtractor(html.parser.HTMLParser):
    """按 HTML 解析取可见文字。不能用正则删 script：页面里的 JS 字符串常带不成对的标签，正则会把正文整段吃掉。"""

    SKIP = {"script", "style", "noscript", "svg", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skipping = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self.SKIP:
            self.skipping += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP and self.skipping:
            self.skipping -= 1

    def handle_data(self, data: str) -> None:
        if not self.skipping:
            self.parts.append(data)


def page_text(raw: str) -> str:
    p = TextExtractor()
    p.feed(raw)
    p.close()
    return WS.sub("", "".join(p.parts))


def _curl(url: str) -> tuple[int, bytes, int]:
    # 用 curl 而不是 requests：本机出网走 socks5 代理，requests 没装 SOCKS 支持，curl 自带。
    # 强制 HTTP/1.1：部分政务站点在 HTTP/2 下会发非法头，curl 报 92 并返回空正文。
    p = subprocess.run(
        ["curl", "-sL", "--http1.1", "-m", "40", "--compressed", "-A", UA,
         "-H", "Accept-Language: zh-CN,zh;q=0.9,en;q=0.8",
         "-w", "\n__STATUS__%{http_code}", url],
        capture_output=True, timeout=60)
    body, _, status = p.stdout.rpartition(b"\n__STATUS__")
    return (int(status) if status.isdigit() else 0), body, p.returncode


def fetch(url: str) -> tuple[int, str]:
    body, code = b"", 0
    for _ in range(4):
        code, body, rc = _curl(url)
        if rc == 0 and body:
            break
        time.sleep(1.5)
    return code, decode(body)


def pdf_text(body: bytes) -> str:
    with tempfile.TemporaryDirectory(prefix="pdf-") as d:
        path = Path(d) / "doc.pdf"
        path.write_bytes(body)
        p = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"],
                           capture_output=True, timeout=60)
        text = WS.sub("", decode(p.stdout))
        if len(text) >= 200:
            return text
        # 没有文字层的扫描件：逐页转图后 OCR
        subprocess.run(["pdftoppm", "-r", "200", "-png", str(path), str(Path(d) / "pg")],
                       capture_output=True, timeout=240)
        pages = []
        for img in sorted(Path(d).glob("pg*.png")):
            o = subprocess.run(["tesseract", str(img), "-", "-l", "chi_sim", "--psm", "6"],
                               capture_output=True, timeout=240)
            pages.append(decode(o.stdout))
        return WS.sub("", "".join(pages))


def office_text(body: bytes) -> str:
    # .doc/.docx/.xls/.xlsx 等附件：用 LibreOffice 转成文本
    with tempfile.TemporaryDirectory(prefix="off-") as d:
        ext = "docx" if body[:2] == b"PK" else "doc"
        src = Path(d) / f"in.{ext}"
        src.write_bytes(body)
        subprocess.run(["soffice", "--headless", "--convert-to", "txt:Text", "--outdir", d, str(src)],
                       capture_output=True, timeout=240)
        out = Path(d) / "in.txt"
        return WS.sub("", decode(out.read_bytes())) if out.exists() else ""


def extract(body: bytes) -> tuple[str, str]:
    if body.startswith(b"%PDF"):
        return pdf_text(body), "pdf"
    if body[:2] == b"PK" or body[:4] == b"\xd0\xcf\x11\xe0":
        return office_text(body), "office"
    raw = decode(body)
    if raw.lstrip()[:1] in "{[":
        # 接口返回的 JSON 里常嵌着整段 HTML（政采云公告），两种取法都留：按 HTML 解析一份，原文去空白一份
        return page_text(raw) + "\n" + WS.sub("", raw), "json"
    return page_text(raw), "http"


def norm(s: str) -> str:
    return s.translate(PUNCT).lower()


def matches(quote: str, text: str, method: str) -> bool:
    if quote and quote in text:
        return True
    return bool(quote) and method == "pdf" and norm(quote) in norm(text)


def render(url: str) -> str:
    with tempfile.TemporaryDirectory(prefix="chk-") as prof:
        p = subprocess.run(
            ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
             f"--user-data-dir={prof}", "--virtual-time-budget=30000", "--timeout=40000",
             f"--user-agent={UA}", "--dump-dom", url],
            capture_output=True, timeout=90)
    return decode(p.stdout)


def check(row: dict, use_render: bool, cache_dir: Path, manual: dict) -> dict:
    sid, url, quote = row["id"], row["url"].strip(), WS.sub("", row["quote"])
    out = {"id": sid, "url": url, "status": "", "method": "http", "result": "FAIL", "note": ""}
    try:
        body, code, method = b"", 0, "http"
        for _attempt in range(3):
            for _ in range(3):
                code, body, rc = _curl(url)
                if rc == 0 and body:
                    break
                time.sleep(1.5)
            out["status"] = f"{code or rc}"
            text, method = extract(body)
            out["method"] = method
            if matches(quote, text, method):
                out["result"] = "PASS"
                break
            time.sleep(2)
        if out["result"] != "PASS" and use_render and method == "http":
            out["method"] = "render"
            if matches(quote, page_text(render(url)), "http"):
                out["result"] = "PASS"
            else:
                out["note"] = "渲染后仍无此引文"
        if out["result"] != "PASS" and not out["note"]:
            out["note"] = "页面文字里没有这段引文"
        name = hashlib.sha1(url.encode()).hexdigest()[:16] + f"-{sid}"
        (cache_dir / name).write_bytes(body)
    except subprocess.TimeoutExpired:
        out["note"] = "抓取或转换超时"
    except OSError as e:
        out["note"] = f"抓取失败 {type(e).__name__}"
    except Exception as e:  # noqa: BLE001 - 报告里要看到任何异常，而不是整次检查中断
        out["note"] = f"异常 {type(e).__name__}: {e}"
    if out["result"] != "PASS" and sid in manual:
        out["result"], out["note"] = "MANUAL", f"{manual[sid]}（自动检查：{out['note']}）"
    return out


def load_manual(base: Path) -> dict:
    path = base / "manual-verify.tsv"
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as f:
        rd = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        keys = next(rd)
        return {c[0]: f"{c[1]}，{c[2]}，{c[3]}：{c[4]}" for c in rd if len(c) >= 5 and c[0]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="只检查 id 以此开头的行")
    ap.add_argument("--no-render", action="store_true", help="不用无头浏览器兜底")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()

    base = Path(__file__).resolve().parent
    cache = base / "pages_check"
    cache.mkdir(exist_ok=True)
    manual = load_manual(base)
    rows, malformed = [], []
    # 按 TSV 原样读，不做 CSV 引号处理：有的引文以英文双引号开头，按 CSV 规则读会被截掉
    with (base / "sources.tsv").open(encoding="utf-8", newline="") as f:
        rd = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        header = next(rd)
        for i, cells in enumerate(rd, start=2):
            if len([c for c in cells if c]) != 7 or not cells[2].startswith("http"):
                malformed.append((i, cells))
                continue
            rows.append(dict(zip(header, cells)))
    rows = [r for r in rows if not a.only or r["id"].startswith(a.only)]

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        results = list(ex.map(lambda r: check(r, not a.no_render, cache, manual), rows))

    with (base / "verify-report.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "result", "method", "status", "url", "note"])
        for o in results:
            w.writerow([o["id"], o["result"], o["method"], o["status"], o["url"], o["note"]])

    passed = sum(o["result"] == "PASS" for o in results)
    manual_n = sum(o["result"] == "MANUAL" for o in results)
    failed = len(results) - passed - manual_n
    print(f"检查 {len(results)} 行：自动通过 {passed}，人工核对 {manual_n}，失败 {failed}，"
          f"格式错误 {len(malformed)} 行")
    for o in results:
        if o["result"] != "PASS":
            print(f"  {o['result']} {o['id']} [{o['method']} {o['status']}] {o['note']}  {o['url']}")
    for i, cells in malformed:
        print(f"  MALFORMED 第 {i} 行：{' | '.join(c[:40] for c in cells)}")
    return 1 if (failed or malformed) else 0


if __name__ == "__main__":
    sys.exit(main())
