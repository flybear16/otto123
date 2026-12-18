#!/usr/bin/env python3
"""S6 登记：把本轮拿到的人民币价格行追加进 sources.tsv。

先逐行校验：quote（去空白后）必须是 pages/<prefix>.txt 去空白后的连续子串，
且长度 10-100 字、含价格数字。全部通过才追加；任何一行失败则退出码 1 且不写文件。
"""
import re
import sys
from pathlib import Path

WS = re.compile(r"[\s\u3000\u00a0\u200b\ufeff]+")
BASE = Path(__file__).resolve().parent.parent
DATE = "2026-12-17"

# (id, topic, pages_prefix, url, quote, fact, grade)
ROWS = [
    ("S6-001", "A树莓派5主板4GB", "s6-ws-pi5-4gb",
     "https://www.waveshare.net/shop/Raspberry-Pi-5-4GB.htm",
     "价格 ¥1299.00 型号 Raspberry Pi 5 - 4GB SKU25837 品牌",
     "微雪电子官方商城在售 树莓派5(Raspberry Pi 5 4GB)主板，标价¥1299.00（含普票，SKU25837），2026-12-17抓取",
     "primary"),
    ("S6-002", "A树莓派5主板8GB", "s6-ws-pi5-8gb",
     "https://www.waveshare.net/shop/Raspberry-Pi-5-8GB.htm",
     "价格 ¥1739.00 型号 Raspberry Pi 5 - 8GB SKU25838 品牌",
     "微雪电子官方商城在售 树莓派5(Raspberry Pi 5 8GB)主板，标价¥1739.00（含普票，SKU25838）",
     "primary"),
    ("S6-003", "A树莓派5主板4GB第二卖家", "s6-lcsc-pi5-4gb-pdp",
     "https://item.szlcsc.com/22031875.html",
     "商品型号 Raspberry Pi 5 4GB 商品编号 C20625700 包装方式 盒装 商品毛重52.94克(g) 数据手册 EDA模型 最新价格梯度售价折合1盒 1+￥1061.53",
     "立创商城在售 树莓派5 4GB（编号C20625700）现货，含税梯度价1+￥1061.53/个",
     "primary"),
    ("S6-004", "A树莓派5主板8GB第二卖家", "s6-lcsc-pi5-8gb-pdp",
     "https://item.szlcsc.com/22031874.html",
     "立创商城设计参考开发板-(1)核心板-(2)Linux开发板方案 数据手册 EDA模型 最新价格梯度售价折合1盒 1+￥1688.79",
     "立创商城在售 树莓派5 8GB（页面型号 Raspberry Pi 5 8GB，编号C20625699）现货，含税梯度价1+￥1688.79/个",
     "primary"),
    ("S6-005", "B AI HAT+ 13TOPS", "s6-ws-aihat-13",
     "https://www.waveshare.net/shop/Raspberry-Pi-AI-HAT-Plus-13TOPS.htm",
     "价格 ¥638.00 型号 Raspberry Pi AI HAT+ (13T)",
     "微雪电子官方商城在售 树莓派原装 AI HAT+ 13TOPS（Hailo-8L，页面型号 Raspberry Pi AI HAT+ (13T)），标价¥638.00",
     "primary"),
    ("S6-006", "B AI HAT+ 26TOPS", "s6-ws-aihat-26",
     "https://www.waveshare.net/shop/Raspberry-Pi-AI-HAT-Plus-26TOPS.htm",
     "价格 ¥1006.00 型号 Raspberry Pi AI HAT+ (26T)",
     "微雪电子官方商城在售 树莓派原装 AI HAT+ 26TOPS（Hailo-8，页面型号 Raspberry Pi AI HAT+ (26T)），标价¥1006.00",
     "primary"),
    ("S6-007", "B M.2 HAT+", "s6-ws-m2hat-compact",
     "https://www.waveshare.net/shop/M.2-HAT-Plus-Compact.htm",
     "价格 ¥122.00 型号 M.2 HAT+ Compact SKU32665",
     "微雪电子官方商城在售 树莓派原装 M.2 HAT+ Compact（官方Pi5 PCIe转M.2转接板紧凑版，2230盘），标价¥122.00",
     "primary"),
    ("S6-008", "C 27W电源", "s6-ws-psu-27w",
     "https://www.waveshare.net/shop/Raspberry-Pi-5-Official-27W-PSU-White-CN.htm",
     "数量 1+10+50+100+ 价格 ¥89.89¥87.87¥86.86¥86.46",
     "微雪电子官方商城在售 树莓派5官方原装27W PD电源（白色中规CN），单件¥89.89，10+件¥87.87、50+件¥86.86、100+件¥86.46",
     "primary"),
    ("S6-009", "C 主动散热器", "s6-ws-cooler",
     "https://www.waveshare.net/shop/Raspberry-Pi-5-Official-Active-Cooler.htm",
     "数量 1+10+50+100+ 价格 ¥38.38¥36.36¥35.35¥34.95",
     "微雪电子官方商城在售 树莓派5代官方原装主动散热器，单件¥38.38，10+件¥36.36、50+件¥35.35、100+件¥34.95",
     "primary"),
    ("S6-010", "C 主动散热器第二卖家", "s6-lcsc-cooler-pdp",
     "https://item.szlcsc.com/24028347.html",
     "商品型号 SC1148 商品编号 C22404735 包装方式 盒装 商品毛重29.5克(g) 数据手册 EDA模型 最新价格梯度售价折合1盒 1+￥43.2",
     "立创商城在售 树莓派官方有源冷却器 SC1148（树莓派5配件，描述为有源冷却器），含税价1+￥43.2/个",
     "primary"),
    ("S6-011", "C 64GB microSD", "s6-lcsc-sandisk",
     "https://so.szlcsc.com/global.html?k=SanDisk%2064GB",
     "1+￥107.64 10+￥103.5 现货最快4小时发货 现货1931个/盒 个总额￥107.64 加入购物车 近期成交18单",
     "立创商城搜索报价页 sells 闪迪 microSDXC UHS-I 64GB卡（U1 C10 A1，型号SDSQUNC-064G-ZS3MN，编号C49888483），含税1+￥107.64/个、10+￥103.50/个，现货1931",
     "primary"),
    ("S6-012", "D GMK G3 N100官方价", "s6-gmk-home",
     "https://gmktec.cn/",
     "配置：SO-DIMM*2；出货 DDR4 3200MT/s | 单条MAX32GB | 存储扩展丰富（M.2 2280 PCIe/M.2 2242 SATA）￥699 起",
     "极摩客(GMKtec)官网首页 GMK G3（芯片标注Intel 12代 N100）迷你主机标价￥699起（起价随配置不同，页面同一商品卡含型号与价格），JS渲染后抓取",
     "primary"),
    ("S6-013", "D 极摩客G3 ZOL参考价", "s6-zol-g3-n100",
     "https://detail.zol.com.cn/mini-desktop_pc/index2101922.shtml",
     "参考报价：￥668 发布采购需求 在售电商：淘宝¥360",
     "ZOL中关村在线产品页「极摩客G3(N100/准系统无硬盘内存系统)」参考报价￥668（媒体参考价；页面同时显示在售电商淘宝¥360）",
     "secondary"),
    ("S6-014", "D 天虹QN10-SE ZOL参考价", "s6-zol-tianhong-qn10se",
     "https://detail.zol.com.cn/mini-desktop_pc/index2111284.shtml",
     "参考报价：￥569 发布采购需求 产品类型：家用迷你电脑",
     "ZOL中关村在线产品页「天虹(TexHoo) QN10-SE(N100/准系统无内存硬盘带WiFi5)」参考报价￥569（媒体参考价）",
     "secondary"),
    ("S6-015", "D 联想百应NUC12 GO ZOL参考价", "s6-zol-nuc12go-8g",
     "https://detail.zol.com.cn/mini-desktop_pc/index2112981.shtml",
     "参考报价：￥999 发布采购需求 查看详细报价>商家报价：¥959",
     "ZOL中关村在线产品页「联想百应NUC12 GO(N100/8GB/256GB/单主机)」参考报价￥999，页面另显示商家报价¥959（媒体参考价）",
     "secondary"),
    ("S6-016", "E 罗技C922 PRO ZOL参考价", "s6-zol-c922",
     "https://detail.zol.com.cn/webcams/index1176145.shtml",
     "参考报价：￥459 在售电商：京东¥363淘宝¥398",
     "ZOL中关村在线产品页「罗技C922 PRO」（1080p USB摄像头，页面参数含1080P：30FPS）参考报价￥459，页面另显示在售电商京东¥363、淘宝¥398（媒体参考价）",
     "secondary"),
    ("S6-017", "E EDUP EH1080P6 ZOL参考价", "s6-zol-edup-1080p6",
     "https://detail.zol.com.cn/webcams/index1397010.shtml",
     "参考报价：￥199 商家报价：暂无商家报价",
     "ZOL中关村在线产品页「EDUP EH1080P6翼联摄像头」（型号名含1080P的USB摄像头）参考报价￥199（媒体参考价）",
     "secondary"),
    ("S6-018", "F 树莓派AI套装公开价", "s6-ws-aikit-b",
     "https://www.waveshare.net/shop/PI5-4GB-AI-Kit-B.htm",
     "数量 1+2+3+4+ 价格 ¥2849.00¥2844.00¥2841.50¥2840.50",
     "微雪电子官方商城在售 树莓派5 4GB「人工智能套餐B(含Hailo-8 Acce A加速板)」整套¥2849.00起，2+¥2844、3+¥2841.50、4+¥2840.50（套装价非20套classroom整包价）",
     "primary"),
    ("S6-019", "F 27W电源批量阶梯价", "s6-ws-psu-27w",
     "https://www.waveshare.net/shop/Raspberry-Pi-5-Official-27W-PSU-White-CN.htm",
     "1+10+50+100+ 价格 ¥89.89¥87.87¥86.86¥86.46 数量",
     "微雪官方商城对官方27W电源公布数量阶梯价：10+件¥87.87、50+件¥86.86、100+件¥86.46（单件¥89.89）；未找到20套起classroom整包公开价",
     "primary"),
    ("S6-020", "D GMK G2 N100官方价", "s6-gmk-home",
     "https://gmktec.cn/",
     "GMKG2💻芯片：Intel®12代N100🎮显卡：英特尔超核芯显卡（UP750MHz）💾配置：LPDDR54800MT/s12GB|2242M.2SATA/PCIE兼容￥799起",
     "极摩客(GMKtec)官网首页 GMK G2（芯片标注Intel 12代 N100，LPDDR5 12GB板载）迷你主机标价￥799起，JS渲染后抓取",
     "primary"),
]


