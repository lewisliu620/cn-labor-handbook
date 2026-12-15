# 就医与医保自助手册（中文循证离线站）

> 一个零依赖、可离线打开的中文就医流程与医保报销自助知识库：每条规则附法律/政策名称、条款号、官方来源链接与证据等级，配纯前端报销估算计算器。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](#贡献与纠错)
[![Runtime](https://img.shields.io/badge/构建-Python%203%20标准库-orange.svg)](#快速开始)
[![Offline](https://img.shields.io/badge/站点-纯静态%20内联-brightgreen.svg)](#快速开始)
[![CI](https://img.shields.io/badge/CI-make%20test-blue.svg)](#测试与复现)

> 远端仓库：`lewisliu620/cn-labor-handbook`（`github.com/lewisliu620/cn-labor-handbook`）；本地目录名 `cn-labor-handbook` 沿用 P4 任务编号。经调研后领域由「劳动仲裁」切换为「就医流程与医保」，切换依据见 [`docs/PLAN.md`](docs/PLAN.md)。

![桌面端 1440×1000](docs/assets/site-desktop.png)

![移动端 390×844](docs/assets/site-mobile.png)

## ⚠️ 免责声明

本站内容为**科普信息，不构成法律意见、诊疗建议或报销待遇承诺**。具体医保待遇标准以参保地医保经办机构与定点医疗机构口径为准；复杂情形请咨询当地医保部门（12393）、医疗机构或专业人士。本站不做律师导流、付费咨询，也不批量抓取裁判文书或病历数据。

## 30 秒快速开始

无需安装任何第三方依赖（Python 3 标准库 + 原生浏览器 JS）：

```bash
# 1. 生成离线静态站（产出 dist/index.html，资源全部内联）
python3 tools/build.py

# 2. 直接双击打开 dist/index.html，或起本地静态服务器预览（统一端口 8173）
python3 -m http.server 8173 --directory dist
# 浏览器访问 http://127.0.0.1:8173
```

## 测试与复现

```bash
make test          # 统一入口：Node 计算器断言 + JS 语法检查 + Python 全量校验
bash scripts/demo.sh   # 一键复现：构建 → 校验 → 起服务 curl 自测 → 浏览器交互冒烟与截图 → 关服务
make capture       # 仅重跑 Playwright 交互自测与双端截图（Chromium）
```

CI（`.github/workflows/ci.yml`）在 Python 3.12 + Node 22 环境执行 `make test`。

## 内容结构（六大类，37 条种子条目，12 条官方来源）

| 分类 | 覆盖内容 |
| --- | --- |
| 流程时间线与时效 | 挂号就诊全流程、参保登记、退休医保年限、门诊/住院结算、异地就医备案、纠纷途径、手工报销 |
| 材料与证据清单 | 门诊留存材料、住院材料、病历复印申请身份材料、票据保管、医保凭证与代办 |
| 报销计算规则 | 基金支付范围、不予支付四类费用、起付线/比例/封顶线、甲乙类药品、大病保险、个人账户家庭共济、异地结算规则、失业期间医保 |
| 可复制模板 | 异地备案信息、病历复印申请、手工报销清单、家庭费用台账 |
| 常见问答 | 电子凭证、急诊未备案、门诊慢特病、生育费用、断缴接续、家庭共济、违规收费反映、骗保后果 |
| 地方差异提示 | 待遇标准、居民缴费期与等待期、门特病种差异、官方查询入口 |

每条条目标注证据等级：**法律 / 行政法规 / 部门规章 / 国务院规范性文件 / 部门规范性文件 / 官方解读（经办口径）/ 地方口径 / 经验建议**。地方差异条目只给官方入口与“以参保地为准”提示，不编造地方标准、案例数字或案号。

## 功能

- **离线可读**：单文件 `dist/index.html`，CSS/JS/数据全部内联，无 CDN、无外部请求；手机浏览器可直接打开。
- **关键词搜索 + 分类筛选**：标题、摘要、标签、正文本地匹配。
- **报销估算计算器**：统筹基金估算、大病保险二次估算；结果附计算公式与法条来源；输入非法值返回 0，不产生 NaN。
- **模板一键复制**：备案、病历复印、手工报销等模板文本可直接复制。
- **来源可追溯**：每条规则回链 gov.cn / nhsa.gov.cn / mohrss.gov.cn 等官方页面，核实日期 2026-12-15。

## 与常见方案的对比

| 维度 | 本站 | 通用搜索引擎/问答 | 商业保险/医院指南 | 通用法律手册类 App |
| --- | --- | --- | --- | --- |
| 离线可用 | ✅ 单文件内联 | ❌ 依赖网络 | 多数 ❌ | 部分 ✅ |
| 来源可追溯 | ✅ 法规名+条款+官方 URL | ❌ 来源混杂 | 常夹带产品导向 | ✅ 但按法律全文组织，不面向办事流程 |
| 报销估算 | ✅ 附公式与法条 | ❌ 多为经验估算 | 偏向自家产品 | ❌ |
| 价格 | 免费开源 | 免费 | 常带销售引导 | 免费/付费不等 |
| 适配人群 | 普通参保人办事自助 | 泛信息检索 | 保险客户 | 法律从业者 |

> 表中“离线/来源”为功能事实；性能与流量类数字本站不做估算宣传。

## 目录

```
cn-labor-handbook/
├── content/            # 结构化内容：sources.json（法规注册表）、entries.json（条目）
├── web/                # 前端源码：style.css、calc.js（纯函数）、app.js（渲染/交互）
├── tools/              # build.py（生成器）、validate.py（校验）
├── scripts/            # capture_site.py（Playwright 截图/交互断言）、demo.sh（一键复现）
├── tests/              # test_calculator.cjs（Node 计算器公式测试）
├── examples/           # 填写样例：费用台账、手工报销清单
├── docs/PLAN.md        # 定位、竞品调研、MVP 边界、架构、里程碑、风险
├── docs/assets/        # 真实页面截图（桌面/移动/计算器）
├── launch/             # 发布物料（HN、X、中文社区、awesome 目标、30 天日历）
├── .github/            # CI、Issue 模板、PR 模板
├── dist/               # 构建产物（build.py 生成）
├── CHANGELOG.md        # 版本记录
├── CONTRIBUTING.md     # 贡献与纠错规则
├── LICENSE             # MIT
└── 交付说明.md          # 实现内容、验证命令与输出摘要、待办事项
```

## Roadmap

- v0.1（当前）：37 条种子条目 + 计算器 + 离线单文件站 + 校验脚本。
- v0.2：补充门诊慢特病、生育津贴、医疗救助等条目；增加条目 JSON 的本地贡献模板。
- v0.3：条目级“最近复核日期”与过期提醒；可选生成 PDF/EPUB 离线包。
- v1.0：接入各统筹地区公开待遇政策的结构化采集（仅官方公开数据，经人工复核后入库）。

## 贡献与纠错

欢迎提交 Issue 或 PR：

- **纠错**：注明条目 ID、法规名称、条款号、你核实到的最新官方链接与日期；
- **补条目**：参照 `content/entries.json` 既有字段结构，附官方来源 URL 与证据等级；
- 不接受：律师/付费咨询导流、未核实的地方标准、案例数字或案号、商业保险推销内容。

页面截图由 `scripts/capture_site.py` 用本机 Chromium 真实渲染生成（桌面 1440×1000、移动 390×844、计算器结果），可随时 `make capture` 重跑覆盖；如需 GIF，可在本地静态服务开启后用录屏工具补录搜索与计算器操作。

## License

[MIT](LICENSE) © 2026 Lewis
