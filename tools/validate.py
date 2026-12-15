#!/usr/bin/env python3
"""
内容与产物校验脚本（仅依赖 Python 标准库 + 本机 Node）。

校验项：
  1. 条目数量在 25–40 之间；
  2. 条目必填字段完整（id/category/title/summary/body/sources/evidence/tags）；
  3. 条目引用的来源在 sources.json 注册表内，条款号非空；
  4. 证据等级取自注册表枚举；
  5. 六大类内容全部覆盖；
  6. 来源 URL 为官方域名白名单内的 http(s) 链接，核实日期为 2026-12-15；
  7. 条目 id 唯一；
  8. 调用 Node 运行计算器核心公式测试；
  9. 构建产物 dist/index.html 已生成且无外部脚本/样式引用。

用法：
    python3 tools/validate.py
退出码：0 通过；1 存在校验失败。
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DIST = ROOT / "dist"

VERIFIED_DATE = "2026-12-15"
ENTRY_MIN, ENTRY_MAX = 25, 40
REQUIRED_FIELDS = ["id", "category", "title", "summary", "body", "sources", "evidence", "tags"]
REQUIRED_CATEGORIES = {"timeline", "evidence", "calc", "template", "faq", "region"}
OFFICIAL_DOMAINS = {
    "gov.cn",
    "npc.gov.cn",
    "mohrss.gov.cn",
    "nhsa.gov.cn",
    "nhc.gov.cn",
    "court.gov.cn",
    "moj.gov.cn",
    "12348.gov.cn",
}

failures: list[str] = []
warnings: list[str] = []


def check(condition: bool, message: str) -> None:
    if condition:
        print(f"  ✓ {message}")
    else:
        failures.append(message)
        print(f"  ✗ {message}")


def host_allowed(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    host = (parsed.hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in OFFICIAL_DOMAINS)


def main() -> int:
    print("== 1. 读取内容数据 ==")
    sources = json.loads((CONTENT / "sources.json").read_text(encoding="utf-8"))
    entries_doc = json.loads((CONTENT / "entries.json").read_text(encoding="utf-8"))
    source_list = sources["sources"]
    entries = entries_doc["entries"]
    source_map = {s["id"]: s for s in source_list}

    check(ENTRY_MIN <= len(entries) <= ENTRY_MAX, f"条目数量 {len(entries)} 在 {ENTRY_MIN}–{ENTRY_MAX} 之间")
    check(len(source_list) >= 8, f"官方来源数量 {len(source_list)}（≥8）")

    print("== 2. 条目字段与引用校验 ==")
    seen_ids: set[str] = set()
    used_source_ids: set[str] = set()
    category_set: set[str] = set()

    for e in entries:
        eid = e.get("id", "<缺 id>")
        for field in REQUIRED_FIELDS:
            value = e.get(field)
            nonempty = isinstance(value, (list, str)) and len(value) > 0
            check(nonempty, f"[{eid}] 字段 {field} 非空")
        if eid in seen_ids:
            failures.append(f"[{eid}] id 重复")
        seen_ids.add(eid)
        category_set.add(e.get("category"))

        if not isinstance(e.get("body"), list) or not all(isinstance(x, str) and x.strip() for x in e["body"]):
            failures.append(f"[{eid}] body 必须为非空字符串列表")
        if not isinstance(e.get("tags"), list):
            failures.append(f"[{eid}] tags 必须为列表")

        evidence = e.get("evidence")
        check(evidence in sources["evidence_levels"], f"[{eid}] 证据等级 “{evidence}” 在枚举内")

        refs = e.get("sources", [])
        if not isinstance(refs, list) or len(refs) == 0:
            failures.append(f"[{eid}] sources 至少一条引用")
            continue
        for ref in refs:
            sid = ref.get("source")
            article = ref.get("article", "")
            if sid not in source_map:
                failures.append(f"[{eid}] 引用来源 {sid} 未在注册表")
            else:
                used_source_ids.add(sid)
            if not isinstance(article, str) or not article.strip():
                failures.append(f"[{eid}] 条款号为空")

        if not isinstance(e.get("region_note"), bool):
            failures.append(f"[{eid}] region_note 必须为布尔值")

    missing_cats = REQUIRED_CATEGORIES - category_set
    check(not missing_cats, f"六大类全部覆盖（缺失：{sorted(missing_cats) or '无'}）")

    print("== 3. 来源注册表校验 ==")
    for s in source_list:
        sid = s["id"]
        check(s.get("verified") == VERIFIED_DATE, f"[{sid}] 核实日期为 {VERIFIED_DATE}")
        check(host_allowed(s["url"]), f"[{sid}] URL 域名为官方白名单：{s['url']}")
        for field in ("title", "doc_type", "issuer"):
            check(bool(s.get(field)), f"[{sid}] {field} 非空")
    unused = set(source_map) - used_source_ids
    if unused:
        warnings.append(f"以下来源未被条目引用：{sorted(unused)}")

    print("== 4. 计算器核心公式测试（Node） ==")
    node = subprocess.run(
        ["node", str(ROOT / "tests" / "test_calculator.cjs")],
        capture_output=True, text=True,
    )
    print(node.stdout.strip())
    if node.returncode != 0:
        failures.append("Node 计算器测试未通过")
        print(node.stderr.strip())

    print("== 5. 构建产物校验 ==")
    build = subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], capture_output=True, text=True)
    print(build.stdout.strip())
    if build.returncode != 0:
        failures.append("build.py 构建失败")
        print(build.stderr.strip())

    index = DIST / "index.html"
    check(index.exists(), "dist/index.html 已生成")
    if index.exists():
        html = index.read_text(encoding="utf-8")
        for e in entries:
            check(e["title"] in html, f"产物包含条目 {e['id']} 标题")
        external = re.findall(r'<script[^>]+src=|<link[^>]+href=', html)
        check(len(external) == 0, "产物无外部脚本/样式引用（资源内联）")
        check("免责声明" in html, "产物包含显著免责声明")

    print("\n== 汇总 ==")
    for w in warnings:
        print(f"  ⚠ {w}")
    if failures:
        print(f"  ✗ 共 {len(failures)} 项失败：")
        for f in failures:
            print(f"    - {f}")
        return 1
    print(f"  ✓ 全部通过：条目 {len(entries)} 条，来源 {len(source_list)} 条。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