def main() -> int:
    pages = BASE / "pages"
    errors = []
    prepared = []
    for sid, topic, prefix, url, quote, fact, grade in ROWS:
        f = pages / f"{prefix}.txt"
        text = WS.sub("", f.read_text(encoding="utf-8")) if f.exists() else ""
        q = WS.sub("", quote)
        n = len(quote)
        ok = bool(text) and q in text and 10 <= n <= 100 and re.search(r"[0-9]", quote)
        if not ok:
            errors.append((sid, f"len={n} in_text={q in text} file_exists={f.exists()}"))
        for field in (topic, url, quote, fact, grade):
            if "\t" in field or "\n" in field:
                errors.append((sid, "字段含制表符/换行"))
        prepared.append([sid, topic, url, quote, fact, DATE, grade])

    if errors:
        for sid, why in errors:
            print(f"FAIL {sid}: {why}", file=sys.stderr)
        return 1

    tsv = BASE / "sources.tsv"
    existing_ids = set()
    with tsv.open(encoding="utf-8") as fh:
        for line in fh:
            existing_ids.add(line.split("\t", 1)[0])
    dup = [r[0] for r in prepared if r[0] in existing_ids]
    if dup:
        print(f"FAIL id 已存在: {dup}", file=sys.stderr)
        return 1

    with tsv.open("a", encoding="utf-8", newline="") as fh:
        for row in prepared:
            fh.write("\t".join(row) + "\n")
    print(f"追加 {len(prepared)} 行: {prepared[0][0]}..{prepared[-1][0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
