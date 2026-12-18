import json, re, glob, os
BASE = "/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research/pages"
rows = json.load(open(f"{BASE}/zfcg_edu_results.json"))
byid = {r["articleId"]: r for r in rows}
details = []
for f in sorted(glob.glob(f"{BASE}/details/batch*.json")):
    details += json.load(open(f))
def txtfile(aid):
    return f"{BASE}/details/{aid[:16].replace('/','_').replace('+','_').replace('=','_')}.txt"
out = []
for d in details:
    if "err" in d: continue
    lst = byid.get(d["articleId"], {})
    txt = open(txtfile(d["articleId"])).read()
    rec = {"articleId": d["articleId"], "title": (d.get("title") or lst.get("title") or "")[:80],
      "projectName": (d.get("projectName") or lst.get("projectName") or "")[:80],
      "projectCode": d.get("projectCode"), "publishDate": lst.get("publishDate"),
      "purchaseName": lst.get("purchaseName"), "districtName": lst.get("districtName"),
      "procurementMethod": lst.get("procurementMethod"), "budget": lst.get("budgetPrice"),
      "url": "https://zfcg.czt.zj.gov.cn/site/detail?parentId=600007&articleId=" + d["articleId"]}
    # award table: line starting with 序号 | ... 中标供应商名称
    m = re.search(r'序号[^\n]*中标[（(]成交[)）]金额[^\n]*\n([^\n]+)', txt)
    if m:
        cols = [c.strip() for c in m.group(1).split("|")]
        # amount col contains 总价：xxx（元）
        for c in cols:
            am = re.search(r'(总价|金额)[：:]\s*([0-9,，.]+)', c)
            if am and not rec.get("amount"):
                rec["amount"] = am.group(2).replace(",","").replace("，","")
        sup = [c for c in cols if re.search(r'公司|厂|中心|店|所|集团|社|部', c) and not re.search(r'省|市$|路|号', c[:6])]
        if sup: rec["supplier"] = re.sub(r'^(牵头供应商[：:]|中标供应商[：:]|成交供应商[：:])', '', sup[0]).split(" 投标联合体")[0].split("，")[0].strip()[:60]
    if not rec.get("amount"):
        am = re.search(r'(中标|成交)[（(]成交[)）]?[金额总价]{2}[：:（(]\s*([0-9,，.]+)', txt)
        if am: rec["amount"] = am.group(2).replace(",","").replace("，","")
    # small-amount (非政府采购/自行采购) format: 成交供应商：xxx 成交金额：xxx
    if not rec.get("supplier"):
        m = re.search(r'(成交供应商|中标供应商|供应商名称)[：:]\s*([^\n|,，]{4,60}(?:公司|中心|厂|经营部|事务所|工作室|合伙企业))', txt)
        if m: rec["supplier"] = m.group(2).strip()[:60]
    if not rec.get("amount"):
        m = re.search(r'(成交金额|中标金额|成交总价|中标总价)[：:]\s*([0-9,，.]+)\s*元?', txt)
        if m: rec["amount"] = m.group(2).replace(",","").replace("，","")
        if rec.get("amount") and len(rec["amount"]) < 5: rec["amount"] += "0000"  # unlikely; guard
    rec["is_school"] = bool(re.search(r'(小学|初级中学|中学|教育局|学校|少年宫|幼儿园|职业技术|教育局限|教育技术中心)', rec["purchaseName"] or "")) or bool(re.search(r'(中小学|义务教育|中小学校)', rec["projectName"]))
    out.append(rec)
json.dump(out, open(f"{BASE}/parsed2.json","w"), ensure_ascii=False, indent=1)
sch = [r for r in out if r["is_school"] and r.get("supplier") and r.get("amount")]
print("school records with supplier+amount:", len(sch))
for r in sorted(sch, key=lambda x: x["publishDate"] or 0):
    print(r["publishDate"], "|", r["districtName"], "|", r["projectName"][:45], "|", r["supplier"][:30], "|", r["amount"], "|", r["url"][:60])
