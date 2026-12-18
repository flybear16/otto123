import json, re, glob, os
BASE = "/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research/pages"
rows = json.load(open(f"{BASE}/zfcg_edu_results.json"))
byid = {r["articleId"]: r for r in rows}
details = []
for f in sorted(glob.glob(f"{BASE}/details/batch*.json")):
    details += json.load(open(f))
def txtfile(aid):
    return f"{BASE}/details/{aid[:16].replace('/','_').replace('+','_').replace('=','_')}.txt"
pat_course = re.compile(r'(课程|课时|培训|师资|教案|教学资源|课程资源|平台服务|服务费|按.{0,4}(元|套|课时|人|天|年))')
pat_price = re.compile(r'([^\n|]{2,40}?)\s*\|\s*([0-9]{1,6})\s*\|\s*([0-9,，.]+)\s*\|\s*([0-9,，.]+)\s*[\n|]')
hits = []
for d in details:
    if "err" in d: continue
    txt = open(txtfile(d["articleId"])).read()
    lst = byid.get(d["articleId"], {})
    # find table lines mentioning course/training with a price
    lines = [l for l in txt.split("\n") if pat_course.search(l) and re.search(r'[0-9]{2,}', l) and "|" in l]
    inter = [l for l in txt.split("\n") if re.search(r'(课时|人次|人天|按套|按校|每校|每年服务|元/)', l)][:6]
    if lines or inter:
        hits.append({"projectName": (d.get("projectName") or "")[:70], "purchase": lst.get("purchaseName"), "date": lst.get("publishDate"), "aid": d["articleId"], "course_lines": lines[:8], "unit_lines": inter[:6]})
json.dump(hits, open(f"{BASE}/unit_price_hits.json","w"), ensure_ascii=False, indent=1)
print(len(hits), "docs with course/training price lines")
for h in hits[:14]:
    print("=", h["projectName"])
    for l in h["course_lines"][:4]: print("   ", l[:150])
