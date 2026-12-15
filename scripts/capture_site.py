#!/usr/bin/env python3
"""
真实页面交互自测 + 双端截图（Playwright + 本机 Chromium 146）。

流程：
  1. 调用 tools/build.py 重新构建 dist/；
  2. 在 127.0.0.1:8173 启动临时静态服务（被占用时回退临时端口，结束后确保关闭）；
  3. 浏览器打开页面，执行：条目渲染断言、关键词搜索筛选断言、
     统筹报销计算器断言（基金支付 5600.00）、大病保险断言（9000.00）；
  4. 产出 docs/assets/ 下桌面端、移动端、计算器结果三张 PNG。

可重跑：每次覆盖生成同名截图。无第三方内容上传，浏览器仅访问本机地址。
"""
from __future__ import annotations

import http.server
import pathlib
import socketserver
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ASSETS = ROOT / "docs" / "assets"
HOST = "127.0.0.1"
PORT = int(__import__("os").environ.get("PORT", "8173"))
CHROMIUM = "/usr/local/bin/chromium"

DESKTOP_SHOT = ASSETS / "site-desktop.png"
MOBILE_SHOT = ASSETS / "site-mobile.png"
CALC_SHOT = ASSETS / "site-calculator.png"


def build() -> None:
    subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], check=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST), **kwargs)

    def log_message(self, *_args):  # 静默访问日志
        pass


def main() -> int:
    build()
    ASSETS.mkdir(parents=True, exist_ok=True)

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    try:
        server = socketserver.ThreadingTCPServer((HOST, PORT), Handler)
        actual_port = PORT
    except OSError:
        # 8173 被占用时回退到临时端口，避免阻断截图流程
        server = socketserver.ThreadingTCPServer((HOST, 0), Handler)
        actual_port = server.server_address[1]
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://{HOST}:{actual_port}/index.html"
    print(f"临时静态服务：{url}")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=CHROMIUM,
                args=["--no-sandbox"],
            )

            # ---- 桌面端 1440x1000 ----
            desktop = browser.new_context(
                viewport={"width": 1440, "height": 1000},
                device_scale_factor=1,
            )
            page = desktop.new_page()
            page.goto(url, wait_until="networkidle")

            card_count = page.locator("#entries .card").count()
            assert card_count >= 25, f"条目卡片数 {card_count} 不足 25"
            print(f"✓ 桌面端渲染条目卡片 {card_count} 张")

            # 搜索筛选断言
            page.fill("#search", "异地就医")
            page.wait_for_timeout(150)
            filtered = page.locator("#entries .card")
            assert filtered.count() >= 1, "搜索「异地就医」无结果"
            first_title = filtered.first.locator("h3").inner_text()
            assert "异地" in first_title, f"搜索首条不相关：{first_title}"
            print(f"✓ 搜索「异地就医」命中首条：{first_title}")
            page.fill("#search", "")
            page.wait_for_timeout(150)

            page.screenshot(path=str(DESKTOP_SHOT), full_page=False)

            # 统筹报销计算器断言：(8000−1000)×0.8 = 5600.00
            page.fill("#pool-total", "10000")
            page.fill("#pool-covered", "8000")
            page.fill("#pool-deductible", "1000")
            page.fill("#pool-rate", "0.8")
            page.fill("#pool-cap", "30000")
            page.click("#pool-calc")
            page.wait_for_timeout(150)
            pool_text = page.locator("#pool-result").inner_text()
            assert "5600.00" in pool_text, f"统筹支付断言失败：{pool_text}"
            print("✓ 统筹报销计算器：基金支付 ¥5600.00")

            # 大病保险断言：(30000−15000)×0.6 = 9000.00
            page.fill("#ill-out", "30000")
            page.fill("#ill-deductible", "15000")
            page.fill("#ill-rate", "0.6")
            page.fill("#ill-cap", "")
            page.click("#ill-calc")
            page.wait_for_timeout(150)
            ill_text = page.locator("#ill-result").inner_text()
            assert "9000.00" in ill_text, f"大病支付断言失败：{ill_text}"
            print("✓ 大病保险计算器：支付 ¥9000.00")

            page.screenshot(path=str(CALC_SHOT), full_page=False)
            desktop.close()

            # ---- 移动端 390x844 ----
            mobile = browser.new_context(
                viewport={"width": 390, "height": 844},
                device_scale_factor=1,
                is_mobile=True,
                has_touch=True,
            )
            mpage = mobile.new_page()
            mpage.goto(url, wait_until="networkidle")
            assert mpage.locator("#entries .card").count() >= 25, "移动端条目渲染不足"
            mpage.screenshot(path=str(MOBILE_SHOT), full_page=False)
            print("✓ 移动端 390x844 截图完成")
            mobile.close()

            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        print("临时静态服务已关闭")

    for shot in (DESKTOP_SHOT, MOBILE_SHOT, CALC_SHOT):
        assert shot.exists() and shot.stat().st_size > 1000, f"{shot.name} 缺失或文件过小"
        print(f"✓ {shot.relative_to(ROOT)}（{shot.stat().st_size} bytes）")

    print("全部浏览器交互断言通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
