import sys, os, re, html

BASE = os.path.join(os.path.dirname(__file__), '..')
TSV = os.path.join(BASE, 'sources.tsv')

def norm(s):
    s = html.unescape(s)
    s = re.sub(r'[ \t\r\xa0\u3000\n\x0b\x0c]+', '', s)
    return s

def main():
    # usage: append_row.py <id> <topic> <url> <page_name> <quote> <fact> <grade>
    rid, topic, url, page, quote, fact, grade = sys.argv[1:8]
    path = os.path.join(BASE, 'pages', page)
    if not os.path.exists(path):
        print(f"ABORT page missing: {path}")
        sys.exit(1)
    if not os.path.exists(path + '.txt'):
        raw = open(path, encoding='utf-8', errors='replace').read()
        open(path + '.txt', 'w', encoding='utf-8').write(raw)
    text = norm(open(path + '.txt', encoding='utf-8').read())
    q = norm(quote)
    if not (15 <= len(q) <= 100):
        print(f"ABORT quote length {len(q)} out of 15-100: {quote}")
        sys.exit(1)
    if q not in text:
        print(f"ABORT quote NOT found in {page}: {quote}")
        sys.exit(1)
    from datetime import date
    today = date.today().isoformat()
    row = [rid, topic, url, quote, fact, today, grade]
    line = '\t'.join(row) + '\n'
    with open(TSV, 'a', encoding='utf-8') as f:
        f.write(line)
    print(f"APPENDED {rid} quote_ok len={len(q)}")

if __name__ == '__main__':
    main()
