# 统一任务入口。环境：Python 3.12、Node 22，无第三方运行时依赖。
PYTHON ?= python3
NODE ?= node
PORT ?= 8173

.PHONY: all build test node-test js-check validate capture demo clean

all: build

## build: 生成离线静态站到 dist/
build:
	$(PYTHON) tools/build.py

## node-test: 计算器核心公式断言（Node 原生）
node-test:
	$(NODE) tests/test_calculator.cjs

## js-check: 前端脚本语法检查
js-check:
	$(NODE) --check web/calc.js
	$(NODE) --check web/app.js

## validate: 内容/来源/产物全量校验（内部会先重新构建并跑 node-test）
validate:
	$(PYTHON) tools/validate.py

## test: 统一测试入口（构建 + Node 测试 + JS 语法 + 全量校验）
test: node-test js-check validate

## capture: 启动本地服务并用 Playwright 做交互自测与双端截图
capture:
	$(PYTHON) scripts/capture_site.py

## demo: 一键复现（构建、校验、起服务、curl 自测、交互冒烟、关服务）
demo:
	bash scripts/demo.sh

## clean: 清理构建产物
clean:
	rm -rf dist
