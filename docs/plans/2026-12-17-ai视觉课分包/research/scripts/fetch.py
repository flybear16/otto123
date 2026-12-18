import sys, os, re, html, urllib.request, ssl, gzip, io
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
def fetch(url, name):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept":"text/html,application/xhtml+xml,*/*", "Accept-Language":"zh-CN,zh;q=0.9", "Accept-Encoding":"gzip"})
    try:
        with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
            raw = r.read()
            enc = r.headers.get_content_charset() or 'utf-8'
            if raw[:2]==b'\x1f\x8b': raw = gzip.decompress(raw)
            try: text = raw.decode(enc, errors='replace')
            except Exception: text = raw.decode('utf-8', errors='replace')
            out = os.path.join(os.path.dirname(__file__), '..', 'pages', name)
            with open(out, 'w', encoding='utf-8') as f: f.write(text)
            print(f"OK {r.status} {len(raw)}B -> {name}")
    except Exception as e:
        print(f"FAIL {url}: {e}")
def totext(htmltext):
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', htmltext, flags=re.S|re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t\r\xa0\u3000]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    return t.strip()
if __name__ == "__main__":
    fetch(sys.argv[1], sys.argv[2])
    # also write extracted text
    path = os.path.join(os.path.dirname(__file__), '..', 'pages', sys.argv[2])
    if os.path.exists(path):
        raw = open(path, encoding='utf-8').read()
        txt = totext(raw)
        with open(path + '.txt', 'w', encoding='utf-8') as f: f.write(txt)
