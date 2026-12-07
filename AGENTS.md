# PROJECT KNOWLEDGE BASE

**Generated:** 2026-04-12
**Updated:** 2026-12-07
**Commit:** 077c766
**Branch:** main
**Remote:** flybear16/otto123（GitHub Pages: https://flybear16.github.io/otto123/）

## OVERVIEW

OTTO 123 是面向中小学生的开源机器人创客教育项目，基于 OTTO Robot 开源硬件 + AI 语音交互。Docsify 静态文档站，三大商业模式：学校社团课、晚托班、C 端周末班。固件源码在独立仓库。

当前处于 v6.0.0 重启阶段（30 天最小验证计划，见 `docs/plans/2026-09-22-v6-plan.md`），并新增 MuJoCo 强化学习仿真实验室（`growth/labs/L3-mujoco-rl`）。

## STRUCTURE

```
otto123/
├── needs/              # 1. 需求（用户画像、竞品分析）
├── solution/           # 2. 解决方案（愿景、产品、里程碑）
├── business/           # 3. 商业模式（school/ daycare/ weekend/）
├── growth/            # 4. 增长（运营手册、课程体系、labs/ 仿真实验室）
├── barriers/          # 5. 壁垒（核心价值主张）
├── docs/              # plans/（v6 计划）+ research/（日期前缀调研报告）
├── materials/         # 日期前缀素材文档（课程包、新闻材料）
├── daily/             # 每日简报（21h-briefing）
├── system/            # 技术架构（固件、后端、协议）
├── prototype/         # 原型设计
├── src/               # 空占位目录（curriculum/firmware/tools，代码在独立仓库）
├── pressure-test/     # 商业模式压力测试
├── _media/            # 静态资源（logo、PWA manifest）
├── _archive/prd/      # PRD 存档
├── changelog.md       # 版本历史（含 v2-v5 归档期）
├── TODO.md            # 任务清单
└── README.md          # 项目入口
```

## WHERE TO LOOK

| 任务     | 位置                       | 说明        |
| ------ | ------------------------ | --------- |
| 了解项目   | `README.md`              | 项目整体介绍    |
| 项目概述   | `needs/` `solution/`     | 需求分析、解决方案 |
| 学校社团课  | `business/school/`       | 完整分析文档    |
| 晚托班方案  | `business/daycare/`      | 晚托班商业模式   |
| C 端周末班  | `business/weekend/`      | 周末/假期班方案  |
| 运营 SOP  | `growth/`                | 运营手册、课程体系 |
| 仿真实验室  | `growth/labs/L3-mujoco-rl` | MuJoCo 强化学习实验课 |
| v6 计划   | `docs/plans/2026-09-22-v6-plan.md` | 当前阶段的执行计划 |
| 调研报告   | `docs/research/`         | 日期前缀调研文档   |
| 素材/课程包 | `materials/`             | 日期前缀素材文档   |
| 每日简报   | `daily/`                 | 21 点简报存档    |
| 一堂课程   | `yitang/`                | 本地存在但已 gitignore（不入库） |
| 技术架构   | `system/`                | 固件/后端/前端/协议 |
| 原型      | `prototype/`             | 产品原型演示     |
| PRD 文档 | `_archive/prd/compound/` | 产品需求文档    |
| 版本历史   | `changelog.md`           | v2-v5 历史补全   |

## CODE MAP

无源码（`src/` 下 curriculum/firmware/tools 均为空占位目录，固件代码在独立仓库）。文档站基于 Docsify。

| 组件     | 位置          | 说明          |
| ------- | ----------- | ----------- |
| 侧边栏导航  | `_sidebar.md` | 文档目录树       |
| 顶部导航   | `_navbar.md` | 9个主链接       |
| 封面页    | `_coverpage.md` | 文档站封面       |
| Docsify | `index.html` | 主题色 #42b983  |
| PWA     | `_media/manifest.json` | 应用图标、主题色  |

## CONVENTIONS

* 文档使用中文编写
* 目录采用编号前缀：`01-`, `02-`, `03-` 等
* 新增散篇文档用日期前缀：`YYYY-MM-DD-标题.md`（`docs/research/`、`docs/plans/`、`materials/`、`daily/` 均遵守）
* 提交信息格式：`docs(范围): 描述` / `feat(范围): 描述`
* 商业模式文档在 `business/` 目录下
* 图片资源统一放在 `_media/` 目录
* 文档头部包含：版本号、创建日期、作者
* `_sidebar.md` 链接必须用绝对路径（以 `/` 开头）

## ANTI-PATTERNS (THIS PROJECT)

* 无需代码 lint/format 配置（纯文档项目）
* 无需 CI/CD 配置（静态文档站，无 GitHub Actions）
* 无需测试框架（文档项目）
* 禁止在侧边栏链接中使用相对路径

## UNIQUE STYLES

* 采用 Docsify 风格构建静态文档站
* 使用中文标题和内容
* 商业模式文档包含财务模型、谈判策略、执行 SOP
* 五步法框架：needs → solution → business → growth → barriers
* 单元模型和 ROI 方法论体系（L1-L6）

## COMMANDS

```bash
# 本地预览文档站
docsify serve .

# 截图脚本（有语法错误，第19行需修复）
./screenshot_pages.sh
```

## NOTES

* 固件代码在独立仓库；本地 `src/` 目录只有空占位子目录
* 静态网站托管于 GitHub Pages（flybear16.github.io/otto123，无自动化部署，推 main 即生效）
* `.nojekyll` 文件存在，用于跳过 Jekyll 处理
* `.gitignore` 排除：`.claude/`（本地 AI 配置）、`yitang/`（本地课程资料）、`.v2c/`（video2code 工具元数据）、`.agents/` + `agent/` + `skills-lock.json`（dbskill 本地技能安装）——这些仅存在于本地，不要试图提交
* `screenshot_pages.sh` 有语法错误（line 19: 字符串后有多余 `n`），使用前需修复
* 多智能体角色设定见 README（main/creator/canmou/yunying/dev/jinhua）
