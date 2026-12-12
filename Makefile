SHELL := /usr/bin/env bash -o pipefail -o errexit
export PATH := $(CURDIR)/node_modules/.bin:$(PATH)
.DEFAULT_GOAL := help

help: ## 列出常用命令
	@awk -F ':.*?## ' 'NF==2 {printf "   %-16s%s\n", $$1, $$2}' $(MAKEFILE_LIST)

install-hooks: ## 启用仓库内 Git hooks（搭建流程变更提醒）
	git config core.hooksPath .githooks

install-sass: ## 安装直接运行 Hugo 所需的系统 Dart Sass
	npm install --global sass-embedded@1.108.2

serve: ## 启动 FixIt 主站开发服务器
	npm run dev

build: ## 构建 FixIt 主站
	npm run build

fixit: ## 启动 FixIt 子域名开发服务器
	npm run dev -- --port 1314

build-fixit: ## 构建 FixIt 子域名
	npm run build -- --baseURL https://fixit.blog.panghuli.cn/

check: ## 检查脚本、更新提醒和站点配置
	shellcheck --severity=warning *.sh
	python3 -m unittest discover -s tests -v
	python3 scripts/check_post_images.py
	python3 scripts/check_cjk_punctuation.py content
	node --check scripts/check-hugo-release.cjs
	node --test tests/hugo-release.test.cjs

test: ## 构建并验证浏览器交互
	npm test

clean: ## 清理构建文件
	rm -rf public

.PHONY: help install-hooks install-sass serve build fixit build-fixit check test clean
