#!/usr/bin/env python3
"""Fetch a page and/or verify quotes against its extracted text.

Usage (always run with python3 -I from research/ dir):
  fetch <url> <slug> [--pdf]        download + extract text to pages/<slug>/
  check <slug> <quotes.tsv>         verify lines "<id>\t<quote>" against pages/<slug>/page.txt
  text <slug> [start] [len]         print a slice of extracted text
"""
import html
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # research/
PAGES = os.path.join(BASE, "pages")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")


def collapse_ws(s):
    return re.sub(r"\s+", "", s)


def html_to_text(raw):
    s = raw
    s = re.sub(r"(?is)<script.*?</script>", " ", s)
    s = re.sub(r"(?is)<style.*?</style>", " ", s)
    s = re.sub(r"(?is)<!--.*?-->", " ", s)
    s = re.sub(r"(?is)<(br|/p|/div|/li|/tr|/h[1-6]|/td|/th)[^>]*>", "\n", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html.unescape(s)
    s = s.replace("\u00a0", " ").replace("\u3000", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()


def decode(raw):
    for enc in ("utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def fetch(url, slug, is_pdf=False):
    d = os.path.join(PAGES, slug)
    os.makedirs(d, exist_ok=True)
    raw_path = os.path.join(d, "page.pdf" if is_pdf else "page.html")
    txt_path = os.path.join(d, "page.txt")
    meta_path = os.path.join(d, "meta.txt")
    cmd = ["curl", "-sL", "--compressed", "-m", "90", "-A", UA, "-w", "%{http_code} %{url_effective}",
           "-o", raw_path, url]
    r = subprocess.run(cmd, capture_output=True)
    info = r.stdout.decode("utf-8", "replace").strip()
    code, final_url = (info.split(" ", 1) + ["?"])[:2]
    size = os.path.getsize(raw_path) if os.path.exists(raw_path) else 0
    if size < 200:
        print(f"FETCH {slug}: too small ({size} bytes), http={code}, url={final_url} "
              f"err={r.stderr.decode('utf-8', 'replace').strip()[:120]}")
        return 1
    if is_pdf:
        subprocess.run(["pdftotext", "-enc", "UTF-8", "-q", raw_path, txt_path], check=False)
    else:
        with open(raw_path, "rb") as f:
            text = html_to_text(decode(f.read()))
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)
    with open(meta_path, "w", encoding="utf-8") as f:
        f.write(f"url={url}\nfinal_url={final_url}\nhttp={code}\n")
    size = os.path.getsize(txt_path)
    with open(txt_path, encoding="utf-8") as f:
        head = f.read(600).replace("\n", " | ")
    print(f"FETCH {slug}: http={code} text={size} chars final={final_url}\nHEAD: {head}")
    return 0


def check(slug, qfile):
    txt_path = os.path.join(PAGES, slug, "page.txt")
    with open(txt_path, encoding="utf-8") as f:
        page = f.read()
    page_c = collapse_ws(page)
    ok = 0
    total = 0
    with open(qfile, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            total += 1
            qid, _, quote = line.partition("\t")
            if quote in page:
                print(f"OK   {qid}: exact match ({len(quote)} chars)")
                ok += 1
            elif collapse_ws(quote) and collapse_ws(quote) in page_c:
                print(f"OK   {qid}: match after whitespace collapse ({len(quote)} chars)")
                ok += 1
            else:
                print(f"MISS {qid}: not found in page text")
    print(f"SUMMARY {slug}: {ok}/{total} verified")
    return 0 if ok == total else 1


def show_text(slug, start, length):
    txt_path = os.path.join(PAGES, slug, "page.txt")
    with open(txt_path, encoding="utf-8") as f:
        t = f.read()
    print(t[int(start):int(start) + int(length)])


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    mode = sys.argv[1]
    if mode == "fetch":
        return fetch(sys.argv[2], sys.argv[3], "--pdf" in sys.argv)
    if mode == "check":
        return check(sys.argv[2], sys.argv[3])
    if mode == "text":
        return show_text(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 0,
                         sys.argv[4] if len(sys.argv) > 4 else 4000)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
