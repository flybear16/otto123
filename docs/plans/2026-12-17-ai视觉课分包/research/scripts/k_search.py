#!/usr/bin/env python3
"""浙江政采网检索：POST /portal/all 搜公告，/portal/detail 取全文。

    python3 -I scripts/k_search.py search <关键词> [页码]
    python3 -I scripts/k_search.py detail <articleId> [关键词grep]
"""
import json
import subprocess
import sys
import time
import urllib.parse

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def post(url, body):
    p = subprocess.run(
        ["curl", "-sL", "--http1.1", "-m", "40", "--compressed", "-A", UA,
         "-H", "Content-Type: application/json", "-X", "POST", url,
         "-d", json.dumps(body, ensure_ascii=False)],
        capture_output=True, timeout=60)
    return json.loads(p.stdout.decode("utf-8", "replace"))


def get(url):
    p = subprocess.run(
        ["curl", "-sL", "--http1.1", "-m", "40", "--compressed", "-A", UA, url],
        capture_output=True, timeout=60)
    return json.loads(p.stdout.decode("utf-8", "replace"))


def search(kw, page=1):
    now = int(time.time() * 1000)
    r = post("https://zfcg.czt.zj.gov.cn/portal/all", {
        "keyword": kw, "firstCode": "", "secondCode": "", "districtCode": [],
        "publishDateBegin": None, "publishDateEnd": now,
        "pageNo": page, "pageSize": 20, "isTitleSearch": None, "order": "desc"})
    return r["result"]["data"]["data"] or []


def detail(aid):
    r = get("https://zfcg.czt.zj.gov.cn/portal/detail?articleId=" + urllib.parse.quote(aid))
    return r["result"]["data"]


def main():
    cmd = sys.argv[1]
    if cmd == "search":
        rows = search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
        for r in rows:
            print(r["publishDate"], "|", r["articleId"], "|", r["title"][:80])
    elif cmd == "detail":
        d = detail(sys.argv[2])
        txt = d.get("content") or d.get("contentHtml") or json.dumps(d, ensure_ascii=False)
        import re
        txt = re.sub(r"<[^>]+>", " ", txt)
        import html as h
        txt = h.unescape(txt)
        txt = txt.replace("&nbsp;", " ")
        kw = sys.argv[3] if len(sys.argv) > 3 else ""
        print("TITLE:", d.get("title"))
        if kw:
            idx = 0
            shown = 0
            while shown < 20:
                i = txt.find(kw, idx)
                if i < 0:
                    break
                print("...", txt[max(0, i - 100):i + 160].replace("\n", " "))
                idx = i + 1
                shown += 1
        else:
            print(txt[:3000])


if __name__ == "__main__":
    main()
