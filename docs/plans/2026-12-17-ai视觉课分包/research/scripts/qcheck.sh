#!/bin/bash
# usage: qcheck.sh <pages/name> "<quote>" -> FOUND / NOTFOUND (whitespace-insensitive but char-continuous)
python3 - "$1" "$2" << 'PYEOF'
import sys, re, html, os
p, quote = sys.argv[1], sys.argv[2]
f = p + '.txt' if os.path.exists(p+'.txt') else (p if os.path.exists(p) else p+'.raw')
def norm(s):
    s = html.unescape(s)
    return re.sub(r'[ \t\r\xa0\u3000]+', '', s)
text = norm(open(f, encoding='utf-8', errors='replace').read())
print("FOUND" if norm(quote) in text else "NOTFOUND")
PYEOF
