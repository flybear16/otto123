# 硬件成本、技术依据与课程内容复用核实报告

课程：4 课时初中 AI 视觉创客课（Frigate 0.18.x + 迷你主机，2 人一组，约 15–20 组，全程离线）。
核实日期：2026-12-17。来源编号 `S4-2xx` 对应 `sources.tsv` 中本次登记的 77 行；每行 quote 已用脚本验证为所抓页面文本的逐字连续片段，页面原文存于 `pages/`。

## 0. 方法与限制（先读）

- **币种**：所有取到的价格均为美元（USD）。**中国大陆电商（京东/淘宝/天猫/立创商城）页面在本次环境中全部无法打开**（curl 被反爬拦截或返回空壳），按硬性标准记「未取到」，**没有填写任何人民币价格，也没有做汇率换算**。下单前需按学校当地渠道重新询价。
- 价格是**单日、单卖家快照**。2025 年底开始的存储涨价周期仍在持续：官方 Pi 5 页面 16GB 版标价 $305（S4-232），GMKtec 官方店挂出「即将涨价」横幅（S4-255）。报价有效期极短，采购前必须重新核实。
- 摘录方式：raspberrypi.com 与 GMKtec 页面经网页抓取服务取得文本，摘录存 `pages/pi5-official.txt`、`pages/gmktec-g3.txt` 等；其余页面均为 curl 直接抓取的全文。
- **共享文件冲突说明**：其他代理已占用 `S4-001..S4-019` 等编号，本次登记改用 `S4-201..S4-277`，与既有行无重复（已复核）。

## A. 硬件与价格

### A.1 已取到的价格（全部 USD，2026-12-17）

| 部件 | 型号 | 卖家 | 价格 | 抓取日期 | 来源 | 网址 |
|---|---|---|---|---|---|---|
| 主板（8GB） | Raspberry Pi 5 / 8GB | PiShop US（官方授权经销商） | $175.00 | 2026-12-17 | S4-238/239 | https://www.pishop.us/product/raspberry-pi-5-8gb/ |
| 主板（4GB） | Raspberry Pi 5 / 4GB | PiShop US（官方授权经销商） | $110.00 | 2026-12-17 | S4-240/241 | https://www.pishop.us/product/raspberry-pi-5-4gb/ |
| 主板（16GB，参考） | Raspberry Pi 5 / 16GB | Raspberry Pi 官方页 | $305 | 2026-12-17 | S4-232 | https://www.raspberrypi.com/products/raspberry-pi-5/ |
| AI 加速 HAT | Raspberry Pi AI HAT+ 13 TOPS（Hailo-8L） | PiShop US | $76.95 | 2026-12-17 | S4-242/243 | https://www.pishop.us/product/raspberry-pi-ai-hat-13-tops/ |
| AI 加速 HAT | Raspberry Pi AI HAT+ 26 TOPS（Hailo-8） | PiShop US | $119.95 | 2026-12-17 | S4-244/245 | https://www.pishop.us/product/raspberry-pi-ai-hat-26-tops/ |
| 电源 | PiShop USB-C PD 27W（Pi 5 用，ETL） | PiShop US | $11.95 | 2026-12-17 | S4-246/247 | https://www.pishop.us/product/usb-c-pd-power-supply-for-raspberry-pi-5-27w-etl-listed/ |
| 存储卡 | 官方 microSD 64GB（A2 V30） | PiShop US | $30.95 | 2026-12-17 | S4-248/249 | https://www.pishop.us/product/raspberry-pi-sd-card-64gb/ |
| 散热器 | Raspberry Pi Active Cooler | PiShop US | $12.95 | 2026-12-17 | S4-250 | https://www.pishop.us/product/raspberry-pi-active-cooler/ |
| 迷你主机（N100） | GMKtec NucBox G3 8GB+256GB | GMKtec 官方店 | $299.99（页面另有 $169.99 起价/划线价） | 2026-12-17 | S4-251/252 | https://www.gmktec.com/products/nucbox-g3-most-cost-effective-mini-pc-with-intel-n100-processor |
| 迷你主机（N95） | GMKtec G3S（同页列出） | GMKtec 官方店 | $249.99 | 2026-12-17 | S4-253 | 同上 |
| 迷你主机（N5095） | GMKtec G5S（同页列出） | GMKtec 官方店 | $229.99 | 2026-12-17 | S4-254 | 同上 |
| USB 摄像头（1080p） | Logitech Brio 105 | 罗技官方店 | $39.99 | 2026-12-17 | S4-260/261 | https://www.logitech.com/en-us/business/shop/p/brio-105-business-webcam |
| USB 摄像头（1080p） | Logitech C920s | 罗技官方店 | $54.99（原价 $69.99） | 2026-12-17 | S4-259 | https://www.logitech.com/en-us/shop/p/c920s-pro-hd-webcam |
| USB 摄像头（720p） | Logitech C270 | 罗技官方店 | $29.99 | 2026-12-17 | S4-257/258 | https://www.logitech.com/en-us/shop/p/c270-hd-webcam.960-001063 |

