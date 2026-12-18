# -*- coding: utf-8 -*-
"""Append verified rows to sources.tsv, write integrators.tsv and procurement.md."""
import json, fcntl, datetime
BASE = "/home/east/.zcode/workspace/draft-908e5328-f9e5-49ef-a151-3c7bc256879b/research"
rows = json.load(open(f"{BASE}/pages/verified_rows.json"))
TODAY = "2026-12-17"
def page_url(u):
    return u.replace("/portal/detail?articleId=", "/site/detail?parentId=600007&articleId=")

# ---------- sources.tsv ----------
existing = set()
with open(f"{BASE}/sources.tsv", encoding="utf-8") as f:
    for line in f:
        existing.add(line.split("\t", 1)[0])
new = [r for r in rows if r["id"] not in existing and r["verified"]]
with open(f"{BASE}/sources.tsv", "a", encoding="utf-8") as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    for r in new:
        f.write("\t".join([r["id"], r["topic"], r["url"], r["quote"], r["fact"], TODAY, r["grade"]]) + "\n")
    fcntl.flock(f, fcntl.LOCK_UN)
print("appended", len(new), "rows to sources.tsv")

# ---------- integrators.tsv ----------
recs = json.load(open(f"{BASE}/pages/final_records.json"))
def rid(sub):
    for r in recs:
        if sub in r["projectName"]: return r
