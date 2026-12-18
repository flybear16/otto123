import sys, os, re, html, subprocess

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
BASE = os.path.join(os.path.dirname(__file__), '..', 'pages')

def totext(htmltext):
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', htmltext, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t\r\xa0\u3000]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    return t.strip()

def fetch(url, name):
    out = os.path.join(BASE, name)
    r = subprocess.run(['curl', '-sL', '-m', '50', '-A', UA,
                        '-H', 'Accept-Language: zh-CN,zh;q=0.9',
                        '--compressed', '-o', out, '-w', '%{http_code} %{size_download}',
                        url], capture_output=True, text=True)
    if not os.path.exists(out):
        print(f"FAIL {url}: {r.stdout} {r.stderr}")
        return False
    raw = open(out, 'rb').read()
    txt = raw.decode('utf-8', errors='replace')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(txt)
    with open(out + '.txt', 'w', encoding='utf-8') as f:
        f.write(totext(txt))
    print(f"OK {r.stdout} -> {name}")
    return True

if __name__ == '__main__':
    if sys.argv[1] == '--totext':
        # --totext <name> : re-extract text from an already downloaded page
        path = os.path.join(BASE, sys.argv[2])
        raw = open(path, encoding='utf-8', errors='replace').read()
        open(path + '.txt', 'w', encoding='utf-8').write(totext(raw))
        print('totext done', sys.argv[2])
    else:
        fetch(sys.argv[1], sys.argv[2])
