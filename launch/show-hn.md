# Show HN：就医与医保自助手册 — 中文循证离线静态站

## 标题（备选）

- Show HN: A Chinese evidence-based offline handbook for hospital visits and medical insurance reimbursement
- Show HN: 中文就医与医保自助手册（离线单文件，每条规则回链官方法规）

## 首发正文

Hi HN. I built a small offline static handbook for ordinary people in China navigating hospital visits and basic medical insurance reimbursement.

**What it is**

- A single-file static site (`dist/index.html`), zero dependencies, all CSS/JS/data inlined — works offline on a phone browser, no account, no CDN.
- 37 seed entries across six categories: end-to-end visit timeline and time limits, document/evidence checklists, reimbursement rules, copy-ready templates, FAQ, and regional-variation notes.
- Every rule traces back to a named law/regulation, article number, and an official URL (gov.cn, nhsa.gov.cn, mohrss.gov.cn), with an evidence level (law / administrative regulation / departmental rule / normative document / official interpretation / local rule / practical advice). Sources were verified accessible on 2026-12-15.
- A pure front-end estimator for pooled-fund reimbursement and critical-illness insurance second-layer payout; results show the formula and the law citation. No numbers are sent anywhere.

**Why**

Most Chinese-language guidance on this either mixes marketing with advice, dumps full law texts without a process path, or assumes you already know local deductible/rate rules. This project sticks to the national-level framework, links official sources per entry, and explicitly marks anything that varies by region as "follow your local insurer's rules" — it does not invent local thresholds, case numbers, or case IDs.

**Non-goals**

No lawyer referral, no paid consultation, no bulk scraping of judgments or medical records, no diagnosis or treatment advice. It's a civic-style科普 guide, not legal/medical counsel.

**Stack**

- Generator: Python 3 standard library only (`tools/build.py`)
- Frontend: vanilla HTML/CSS/JS; calculator core is a shared UMD module unit-tested in Node (`tests/test_calculator.cjs`)
- Validation: `tools/validate.py` checks entry count, required fields, source references, official-domain URL whitelist, evidence levels, and that the shipped bundle has no external assets

Repo: `github.com/lewisliu620/cn-labor-handbook` · README (Chinese), `docs/PLAN.md` with competitor survey and risk notes, launch materials under `launch/`.

Feedback welcome especially on: source accuracy, missing high-frequency scenarios, and whether the estimator's wording is clear enough that people don't mistake it for a benefit promise.

## 作者第一条评论（占位，发布时补充）

> 补充几点：
> 1. 离线用法：`python3 tools/build.py` 后直接打开 `dist/index.html`，或 `python3 -m http.server --directory dist`。
> 2. 所有地方待遇数值（起付线/比例/封顶线）都没有写死，计算器里需要自己代入参保地实际参数。
> 3. 条目来源核实日期是 2026-12-15；如果发现条文修订或链接失效，欢迎按 README 的纠错格式提 Issue。
> 4. 本站不导流律师/保险，也不做个案代理；复杂争议请走当地医保经办、医疗纠纷调解或法定渠道。