COMP = [
 ("浙江优数电子商务有限公司","台州","黄岩区中小学人工智能通识教育实施项目",1758000,"2026-07-13","KiBL4TvnJYratD1EGodU6Q==","小型企业（声明函：从业人员20人，S2-116）","课程资源+教学平台服务"),
 ("北京飞象星球科技有限公司","北京","宁波市北仑区教育局人工智能通识教育课程服务项目",833568,"2026-12-11","qPuiv/bew4NbYbu1hle90A==","中型企业（声明函：209人，S2-117）","课程资源服务（双师课堂）"),
 ("瓴羊智能科技有限公司","杭州","嘉兴职业技术学院2026年度教师人工智能素养提升培训服务项目",597600,"2026-06-22","aBv1eelvetBihVxS+bRP3A==","未核实","师资培训服务"),
 ("安邦通航智能科技（杭州）有限公司","杭州","衢州市人工智能通识教育培训基地项目",719092,"2026-08-07","IbtbuCTpPdEYRkp6MO+fqw==","未核实","实训基地设备集成"),
 ("北京翼鸥教育科技有限公司","北京","衢州“人工智能+”课程建设服务",730000,"2025-09-26","4Pqn8V","未核实","课程资源建设（在线教学平台厂商）"),
 ("中国联合网络通信有限公司舟山市分公司","舟山","六横镇中心小学创客教室设备采购；央馆人工智能服务采购",440000+489880,"2026-12-07；2026-08-24","dxtD9K0hE9K1Fm0x；Uf__OByS79HCp3tb","未核实","创客设备+央馆AI课程服务"),
 ("宁波幼竹智能科技有限公司","宁波","镇海区尚志中学明德书院校区创客教室设备采购项目",297800,"2025-09-02","isrOUyA5JLg0U3NJ","未核实","创客教室设备集成（含帕拉卡课程平台）"),
 ("上海智科未来新技术集团有限公司","上海","湖州中学教学科创楼项目创客中心航天特色空间设备采购",2098570,"2025-04-24","Pvykq3XZcPPHaMlq","未核实","设备集成+课程/师资培训分项（XR课9491元、师资培训899元×12）"),
 ("中国联合网络通信有限公司宁波市分公司","宁波","余姚市小学人工智能通识教育项目；浙江工商职业技术学院人工智能助力教改试点二期",312000+482000,"2026-12-09；2026-10-20","uVHWGdwtpFZ1lgqL；b1未登记","未核实","区域课程服务+教改服务"),
 ("中国电信股份有限公司衢州分公司","衢州","柯城区实验小学人工智能教学实验室",444800,"2025-09-26","b4L6jCRFypRd54bk","未核实","AI实验室设备集成"),
 ("中国电信股份有限公司温州分公司","温州","2026年鹿城区中小学人工智能教育设备采购；苍南中学人工智能互联网学习空间设备",2332238+427500,"2026-10-21；2025-11-27","b19pWWflt1SfimLy；4iT8未对应","未核实","AI教育设备集成（民生实事项目）"),
 ("杭州昆伦科技开发有限公司","杭州","2026年义乌市教育局中小学创客设备采购项目",400720,"2026-11-18","pfba0GRvmj_tj6Vo","未核实","创客设备集成（机器人由微型厂纳茵特制造）"),
 ("金华市新杰瑞电子有限公司","金华","金华市婺城区教育局人工智能实验室项目",392740,"2026-08-20","1未找到","未核实","AI实验室设备集成"),
 ("仙居县二进制电脑有限公司","台州","仙居县实验小学人工智能科创实验室",397910,"2026-12-07","q0TI","未核实","本地IT设备集成"),
 ("中国联合网络通信有限公司丽水市分公司","丽水","青田二中教育集团湖边校区AI人工智能教室项目（联合体牵头）",1049800,"2026-11-10","1zBgb83W1DRkYM85","未核实","AI教室设备集成（电信系联合体）"),
 ("中国电信股份有限公司台州分公司","台州","“人工智能”通识教育实施项目（联合体牵头）",2650000,"2026-11-04","4iT8wX0VyzluaoVP","未核实","区域AI通识教育服务"),
 ("讯飞智元信息科技有限公司","外地（公告未注地址）","余杭区人工智能赋能教育高质量发展项目（初中智慧课堂服务采购）",153195480,"2026-09-21","未登记","未核实","智慧课堂平台+区域服务"),
 ("北京京师智诚教育文化有限公司","北京","央馆人工智能课程规模化应用装备（平湖）",399000,"2026-09-15","1789440954000","未核实","央馆AI课程装备（课程+设备包）"),
 ("杭州布谷蓝途科技有限公司","杭州","浙江省杭州第七中学转塘校区人工智能教育试点二期项目",780000,"2025-07-17","eHG8sf4yytLBawiO","未核实","AI教育试点服务"),
 ("金华慧研科技有限公司","金华","嘉善中专人工智能与工业视觉综合设备采购",590000,"2026-11-25","1795569450000","微型企业（声明函：10人）","实训设备集成（自产）"),
 ("杭州汇萃智能科技有限公司","杭州","台职院玉环学院人工智能与机器视觉创新实验室设备采购",2472000,"2026-09-10","1789023877000","小型企业（声明函：157人）","机器视觉实训设备（自产）"),
 ("江山联盈信息科技有限公司","衢州","江山市中小学创客教学空间采购项目",678888,"2025-08-27","17846未对应","未核实","创客教学空间集成"),
]
# resolve articleIds for page urls
def find_url(marker):
    for r in recs:
        if r["articleId"].startswith(marker.replace("未对应","").replace("未登记","").replace("未找到","")):
            return r
    return None
with open(f"{BASE}/integrators.tsv", "w", encoding="utf-8") as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    f.write("\t".join(["公司名","所在市","中过的项目","金额(元)","公告日期","网址","企业规模","主营类型(依据)"]) + "\n")
    for name, city, projects, amount, dates, markers, size, biz in COMP:
        url = ""
        for m in markers.replace(" ","").split("；"):
            r = find_url(m)
            if r: url = page_url("https://zfcg.czt.zj.gov.cn/site/detail?parentId=600007&articleId=" + r["articleId"]); break
        f.write("\t".join([name, city, projects, f"{amount:,}", dates, url, size, biz]) + "\n")
    fcntl.flock(f, fcntl.LOCK_UN)
print("integrators.tsv written:", len(COMP), "companies")