N100 级迷你主机价格区间：**$229.99–$299.99**（GMKtec 官方店同一页面上的三款型号：G5S N5095 / G3S N95 / G3 N100，S4-251..254）。USB 摄像头区间：**$29.99–$54.99**（罗技官方店三款，S4-257..261）。

### A.2 未取到的价格（不凭印象填写）

| 项目 | 状态 |
|---|---|
| 京东/淘宝/天猫任何人民币报价 | 未取到（页面打不开，搜索摘要价格不作为依据） |
| 立创商城 Raspberry Pi 5 人民币价 | 未取到（站内商品页未命中，反爬） |
| 树莓派中国大陆授权经销商价 | 未取到（raspberrypi.com 经销商页 403） |
| Beelink EQ13（Frigate 官方推荐的 N100 机型）官方价 | 未取到（已从官方商店 EQ 系列在售列表消失，疑似停产） |
| Google Coral USB Accelerator 价格 | 未取到；官方产品页已 404（S4-262），且 Frigate 官方明确不再推荐（S4-208），方案不应依赖 Coral |
| microSD 卡以外存储（SSD 等） | 未取到 |

### A.3 三种配置的 20 组成本（含 1 台教师机，全部 USD）

**配置一：现成电脑/旧笔记本 + 模拟视频流（基础档）**

- 单组 $0，20 组合计 **$0**，教师机复用现有电脑。
- 可行性依据：任意 AVX2 Intel 主机可跑 Frigate（S4-209）；Frigate 以 Docker 容器运行（S4-216）；相机可直接填自定义 RTSP 地址（S4-218）；go2rtc 支持多种流类型（S4-220）、其 exec 源可运行 ffmpeg 生成流（S4-221）；MediaMTX 可作为零依赖 RTSP 服务器并用 FFmpeg 发布流（S4-222/223）。纯 CPU 检测官方不推荐，应改用 OpenVINO CPU 模式（S4-213）。

**配置二：N100 迷你主机 + USB 摄像头**

- 推荐组配：GMKtec NucBox G3（N100，8GB+256GB）$299.99 + Brio 105（1080p）$39.99 = **$339.98/组**
  - 20 组：339.98 × 20 = $6,799.60；教师机 $339.98；**合计 $7,139.58**
- 经济组配：GMKtec G3S（N95）$249.99 + C270（720p）$29.99 = **$279.98/组**（Frigate 检测用低分辨率流，720p 足够）
  - 20 组：279.98 × 20 = $5,599.60；教师机 $279.98；**合计 $5,879.58**
- 区间：**$5,879.58 – $7,139.58**。官方对 N100 的能力描述为「可对数路 1080p 摄像头做低中强度检测」（S4-210），每组 1 路摄像头绰绰有余；OpenVINO 性能表显示 N100 只能跑一个检测器实例（S4-212），每组单摄像头正合适。

