import json, re, glob, os, datetime
BASE = "/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research/pages"
def txtfile(aid):
    return f"{BASE}/details/{aid[:16].replace('/','_').replace('+','_').replace('=','_')}.txt"
rows = json.load(open(f"{BASE}/zfcg_edu_results.json"))
byid = {r["articleId"]: r for r in rows}
CITY = {"3301":"杭州","3302":"宁波","3303":"温州","3304":"嘉兴","3305":"湖州","3306":"绍兴","3307":"金华","3308":"衢州","3309":"舟山","3310":"台州","3311":"丽水","3399":"省本级"}
def dstr(ts):
    return datetime.datetime.fromtimestamp(ts/1000).strftime("%Y-%m-%d") if ts else ""
out = []
for d in sorted(glob.glob(f"{BASE}/details/batch*.json")):
    for det in json.load(open(d)):
        if "err" in det: continue
        lst = byid.get(det["articleId"], {})
        txt = open(txtfile(det["articleId"])).read()
        aid = det["articleId"]
        rec = {"articleId": aid, "projectName": (det.get("projectName") or lst.get("projectName") or "").strip(),
               "purchaseName": (lst.get("purchaseName") or "").strip(),
               "city": CITY.get((lst.get("districtCode") or "ZZ")[:4], lst.get("districtName") or ""),
               "date": dstr(lst.get("publishDate")), "budget": lst.get("budgetPrice"),
               "method": lst.get("procurementMethod"),
               "url": "https://zfcg.czt.zj.gov.cn/site/detail?parentId=600007&articleId=" + aid,
               "gpCatalog": lst.get("gpCatalogName")}
        # award table parse
        m = re.search(r'序号[^\n]*中标[（(]成交[)）]金额[^\n]*\n1?\s*\|([^\n]+)', txt)
        if m:
            cols = [c.strip() for c in m.group(1).split("|")]
            for c in cols:
                am = re.search(r'(总价|金额|报价|投标总报价|投标报价)[：:]\s*([0-9,，.]+)', c)
                if am and not rec.get("amount"): rec["amount"] = am.group(2).replace(",","").replace("，","")
            for c in cols:
                if re.search(r'(有限公司|有限责|股份|集团|经营部|厂|中心|工作室|事务所)', c) and "收费" not in c:
                    rec["supplier"] = c.split(" 投标联合体")[0].split("，")[0].strip()
                    break
        if not rec.get("supplier"):
            m = re.search(r'(成交供应商|中标供应商|供应商名称)[：:]\s*([^\n|,，]{4,60}(?:公司|中心|经营部|厂))', txt)
            if m: rec["supplier"] = m.group(2).strip()
        if not rec.get("amount"):
            m = re.search(r'(成交金额|中标金额|成交总价|中标总价|预算金额)[：:（(]\s*([0-9,，.]+)', txt)
            if m: rec["amount"] = m.group(2).replace(",","").replace("，","")
        rec["is_school"] = bool(re.search(r'(小学|初级中学|中学|教育局|学校|少年宫|幼儿园|职业技术|教育技术中心)', rec["purchaseName"])) or bool(re.search(r'(中小学|义务教育|中小学校)', rec["projectName"]))
        if rec["is_school"] and rec.get("supplier") and rec.get("amount"):
            out.append(rec)
json.dump(out, open(f"{BASE}/final_records.json","w"), ensure_ascii=False, indent=1)
print(len(out), "records")
for r in sorted(out, key=lambda x: x["date"]):
    print(r["date"], r["city"], "|", r["projectName"][:44], "|", r["supplier"][:34], "|", r["amount"])
