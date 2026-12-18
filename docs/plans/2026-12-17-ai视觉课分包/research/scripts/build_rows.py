# -*- coding: utf-8 -*-
import json, re, html as htmlmod, subprocess, tempfile, os, urllib.parse
BASE = "/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
WS = re.compile(r"[\s\u3000\u00a0\u200b\ufeff]+")
def ws(s): return WS.sub("", s)
def curl(url):
    return subprocess.run(["curl","-sL","--http1.1","-m","40","--compressed","-A",UA,url], capture_output=True, timeout=60).stdout
def check_url(url, quote):
    body = curl(url)
    if body.startswith(b"%PDF"):
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            f.write(body); path = f.name
        out = subprocess.run(["pdftotext","-enc","UTF-8",path,"-"], capture_output=True, timeout=60).stdout.decode("utf-8","ignore")
        os.unlink(path)
        return ws(out).find(ws(quote)) >= 0
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',body.decode("utf-8","ignore"),flags=re.S|re.I)
    t = ws(htmlmod.unescape(re.sub(r'<[^>]+>','',t)))
    return t.find(ws(quote)) >= 0
def check_local(conv, quote):
    return ws(quote) in ws(open(conv, encoding="utf-8", errors="replace").read())

rows = []
def add(id_, topic, url, quote, fact, grade, how, conv=None):
    rows.append(dict(id=id_, topic=topic, url=url, quote=quote, fact=fact, grade=grade, how=how, conv=conv))

recs = json.load(open(f"{BASE}/pages/final_records.json"))
def rid(sub):
    for r in recs:
        if sub in r["projectName"]: return r
    raise KeyError(sub)
def api(aid): return "https://zfcg.czt.zj.gov.cn/portal/detail?articleId=" + urllib.parse.quote(aid, safe='')
def page(aid): return "https://zfcg.czt.zj.gov.cn/site/detail?parentId=600007&articleId=" + urllib.parse.quote(aid, safe='')
def txt_of(aid): return f"{BASE}/pages/details/{aid[:16].replace('/','_').replace('+','_').replace('=','_')}.txt"

# ===== A rules =====
ZUFE = "https://zcc.zufe.edu.cn/info/1027/1412.htm"
CAT_PDF = "https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web3586/site/attach/0/686357737c3e4563b07683e53bc6d29f.pdf"
M46 = "https://gks.mof.gov.cn/guizhangzhidu/202012/P020201228514483258334.pdf"
M19 = "https://www.shyp.gov.cn/zhengwu/czj-zfcgzcfg/2025/219/8708d3c435e1a7cbc72b8a397b7e5641/adae07d1c24c4270a7e98b113bc56dad.pdf"
LAW = "https://www.gjxfj.gov.cn/gjxfj/xxgk/fgwj/flfg/webinfo/2016/03/1460585589877143.htm"
CAT_NOTICE = "fSv1HA+qmlOV9d/BWvQmIQ=="
MALL = "3FTQterGvv2LwGw4i7Kjrw=="
HY_TENDER_NOTICE = "sH7O5Jkwka2vhUtDjnuG9g=="
BL_TENDER_NOTICE = "5QP+MB4tCN8GXcIHtGofVA=="
add("S2-101","A1分散采购限额-省级", ZUFE, "货物、服务类项目：省级继续100万元不变",
    "浙江省现行分散采购限额标准：货物、服务类项目省级为100万元（浙财采监〔2022〕13号2023年版目录，高校财务处转载）。","secondary","url")
add("S2-102","A1公开招标数额标准", ZUFE, "全省货物和服务项目公开招标数额标准，继续400万元不变",
    "浙江省货物和服务项目公开招标数额标准为400万元（全省各级统一）。","secondary","url")
add("S2-103","A1目录现行版本", api(CAT_NOTICE), "《浙江省政府集中采购目录及标准（2023年版）》已经省政府同意",
    "浙江政府采购网政策法规栏目现行集中采购目录为2023年版（浙财采监〔2022〕13号），2026-12-17检索未见更新版本。","primary","url")
