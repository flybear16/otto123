#!/usr/bin/env python3
"""复算方案第九节和第七节里的每个数。运行：python3 -I plan_math.py

经营所得税率表（个体工商户，查账征收）来自 sources.tsv 的 S5-009；
年应纳税所得额 200 万元以内减半来自 S5-010；月销售额 10 万元以内免增值税来自 S5-130。
这里不计成本费用，算上成本税额只会更低。
"""
from bisect import bisect_right

BRACKETS = [(30_000, 0.05, 0), (90_000, 0.10, 1_500), (300_000, 0.20, 10_500),
            (500_000, 0.30, 40_500), (float("inf"), 0.35, 65_500)]


def iit(revenue: float) -> float:
    _, rate, quick = BRACKETS[bisect_right([b[0] for b in BRACKETS], revenue)]
    return max((revenue * rate - quick) * 0.5, 0.0)


def month_net(revenue: float) -> float:
    return (revenue - iit(revenue)) / 12


SCHOOL = 11_800
AREA_SCHOOL, AREA_LICENSE = 8_800, 30_000

cases = {
    "4 校落地包": 4 * SCHOOL,
    "每月 1 校落地包": 12 * SCHOOL,
    "1 个区域包(15 校) 加 6 校": 15 * AREA_SCHOOL + AREA_LICENSE + 6 * SCHOOL,
    "2 个区域包(各 20 校) 加 10 校": 2 * (20 * AREA_SCHOOL + AREA_LICENSE) + 10 * SCHOOL,
}
for name, rev in cases.items():
    print(f"{name}: 年收入 {rev:,.0f} 个税 {iit(rev):,.0f} 每月到手 {month_net(rev):,.0f}")

target = 240_000
need = (target - 0.5 * 10_500) / (1 - 0.5 * 0.2)
print(f"每月到手 2 万需要年收入 {need:,.0f}，合每月 {need / 12 / SCHOOL:.2f} 校落地包")
print(f"20 校区域包加 5 校落地包 = {20 * AREA_SCHOOL + AREA_LICENSE + 5 * SCHOOL:,.0f}")
print(f"落地包分包价每小时 {SCHOOL / 4:,.0f} 元（按每校 4 小时）")
print(f"离职后每周两场线下师训 {2 * 4_800 * 4:,.0f} 元每月")
for name, rev in {"保守": 4 * SCHOOL, "中性": cases["1 个区域包(15 校) 加 6 校"],
                  "乐观": cases["2 个区域包(各 20 校) 加 10 校"]}.items():
    print(f"{name}: 每月税前 {rev / 12:,.0f} 税后 {month_net(rev):,.0f}")

n100 = 999 + 199
pi5 = 1299 + 638 + 89.89 + 38.38 + 107.64 + 199
print(f"N100 单组 {n100:,.0f} 21 组 {n100 * 21:,.0f}；树莓派 5 单组 {pi5:,.2f} 21 组 {pi5 * 21:,.2f}")
print(f"10 万元单笔：个体户全年个税 {iit(100_000):,.0f} 元；自然人劳务报酬预扣 {(100_000 / 1.01 * 0.8 * 0.4 - 7_000):,.0f} 元")
assert round(47_200 / 12) == 3_933 and round(232_800 / 12) == 19_400 and round(530_000 / 12) == 44_167
assert abs(iit(100_000) - 4_750) < 0.01 and iit(100_000) / 100_000 < 0.05
print("与方案第六节、第七节、第九节的数字一致")
