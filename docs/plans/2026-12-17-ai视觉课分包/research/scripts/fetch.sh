#!/bin/bash
# usage: fetch.sh <url> <name>  -> saves pages/<name> (raw) and pages/<name>.txt (text)
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
DIR="/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research/pages"
code=$(curl -sL --compressed --max-time 45 -A "$UA" -H "Accept-Language: zh-CN,zh;q=0.9" -e "http://www.ccgp.gov.cn/" -w "%{http_code}" -o "$DIR/$2.raw" "$1" 2>/dev/null)
echo "HTTP $code $(wc -c < "$DIR/$2.raw" 2>/dev/null)B"
python3 - "$DIR/$2" << 'PYEOF'
import sys, re, html
p = sys.argv[1]
try: t = open(p+'.raw', encoding='utf-8', errors='replace').read()
except: sys.exit(1)
# charset fix
m = re.search(r'charset=["\']?([\w-]+)', t[:2000], re.I)
if m and m.group(1).lower() in ('gb2312','gbk','gb18030'):
    t = open(p+'.raw', 'rb').read().decode('gb18030', errors='replace')
t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', t, flags=re.S|re.I)
t = re.sub(r'<[^>]+>', ' ', t)
t = html.unescape(t)
t = re.sub(r'[ \t\r\xa0\u3000]+', ' ', t)
t = re.sub(r'\n\s*\n+', '\n', t)
open(p+'.txt','w',encoding='utf-8').write(t.strip())
PYEOF