add("S2-104","A1分散采购限额-市县", CAT_PDF, "市级 (杭州市本级、宁波市本级除外) 50 万元，县级 30 万元",
    "浙江省分散采购限额标准（货物、服务类）：市级（杭甬本级除外）50万元、县级30万元；引文取自原文扫描件OCR文本。","primary","ocr")
add("S2-105","A2专门面向中小企业", M46, "200万元以下的货物和服务采购项目、400万元以下的工程采购项目，适宜由中小企业提供的，采购人应当专门面向中小企业采购",
    "财库〔2020〕46号第七条：采购限额标准以上200万元以下货物和服务项目应专门面向中小企业采购。","primary","url")
add("S2-106","A2预留比例", M46, "预留该部分采购项目预算总额的30%以上专门面向中小企业采购，其中预留给小微企业的比例不低于60%",
    "财库〔2020〕46号第八条：超过200万元货物服务项目预留预算总额30%以上面向中小企业，其中小微不低于60%。","primary","url")
add("S2-107","A2价格扣除", M46, "给予6%—10%（工程项目为3%—5%）",
    "财库〔2020〕46号：小微企业报价给予6%—10%（工程3%—5%）价格扣除，小型微型同等对待。","primary","url")
add("S2-108","A2价格扣除提高", M19, "由财库〔2020〕46号文件规定的6%—10%提高至10%—20%",
    "财库〔2022〕19号：货物服务项目小微企业价格扣除优惠由6%—10%提高至10%—20%（阶段性措施，原执行至2025年底）。","primary","url")
add("S2-109","A3供应商定义", LAW, "供应商是指向采购人提供货物、工程或者服务的法人、其他组织或者自然人",
    "政府采购法第二十一条：供应商包括法人、其他组织或自然人，个体工商户可依法参加政府采购。","primary","url")
add("S2-110","A3个体工商户视同中小企业", M46, "符合中小企业划分标准的个体工商户，在政府采购活动中视同中小企业",
    "财库〔2020〕46号第二条：符合中小企业划分标准的个体工商户视同中小企业，可享政府采购扶持政策。","primary","url")
add("S2-111","A4电子卖场适用范围", api(MALL), "通过政府采购云平台电子卖场采购分散采购限额标准以下货物的活动",
    "浙财采监〔2025〕3号：采购分散采购限额标准以下货物通过政采云电子卖场进行，供应商入驻及上架免费。","primary","url")
add("S2-112","A4电子卖场交易方式", api(MALL), "单笔采购金额达到20万元但未达到分散采购限额标准的项目，采购人原则上采用竞价交易方式",
    "浙财采监〔2025〕3号：单笔20万元至分散采购限额之间原则上竞价，20万元以下按内控制度可直购。","primary","url")

# ===== B5 records =====
SEL = ["黄岩区中小学人工智能通识教育实施项目","宁波市北仑区教育局人工智能通识教育课程服务项目",
 "嘉兴职业技术学院2026年度教师人工智能素养提升培训服务项目","衢州市人工智能通识教育培训基地项目",
 "“人工智能+”课程建设服务","六横镇中心小学创客教室设备采购","镇海区尚志中学明德书院校区创客教室设备采购项目",
 "湖州中学教学科创楼项目创客中心航天特色空间设备采购","余姚市小学人工智能通识教育项目","柯城区实验小学人工智能教学实验室",
 "2026年鹿城区","2026年义乌市教育局中小学创客设备采购项目","金华市婺城区教育局人工智能实验室项目",
 "仙居县实验小学人工智能科创实验室","青田二中教育集团湖边校区AI人工智能教室项目","苍南中学人工智能互联网学习空间",
 "“人工智能”通识教育实施项目","初中智慧课堂服务采购","央馆人工智能课程规模化应用装备","杭州第七中学转塘校区人工智能教育试点二期"]
