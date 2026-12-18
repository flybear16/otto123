#!/usr/bin/env python3
"""Verify every quote in quotes/rows.tsv against pages/<slug>/page.txt,
then append verified rows to sources.tsv one line at a time.
Usage: python3 -I verify_and_append.py [--dry-run]
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS = os.path.join(BASE, "quotes", "rows.tsv")
TSV = os.path.join(BASE, "sources.tsv")
FETCH_DATE = "2026-12-17"


def collapse(s):
    return re.sub(r"\s+", "", s)


def main():
    dry = "--dry-run" in sys.argv
    with open(ROWS, encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f if l.strip()]
    header = lines[0].split("\t")
    assert header == ["slug", "id", "topic", "url", "quote", "fact", "grade"], header
    cache = {}
    ok, bad = 0, []
    rows = []
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) != 7:
            bad.append(("FMT", line[:60], f"got {len(parts)} cols"))
            continue
        slug, rid, topic, url, quote, fact, grade = parts
        if slug not in cache:
            p = os.path.join(BASE, "pages", slug, "page.txt")
            with open(p, encoding="utf-8") as f:
                cache[slug] = f.read()
        page = cache[slug]
        q = quote
        if q in page:
            how = "exact"
        elif collapse(q) and collapse(q) in collapse(page):
            how = "wscollapse"
        else:
            bad.append((rid, slug, "quote not found"))
            continue
        if not (15 <= len(q) <= 100):
            bad.append((rid, slug, f"quote length {len(q)} outside 15-100"))
            continue
        rows.append((rid, topic, url, q, fact, FETCH_DATE, grade, how))
        ok += 1
    for r in rows:
        print(f"OK   {r[0]} [{r[7]}] {r[3]}")
    for b in bad:
        print(f"FAIL {b}")
    print(f"verified {ok}, failed {len(bad)}")
    if bad or dry:
        print("NOT appended (failures or dry-run)")
        return 1
    with open(TSV, "a", encoding="utf-8") as f:
        for r in rows:
            f.write("\t".join(r[:6]) + "\t" + r[6] + "\n")
    print(f"appended {len(rows)} rows to sources.tsv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