**配置三：树莓派 5 + AI HAT+ + USB 摄像头**

- 单组（4GB 版）：Pi 5 4GB $110.00 + AI HAT+ 13 TOPS $76.95 + 27W 电源 $11.95 + 64GB microSD $30.95 + Active Cooler $12.95 + Brio 105 $39.99 = **$282.79/组**
  - 20 组：282.79 × 20 = $5,655.80；教师机 $282.79；**合计 $5,938.59**
- 单组（8GB 版）：同上但主板 $175.00 = **$347.79/组**
  - 20 组：347.79 × 20 = $6,955.80；教师机 $347.79；**合计 $7,303.59**
- 注意：**AI Kit 已停产**（S4-237），成本表必须按 AI HAT+（Hailo-8L 13 TOPS / Hailo-8 26 TOPS，S4-236）计；PiShop 是美国经销商，需加运费与关税（未取到）。

**与课程草稿成本档位的比对**：草稿「基础档 0 元」成立（配置一）。草稿「进阶档约 500 元（树莓派+AI Kit）」**不成立**：仅一块 Pi 5 4GB 就 $110（约数倍于预算的人民币等值），20 组进阶档实际量级在 **$5,938.59–$7,303.59**；且「AI Kit」名称需改为「AI HAT+」。N100 方案（配置二）与树莓派方案成本同量级，选择依据应是检测性能与运维便利而非价格。

## B. 技术依据（全部出自 docs.frigate.video 等官方文档）

**B6 硬件要求与检测器**：Frigate 支持多种检测器（S4-204）：Hailo-8/8L（S4-205，含树莓派 5 AI Kit 的 PCIe HAT，S4-206）、Google Coral（单个 Coral 可撑多路摄像头 S4-207，但官方已不再推荐新装使用 S4-208）、OpenVINO（N100 只能单实例，S4-212）。纯 CPU 跑 tflite 官方不推荐（S4-213）。对象检测不能同时混用多个检测器（S4-214）；多路摄像头时一个检测器可能不够，需多实例（S4-215）。树莓派路线：AI Kit 的 M.2 卡经 PCIe 接入 Pi 5（S4-217）。每组 2 学生 1 路摄像头时，N100（OpenVINO 单实例）与 Pi 5 + Hailo-8L 都满足。

**B7 模拟流作输入**：可行，两条路径均有官方佐证。（1）Frigate 相机向导可直接填自定义 RTSP 地址（S4-218），检测流走 go2rtc 本机 8554 重流（S4-219）；go2rtc 支持多种流类型（S4-220），其 exec 源「可运行外部程序（ffmpeg、gstreamer、rpicam 等）并接收媒体流」（S4-221）。（2）独立方案用 MediaMTX：零依赖流媒体服务器/代理（S4-222），README 明确支持用 FFmpeg 发布 RTSP 等协议流（S4-223）。即：预先用 ffmpeg 把视频文件循环推流到 MediaMTX，Frigate 把 `rtsp://<主机>:8554/<路径>` 当相机。

**B8 许可证**：Frigate 源码为 MIT（S4-202）：允许免费使用、复制、修改、再分发，含商用；唯一义务是保留版权与许可声明（S4-203）。学校/公司在课堂与再分发场景合规使用没有障碍；分发修改版时随附原许可文本即可。

**B9 内置检测类别**：Frigate 内置标签来自 Google Coral 测试数据（COCO 类，S4-224），清单含 bird、cat、dog 与 person 等课程所需类别（S4-225），开箱即可用。默认只跟踪 person（S4-226），检测猫、鸟需在 `objects.track` 中加配置。调阈值用对象过滤器（尺寸/形状/置信度，S4-227），调区域用 Zones（S4-228）——课程「改配置、调区域和阈值」的三个抓手均有官方文档支撑。