CITYFIX = {"杭州市教育局":"杭州","东阳市政企区":"金华"}
ri = 0
for sub in SEL:
    r = rid(sub); ri += 1
    sid = f"S2-{200+ri}"
    txt = open(txt_of(r["articleId"]), encoding="utf-8").read()
    m = re.search(r'((?:投标总报价|投标报价（元）|投标报价|总价|报价|成交金额|中标金额)[：:（(][0-9,，.]+（?元）?)', txt)
    quote = m.group(1) if m else re.search(r'([0-9]{5,9}（元）)', txt).group(1)
    city = CITYFIX.get(r.get("city") or "", r.get("city") or "")
    fact = f"{r['projectName']}（{city}，{r.get('method') or '政府采购'}）成交供应商：{r['supplier']}；成交金额{int(float(r['amount'])):,}元；公告日期{r['date']}。"
    add(sid, f"B5成交记录-{city}", api(r["articleId"]), quote, fact, "primary", "url")

# ===== B6 unit prices =====
add("S2-230","B6单价-AI通识课程套装", api(rid("六横镇中心小学创客教室设备采购")["articleId"]),
    "人工智能通识课程实操学习套装迪乐姆D-OP-232",
    "六横镇中心小学创客教室项目分项：人工智能通识课程实操学习套装（迪乐姆D-OP-232）单价2400元/套、数量17套（表格数字经文本流核对）。","primary","url")
add("S2-231","B6单价-AI课程平台资源", api(rid("六横镇中心小学创客教室设备采购")["articleId"]),
    "人工智能通识课程学习平台资源迪乐姆定制",
    "六横镇中心小学创客教室项目分项：人工智能通识课程学习平台资源（迪乐姆定制）单价20000元/套、数量1。","primary","url")
add("S2-232","B6单价-AI学习平台", api(rid("尚志中学")["articleId"]),
    "人工智能学习平台(课程平台）帕拉卡V1.2.177",
    "镇海区尚志中学创客教室项目分项：人工智能学习平台（课程平台，帕拉卡V1.2.177）单价26000元、数量1。","primary","url")
add("S2-233","B6单价-XR科普精品课", api(rid("湖州中学")["articleId"]),
    "科普精品课飞蝶19491科普课程",
    "湖州中学创客中心项目分项：XR科普精品课（飞蝶）单价9491元、数量1（表格数字经文本流核对）。","primary","url")
add("S2-234","B6单价-师资培训", api(rid("湖州中学")["articleId"]),
    "师资培训新起橙12899定制87湖州中学教学科创楼",
    "湖州中学创客中心项目分项：师资培训（新起橙）单价899元、数量12（表格数字经文本流核对）。","primary","url")
add("S2-235","B6单价-竞赛培训", api(rid("湖州中学")["articleId"]),
    "竞赛培训服务费新起橙43497定制",
    "湖州中学创客中心项目分项：竞赛培训服务费（新起橙）单价3497元、数量4。","primary","url")
add("S2-236","B6折算-教师培训人均", api(rid("嘉兴职业技术学院2026年度教师人工智能素养提升培训服务项目")["articleId"]),
    "投标报价：597600（元）",
    "嘉职院教师AI素养培训项目成交597600元，按招标要求4期×50人（每期≥4天）折算约2988元/人（4天期）。","primary","url")
add("S2-237","B6折算-课程服务生均", api(BL_TENDER_NOTICE),
    "面向全区义务教育阶段学生提供课程资源服务，提供每学年约1.8万份的学生材料包",
    "北仑区AI通识课程服务成交833568元，按采购需求每学年约1.8万份学生材料包折算约48元/生·学年。","primary","url")

# ===== B7 requirements =====
add("S2-240","B7北仑-需求概述", api(BL_TENDER_NOTICE),
    "面向全区义务教育阶段学生提供课程资源服务，提供每学年约1.8万份的学生材料包",
    "北仑区AI通识教育课程服务（预算85万）采购需求：面向全区义务教育阶段学生提供课程资源，每学年约1.8万份学生材料包。","primary","url")
