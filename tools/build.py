#!/usr/bin/env python3
"""
离线静态站生成器（仅依赖 Python 标准库）。

读取 content/*.json 与 web/*，生成 dist/index.html（资源全部内联，可直接双击打开）
以及 dist/data.json（结构化数据副本，便于复核与二次加工）。

用法：
    python3 tools/build.py
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
WEB = ROOT / "web"
DIST = ROOT / "dist"


def load_json(name: str) -> dict:
    with (CONTENT / name).open("r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8")


def build() -> dict:
    sources = load_json("sources.json")
    entries = load_json("entries.json")

    css = read_text(WEB / "style.css")
    calc_js = read_text(WEB / "calc.js")
    app_js = read_text(WEB / "app.js")

    data = {
        "sources": sources["sources"],
        "entries": entries["entries"],
        "categories": entries["categories"],
        "verified_date": sources["verified_date"],
        "evidence_levels": sources["evidence_levels"],
    }
    data_json = json.dumps(data, ensure_ascii=False)

    # 防止内联脚本中的 </script> 字符串破坏 HTML 解析
    safe_data = data_json.replace("</", "<\\/")
    safe_calc = calc_js.replace("</", "<\\/")
    safe_app = app_js.replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>就医与医保自助手册 · 中文循证离线站</title>
<style>
{css}
</style>
</head>
<body>
<header class="site">
  <div class="wrap">
    <h1>就医与医保自助手册</h1>
    <p>中文循证离线知识库：流程、材料、报销规则、模板、问答与地方差异提示。</p>
    <p>法条与政策来源核实日期：{sources['verified_date']} · 收录条目 {len(data['entries'])} 条 · 官方来源 {len(data['sources'])} 条</p>
    <div class="disclaimer">
      <strong>免责声明：</strong>本站内容为科普信息，不构成法律意见、诊疗建议或报销承诺。具体待遇标准以参保地医保经办机构与定点医疗机构口径为准；复杂情形请咨询当地医保部门、医疗机构或专业人士。
    </div>
  </div>
</header>

<div class="wrap">
  <section class="calc-section card" id="calculator">
    <h3>医保报销估算器（纯前端，数据不出本机）</h3>
    <p class="summary">输入金额与参保地待遇参数，估算统筹基金与个人负担；所有比例、起付线、封顶线需替换为当地实际数值。</p>
    <div class="calc-grid">
      <div>
        <div class="field"><label>医疗总费用（元）</label><input id="pool-total" type="number" min="0" step="0.01" placeholder="如 10000"></div>
        <div class="field"><label>政策范围内费用（目录内，元）</label><input id="pool-covered" type="number" min="0" step="0.01" placeholder="如 8000"></div>
        <div class="field"><label>起付线（元）</label><input id="pool-deductible" type="number" min="0" step="0.01" placeholder="如 1000"></div>
        <div class="field"><label>报销比例（0–1，如 0.8 表示 80%）</label><input id="pool-rate" type="number" min="0" max="1" step="0.05" placeholder="0.8"></div>
        <div class="field"><label>年度封顶线（元，可选）</label><input id="pool-cap" type="number" min="0" step="0.01" placeholder="留空表示不设封顶"></div>
        <button class="copy-btn" id="pool-calc">估算统筹报销</button>
        <div class="calc-result" id="pool-result"><div class="notice">结果将在此显示，并附计算公式与法条来源。</div></div>
      </div>
      <div>
        <div class="field"><label>基本医保报销后合规个人负担（元）</label><input id="ill-out" type="number" min="0" step="0.01" placeholder="如 30000"></div>
        <div class="field"><label>大病保险起付线（元）</label><input id="ill-deductible" type="number" min="0" step="0.01" placeholder="如 15000"></div>
        <div class="field"><label>大病报销比例（0–1）</label><input id="ill-rate" type="number" min="0" max="1" step="0.05" placeholder="0.6"></div>
        <div class="field"><label>大病封顶线（元，可选）</label><input id="ill-cap" type="number" min="0" step="0.01" placeholder="留空表示不设封顶"></div>
        <button class="copy-btn" id="ill-calc">估算大病保险</button>
        <div class="calc-result" id="ill-result"><div class="notice">结果将在此显示，并附计算公式与政策来源。</div></div>
      </div>
    </div>
  </section>

  <div class="toolbar">
    <input type="search" id="search" placeholder="搜索关键词：异地就医 / 病历 / 个人账户 / 大病保险 …">
    <div class="chips" id="chips"></div>
  </div>

  <main id="entries"></main>

  <footer class="site">
    <p>条目证据等级：法律 / 行政法规 / 部门规章 / 国务院规范性文件 / 部门规范性文件 / 官方解读（经办口径）/ 地方口径 / 经验建议。</p>
    <p>地方差异条目仅提供官方查询入口与“以参保地为准”提示，本站不编造地方标准、赔偿案例数字或案号。</p>
    <p>如发现条文过时或链接失效，请在仓库 Issue 中反馈条文名称、条款号与实际情况。</p>
  </footer>
</div>

<script>
window.HANDBOOK_DATA = {safe_data};
</script>
<script>
{safe_calc}
</script>
<script>
{safe_app}
</script>
</body>
</html>
"""

    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "index.html").write_text(html, encoding="utf-8")
    (DIST / "data.json").write_text(data_json, encoding="utf-8")

    return {
        "entries": len(data["entries"]),
        "sources": len(data["sources"]),
        "index_html_kb": round((DIST / "index.html").stat().st_size / 1024, 1),
    }


if __name__ == "__main__":
    summary = build()
    print("构建完成：")
    print(f"  条目数：{summary['entries']}")
    print(f"  法条/政策来源数：{summary['sources']}")
    print(f"  dist/index.html：{summary['index_html_kb']} KB")
    sys.exit(0)