**B10 离线安装**：官方 Docker 文档确认 `docker save` 把镜像（含全部层与标签）导出为 tar（S4-229），官方示例明确「生成备份供 docker load 使用」（S4-230），`docker load` 从 tar 归档恢复镜像与标签（S4-231）。流程：有网机器 `docker pull` Frigate 0.18.4 镜像（当前稳定版 0.18.4，S4-201，课程版本号成立）→ `docker save` → 拷入无网教室 → `docker load`。模型文件同理：Hailo 默认模型（YOLOv6n）随 Frigate Hailo 集成自动选择（S4-205 所在章节），无需运行时联网。

## C. 课程内容的合法复用

| # | 资源 | 机构 | 许可证（原文见来源） | 语种 | 年级 | 商用 | 修改 | 来源 |
|---|---|---|---|---|---|---|---|---|
| 1 | Day of AI | MIT 团队（dayofai.org） | CC BY-NC-SA 4.0，仅限非商业使用 | 英文 | 未在已抓页面标注 | 不允许 | 允许（相同方式共享） | S4-263 |
| 2 | AI4K12（Five Big Ideas/指南） | AAAI+CSTA 联合（S4-274） | CC BY-NC-SA 4.0；商用需特别安排（S4-275） | 英文 | K-12 指南（S4-273） | 不允许 | 允许（相同方式共享） | S4-264 |
| 3 | CodeAI（原 Code.org）课程 | CodeAI 501(c)(3) | 课程与教程材料 CC BY-NC-SA 4.0；代码 Apache 2.0（S4-267） | 英文 | K-12 | 不允许 | 允许（相同方式共享） | S4-265/266 |
| 4 | Machine Learning for Kids | Dale Lane/IBM | 网站免费工具（S4-268）；教案与教师笔记库 Apache-2.0（S4-269），允许商用与修改 | 界面含简/繁中文（S4-276），内容英文 | 小学—初中 | 教案允许 | 教案允许（保留许可声明） | S4-268/269 |
| 5 | Teachable Machine | Google Creative Lab | 开源代码 Apache-2.0（S4-270），允许商用与修改 | 英文 | 工具（非课程） | 代码允许 | 允许 | S4-270 |
| 6 | 虚谷号 vvBoard | vvlink（中国） | MIT（S4-271/272），允许商用与修改 | 中文 | 中小学 AI 教育开源硬件（S4-277） | 允许 | 允许（保留声明） | S4-271/272/277 |

结论：**CC BY-NC-SA 4.0 的资源（Day of AI、AI4K12、CodeAI 课程）在盈利性培训或出售课程包的场景不可直接商用**；学校校内教学（非商业）可自由使用并修改，需署名并以相同许可开放。**Apache-2.0/MIT 的资源（ML4K 教案、Teachable Machine 代码、虚谷号）允许商用与闭源组合使用**，保留许可声明即可。课程草稿若计划收费分发，应优先基于第 4/5/6 项。

国内开源许可资源：**虚谷号（MIT）已核实**。检索到的其他中文项目（如面向中小学 AI 通识教育的交互资源 falling-feather/nova）**无 LICENSE 文件**（GitHub API 返回 404），按版权默认保留，不列入可复用清单；国家中小学智慧教育平台的 AI 通识资源未声明开源许可，未核实。

## 附：复核方式

- `scripts/fetch_verify.py fetch|verify|row|reverify`：抓取 → 文本提取 → 逐字验证 quote → 追加登记。
- 最终复核：本次 77 行（S4-201..S4-277）quote 逐字一致、编号无重复、字段数 7，0 问题。
- 页面原文：`pages/*.txt`（含抓取 URL 与时间戳 mtime 2026-12-17）。

## 主线程复核说明（2026-12-17）

- S4-232（树莓派 5 16GB 版 305 美元）、S4-253（G3S 249.99 美元）、S4-254（G5S 229.99 美元）、S4-256（库存 34）：主线程复核时页面上已不是这些数字，四行移到 `sources-unverified.tsv`，不要引用。A.3 配置二的"经济组配"依赖 S4-253，不要再按 5879.58 美元引用。
- 人民币报价另见 `prices-cny.md`（S6 系列）。