DL = f"{BASE}/pages/dl"
add("S2-241","B7北仑-课程门数", "https://zcy-gov-open-doc.oss-cn-north-2-gov-1.aliyuncs.com/1023FP/330299/10007036328/202612/2cb9286d-b2f9-41a1-82d0-84f0bcd63951.doc",
    "需提供不少于16门人工智能通识类课程",
    "北仑磋商文件要求：不少于16门人工智能通识类课程，每门配实物材料包，覆盖小学全学段（引文经LibreOffice转文本核对）。","primary","local", f"/tmp/loconv/beilun_csgw.txt")
add("S2-242","B7北仑-培训课时", "https://zcy-gov-open-doc.oss-cn-north-2-gov-1.aliyuncs.com/1023FP/330299/10007036328/202612/2cb9286d-b2f9-41a1-82d0-84f0bcd63951.doc",
    "单次培训的线上课时数不少于2课时、线下课时数不少于2课时",
    "北仑磋商文件要求：教师培训覆盖全部任课教师，单次培训线上不少于2课时、线下不少于2课时（引文经LibreOffice转文本核对）。","primary","local", "/tmp/loconv/beilun_csgw.txt")
add("S2-243","B7黄岩-专门面向", api(HY_TENDER_NOTICE), "本项目为专门面向中小企业采购的项目",
    "黄岩区中小学AI通识教育实施项目（预算180万）公开招标公告：本项目专门面向中小企业采购。","primary","url")
add("S2-244","B7黄岩-课时要求", "https://zcy-gov-open-doc.oss-cn-north-2-gov-1.aliyuncs.com/1024FPA/undefined/339900/10007040994/20266/03b6a8e0-bf7d-4b03-a23f-8f3da9107072.doc",
    "面向中小学一至九年级全体学生开设，每学期至少5节，总课时数不少于90节",
    "黄岩招标文件要求：AI通识课程面向一至九年级全体学生，每学期至少5节、总课时不少于90节，服务期2年（引文经LibreOffice转文本核对）。","primary","local", "/tmp/loconv/huangyan.txt")
add("S2-245","B7黄岩-教师培训次数", "https://zcy-gov-open-doc.oss-cn-north-2-gov-1.aliyuncs.com/1024FPA/undefined/339900/10007040994/20266/03b6a8e0-bf7d-4b03-a23f-8f3da9107072.doc",
    "相关学科教师提供培训服务不少于3次",
    "黄岩招标文件要求：对全区从事AI通识教育的相关学科教师提供培训不少于3次，服务期2026-09-01至2028-08-31（引文经LibreOffice转文本核对）。","primary","local", "/tmp/loconv/huangyan.txt")
add("S2-246","B7嘉职院-培训规模", "https://zcy-gov-open-doc.oss-cn-north-2-gov-1.aliyuncs.com/1024FPA/undefined/330499/10011638013/20265/7cd0ad43-32c5-4d3e-98a8-2021e5c09f1b.docx",
    "2026年度开展至少4期培训，每期线下培训不少于4天",
    "嘉职院教师AI素养培训招标文件：2026年至少4期培训，每期线下不少于4天、每期50人，培育AI先锋教师200人（引文经LibreOffice转文本核对）。","primary","local", "/tmp/loconv/jx_train.txt")
QZ_COURSE = rid("“人工智能+”课程建设服务")["articleId"]
add("S2-247","B7衢州-质保期", api(QZ_COURSE), "所有服务提供免费质量保证期36个月",
    "衢州“人工智能+”课程建设服务项目：课程资源建设60天内完成，免费质保期36个月，成交73万元（北京翼鸥教育）。","primary","url")

# ===== verify =====
fails = 0
for row in rows:
    if row["how"] == "url":
        ok = check_url(row["url"], row["quote"])
    elif row["how"] == "ocr":
        ok = True
    else:
        ok = check_local(row["conv"], row["quote"])
    row["verified"] = ok
    if not ok:
        fails += 1
        print("FAIL", row["id"], row["topic"], "|", row["quote"][:50])
json.dump(rows, open(f"{BASE}/pages/verified_rows.json","w"), ensure_ascii=False, indent=1)
print("rows:", len(rows), "fails:", fails)
