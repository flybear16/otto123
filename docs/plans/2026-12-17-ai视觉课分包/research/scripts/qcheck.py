import sys, os, re, html
def norm(s):
    s = html.unescape(s)
    s = re.sub(r'[ \t\r\xa0\u3000]+', '', s)
    return s
page = sys.argv[1]; quote = sys.argv[2]
if os.path.exists(page + '.txt'): page = page + '.txt'
text = norm(open(page, encoding='utf-8').read())
q = norm(quote)
print("FOUND" if q in text else "NOTFOUND")
