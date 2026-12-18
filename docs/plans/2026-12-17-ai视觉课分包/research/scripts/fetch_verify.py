#!/usr/bin/env python3
"""Fetch pages, extract text, verify verbatim quotes, append sources.tsv rows.

Usage (always: python3 -I fetch_verify.py <cmd> ...):
  fetch <url> <slug>            download page -> pages/<slug>.html + pages/<slug>.txt
  verify <slug> <quote>         check quote is a verbatim contiguous substring of pages/<slug>.txt
  reverify                      re-verify every quote currently registered in sources.tsv
  row <slug> <id> <topic> <grade> <fact> <quote>   verify quote then append one TSV line
                                  (url taken from pages/<slug>.url, fetched_at from mtime)
"""
import html as htmllib
import os
import re
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # research/
PAGES = os.path.join(BASE, "pages")
TSV = os.path.join(BASE, "sources.tsv")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0.0.0 Safari/537.36")


def norm(s):
    # collapse all whitespace to single spaces so contiguous text matches
    s = s.replace("\u00a0", " ").replace("\u200b", "")
    return re.sub(r"\s+", " ", s).strip()


def extract_text(html):
    html = re.sub(r"(?is)<(script|style|noscript|svg|template)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?is)<!--.*?-->", " ", html)
    parts = []

    def repl(m):
        tag = m.group(1).lower()
        if tag in ("br", "p", "div", "li", "tr", "h1", "h2", "h3", "h4", "td", "th", "section"):
            return " "
        return ""

    html = re.sub(r"(?i)<(/?[a-z][a-z0-9_-]*)([^>]*)>", repl, html)
    text = htmllib.unescape(html)
    return norm(text)


def cmd_fetch(url, slug):
    os.makedirs(PAGES, exist_ok=True)
    html_path = os.path.join(PAGES, slug + ".html")
    txt_path = os.path.join(PAGES, slug + ".txt")
    url_path = os.path.join(PAGES, slug + ".url")
    r = subprocess.run(
        ["curl", "-L", "--max-time", "60", "--compressed", "-A", UA,
         "-o", html_path, "-sS", "-w", "%{http_code} %{url_effective}", url],
        capture_output=True, text=True)
    code = r.stdout.strip()
    with open(url_path, "w") as f:
        f.write(r.stdout.split(" ", 1)[1] if " " in r.stdout else url)
    raw = open(html_path, "rb").read().decode("utf-8", "replace")
    text = extract_text(raw)
    with open(txt_path, "w") as f:
        f.write(text)
    print(f"{slug}: http={code} bytes={len(raw)} textchars={len(text)}")


def load(slug):
    with open(os.path.join(PAGES, slug + ".txt")) as f:
        return norm(f.read())


def do_verify(slug, quote, quiet=False):
    text = load(slug)
    q = norm(quote)
    ok = q in text
    if not ok:
        # try to locate a fuzzy anchor for diagnosis
        probe = q[:40]
        idx = text.find(probe)
        ctx = text[max(0, idx - 60):idx + len(q) + 60] if idx >= 0 else ""
        print(f"NOT-IN-PAGE {slug}: probe_idx={idx} ctx={ctx[:200]!r}")
    else:
        if not quiet:
            print(f"OK {slug}: quote verified ({len(q)} chars)")
    return ok


def cmd_row(slug, sid, topic, grade, fact, quote):
    if not do_verify(slug, quote, quiet=True):
        sys.exit(f"ABORT: quote not verbatim in {slug}")
    url = open(os.path.join(PAGES, slug + ".url")).read().strip()
    fetched = time.strftime("%Y-%m-%d", time.gmtime(os.path.getmtime(os.path.join(PAGES, slug + ".txt"))))
    line = "\t".join([sid, topic, url, quote, fact, fetched, grade]) + "\n"
    with open(TSV, "a") as f:  # append-only, one line per call (shared file)
        f.write(line)
    print(f"APPENDED {sid} ({len(line.split(chr(9)))} fields)")


def cmd_reverify():
    bad = 0
    n = 0
    seen_ids = set()
    with open(TSV) as f:
        header = next(f)
        assert header.startswith("id\t"), "sources.tsv header missing/corrupt"
        for i, line in enumerate(f, start=2):
            line = line.rstrip("\n")
            if not line:
                continue
            fields = line.split("\t")
            if len(fields) != 7:
                print(f"L{i}: BAD FIELD COUNT {len(fields)}")
                bad += 1
                continue
            sid, _topic, url, quote, _fact, _fetched, _grade = fields
            n += 1
            if sid in seen_ids:
                print(f"L{i}: DUPLICATE ID {sid}")
                bad += 1
            seen_ids.add(sid)
            # find page by url
            slug = None
            for fn in os.listdir(PAGES):
                if fn.endswith(".url"):
                    with open(os.path.join(PAGES, fn)) as uf:
                        if uf.read().strip() == url:
                            slug = fn[:-4]
                            break
            if slug is None:
                print(f"L{i} {sid}: no fetched page for {url}")
                bad += 1
                continue
            text = load(slug)
            if norm(quote) not in text:
                print(f"L{i} {sid}: quote NOT verbatim in {slug}")
                bad += 1
    print(f"REVERIFY: {n} rows, {bad} problems")
    sys.exit(1 if bad else 0)


def main():
    cmd = sys.argv[1]
    if cmd == "fetch":
        cmd_fetch(sys.argv[2], sys.argv[3])
    elif cmd == "verify":
        do_verify(sys.argv[2], sys.argv[3])
    elif cmd == "row":
        cmd_row(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7])
    elif cmd == "reverify":
        cmd_reverify()
    else:
        sys.exit("unknown cmd")


if __name__ == "__main__":
    main()
