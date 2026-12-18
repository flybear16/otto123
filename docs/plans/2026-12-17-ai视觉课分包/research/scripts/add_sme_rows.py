# -*- coding: utf-8 -*-
import json, re, subprocess, tempfile, os
BASE = "/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
WS = re.compile(r"[\s\u3000\u00a0\u200b\ufeff]+")
def ws(s): return WS.sub("", s)
def pdf_text(url):
    b = subprocess.run(["curl","-sL","--http1.1","-m","40","--compressed","-A",UA,url],capture_output=True,timeout=60).stdout
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f: f.write(b); p=f.name
    out = subprocess.run(["pdftotext","-enc","UTF-8",p,"-"],capture_output=True,timeout=60).stdout.decode("utf-8","ignore")
    os.unlink(p)
    return ws(out), b
rows = json.load(open(f"{BASE}/pages/verified_rows.json"))
def add(id_, topic, url, quote, fact, convtext):
    ok = ws(convtext).find(ws(quote))>=0
    print(("OK  " if ok else "FAIL"), id_, quote[:30])
    if ok:
        rows.append(dict(id=id_, topic=topic, url=url, quote=quote, fact=fact, grade="primary", how="url", conv=None, verified=True))
HY = "https://zcy-gov-open-doc.oss-cn-north-2-gov-1.aliyuncs.com/1024FPA/20267/69ef386f-2fdd-454a-bc78-1daf4de2eea9.pdf"
BL = "https://zcy-gov-open-doc.oss-cn-north-2-gov-1.aliyuncs.com/1024FPA/202612/7953faea-49d4-4e2d-913f-9b184df2fe20.pdf"
th, _ = pdf_text(HY)
tb, _ = pdf_text(BL)
add("S2-116","C8优数小型企业声明", HY, "从业人员 20 人，营业收入为 4576.085967 万元",
    "黄岩项目成交供应商浙江优数电子商务有限公司《中小企业声明函》：从业人员20人，属小型企业。", th)
add("S2-117","C8飞象星球中型企业声明", BL, "资产总额为__7109.13__万元，属于（中型企业）",
    "北仑项目成交供应商北京飞象星球科技有限公司《中小企业声明函》：从业人员209人，属中型企业。", tb)
json.dump(rows, open(f"{BASE}/pages/verified_rows.json","w"), ensure_ascii=False, indent=1)
print("total rows:", len(rows), "all verified:", all(r["verified"] for r in rows))
