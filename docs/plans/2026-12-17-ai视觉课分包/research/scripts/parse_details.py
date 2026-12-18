import json, re, html, glob, os
BASE = "/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research/pages"
def text_of(h):
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S|re.I)
    t = re.sub(r'</(td|th)>', ' | ', t, flags=re.I)
    t = re.sub(r'</(tr|p|div|li|h\d)>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t\xa0\u3000]+', ' ', t)
    t = re.sub(r' ?\| ?\| ?', ' | ', t)
    return t
rows = json.load(open(f"{BASE}/zfcg_edu_results.json"))
byid = {r["articleId"]: r for r in rows}
details = []
for f in sorted(glob.glob(f"{BASE}/details/batch*.json")):
    details += json.load(open(f))
out = []
for d in details:
    if "err" in d: continue
    lst = byid.get(d["articleId"], {})
    txt = text_of(d.get("content") or "")
    rec = {
      "articleId": d["articleId"],
      "title": d.get("title") or lst.get("title"),
      "projectName": d.get("projectName") or lst.get("projectName"),
      "projectCode": d.get("projectCode"),
      "publishDate": lst.get("publishDate"),
      "purchaseName": lst.get("purchaseName"),
      "districtName": lst.get("districtName"),
      "gpCatalogName": lst.get("gpCatalogName"),
      "procurementMethod": lst.get("procurementMethod"),
      "budget": lst.get("budgetPrice"),
      "url": "https://zfcg.czt.zj.gov.cn/site/detail?parentId=600007&articleId=" + d["articleId"],
    }
    m = re.search(r'(中标|成交)(供应商名称|供应商)[^：:]*[：:]\s*([^\n|,，。;；]{4,60}(?:公司|中心|厂|企业|事务所|经营部|合伙|集团|社))', txt)
    rec["supplier"] = m.group(3).strip() if m else None
    m2 = re.search(r'(中标|成交)(金额|总价|价格|报价)[^：:0-9]{0,12}[：:]?\s*([0-9,，.]+)\s*[万]?元?', txt)
    rec["amount_raw"] = m2.group(0)[:60] if m2 else None
    rec["amount_num"] = m2.group(3).replace(",","").replace("，","") if m2 else None
    rec["is_school"] = bool(re.search(r'(中小学|初级中学|实验小学|小学|中学|教育局|教育局限|学校)', rec["purchaseName"] or "")) or bool(re.search(r'(中小学|义务教育)', d.get("projectName") or ""))
    out.append({**rec, "text_len": len(txt)})
    txt_path = f"{BASE}/details/{d['articleId'][:16].replace('/','_').replace('+','_').replace('=','_')}.txt"
    open(txt_path, "w").write(txt)
json.dump(out, open(f"{BASE}/parsed_details.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "parsed")
school = [r for r in out if r["is_school"] and r["supplier"]]
print("school with supplier:", len(school))
withamt = [r for r in out if r["amount_num"]]
print("with amount:", len(withamt))
for r in out[:5]:
    print(r["projectName"], "|", r["supplier"], "|", r["amount_raw"])
