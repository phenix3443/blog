---
title: "这个博客是如何搭建的：Hugo、FixIt、Cloudflare Workers 与自动化测试"
description: "拆解 blog.panghuli.cn 的完整技术栈与工程实践：Hugo 与 FixIt 主题定制、Cloudflare Workers + D1 自建统计、原生中英双语、Canvas 科学星空背景与 Playwright 全站回归测试。"
slug: blog-tech-stack
date: 2026-12-12T10:30:00+08:00
hidden: false
comments: true
draft: false
categories: ["开发工具"]
tags: ["hugo", "blog", "cloudflare", "playwright", "static-site"]
---

这间博客从 2016 年一路写到现在，中间换过几次主题和部署方案。最近借着重构的机会，把静态生成、访客统计、中英双语、评论赞赏、动态背景以及自动化测试全部重新梳理了一遍。整套架构的目标很明确：**静态优先、零月租成本、不依赖脆弱的第三方脚本、改动前有自动化回归护栏**。

<!--more-->

## 整体架构概览

| 层次 | 选型与实现 | 职责 |
| --- | --- | --- |
| 静态站点生成 | Hugo `v0.170.1` + FixIt `v1.0.0-rc.5`（Hugo Modules）+ `sass-embedded` | Markdown 编译、多语言路由、目录、公式、代码高亮与标签云 |
| 静态托管与分发 | GitHub Pages + Cloudflare DNS | 零成本全球分发、HTTPS 证书与边缘路由 |
| 访客与阅读统计 | 自建 Cloudflare Workers + D1（`/api/visitor-stats`） | 同源 UV / PV 与单页阅读量统计，替代第三方不蒜子 |
| 评论与赞助 | Giscus（GitHub Discussions）+ 三卡赞赏面板 | 零后端维护评论、独立留言板与 GitHub Sponsors 支持 |
| 视觉与动效 | 自研零依赖 HTML5 Canvas（`assets/js/science-cosmos.js`） | 科学星空背景，兼顾暗色/浅色主题与低 CPU 占用 |
| 质量保障 | Python 校验脚本 + Node 单测 + Playwright E2E 测试 | 中文标点、图片规范、SEO 元数据与端到端页面回归 |

## 静态引擎与主题定制

博客基于 [Hugo](https://gohugo.io/) 构建，通过 Hugo Modules 引入 [FixIt](https://fixit.lruihao.cn/) 主题，而不是用 Git Submodule 拷贝整份主题源码。这样做的好处是主题升级只需改 `go.mod`，所有自定义逻辑都收敛在仓库的 `layouts/`、`assets/` 与 `config/_default/` 目录下，边界清晰。

在站点结构上，除了主文章区 `content/posts/`，还按 Hugo 的多栏目机制拆出了几个独立入口：

- `content/projects/`：开源与独立项目整理
- `content/life/`：代码之外的随笔与记录
- `content/uses/`：主力电脑、人体工学外设与工具链清单（单页包）
- `content/about/` 与 `content/guestbook/`：关于页与独立留言板

另外，通过 FixIt 的 `custom_partials.menu_desktop` 钩子，将全站文章数、总字数、配图数与实时访客数（UV / PV）整合进了桌面端右上角导航胶囊中，底栏保持简洁的版权与引擎声明。

## 零成本自建访客统计：Cloudflare Workers + D1

以前静态博客常用的第三方统计服务（比如不蒜子）有一个致命问题：脚本托管在外部域名，一旦对方证书异常或服务宕机，博客底部统计数字就会直接消失甚至拖慢首屏加载。

现在本站把统计完全收归自有：

1. **边缘接口**：在仓库的 `workers/visitor-stats/` 下维护一个轻量的 Cloudflare Worker，绑定到同源路径 `https://blog.panghuli.cn/api/visitor-stats`。同源请求既规避了跨域预检，也不会被多数广告拦截器误杀。
2. **持久化存储**：底层使用 Cloudflare D1（边缘 SQLite），记录全站独立访客（UV）、总浏览量（PV）与单页阅读数。
3. **成本与稳定性**：个人博客的日请求量远低于 Cloudflare Workers 与 D1 的免费额度，实际运行成本为零，且数据完全掌握在自己手里。

## 原生中英双语与翻译工作流

在调研双语方案时，我先排除了前端 JS 实时机翻插件——这类插件通常强依赖第三方翻译 API，不仅容易出现 TLS 握手失败或请求卡死，而且搜索引擎抓不到独立的英文 URL。

最终采用 **Hugo 原生多语言**：

- 中文默认挂在根路径 `/`（`zh-cn`），英文挂在 `/en/`，共用同一套模板与样式。
- 需要提供英文版本的重点长文，在同目录下放置 `index.en.md`（例如 OpenClaw、Hermes 架构剖析等文章），Hugo 会自动生成对应的中英切换入口、独立的 Sitemap Index 与 `hreflang` 标签。
- 仓库内编写了 `scripts/translate_post.py`，通过本地 CLI 辅助生成初稿，并在英文稿 Front Matter 中记录中文源文件的 SHA 摘要，方便后续增量同步更新。

## 评论系统、留言板与赞赏

- **评论系统**：接入基于 GitHub Discussions 的 [Giscus](https://giscus.app/)，所有评论沉淀在仓库的 `Announcements` 分类下，不需要自建数据库，也天然适配暗色/浅色主题切换。
- **独立留言板**：新建 `/guestbook/` 与 `/en/guestbook/` 单页，复用了 Giscus 组件，并针对短页面修正了 FixIt 评论区上边距，避免首屏留白过大。
- **赞赏面板**：在文章底部提供支付宝、微信支付与 [GitHub Sponsors](https://github.com/sponsors/panghuli-studio) 三张等高卡片，方便国内与海外读者按习惯支持。

## 科学星空背景：零依赖 HTML5 Canvas

为了让深色页面更有辨识度又不抢正文视线，我在 `assets/js/science-cosmos.js` 里写了一套纯原生 Canvas 动效，不引入 Three.js 等重型图形库：

- **星空与轨道**：随机星等闪烁光点、缓慢旋转的局部轨道弧线与漂移星座。
- **科学符号与诗词**：数学、物理、计算机、化学、生物与天文六大领域的公式符号，叠加漂移的有机分子式、DNA 双螺旋以及错落明灭的古典诗词。
- **性能与可读性控制**：低透明度渲染，跟随暗色/浅色主题自动切换配色，页面切到后台标签页时自动暂停绘制循环。

## 把博客当工程项目来测：自动化检查与 Playwright 回归

静态博客最容易在无意间引入两类问题：一是排版与 SEO 退化（坏链、缺 `description`、中文里混入英文标点、引用了外部失效图床），二是改完样式或主题升级后某个页面静默崩坏。

因此本仓库维护了两层自动化检查，每次提交 PR 都会在 CI 里全量跑一遍：

1. **静态与内容检查（`make check`）**
   - `scripts/check_cjk_punctuation.py`：检查所有中文正文是否存在紧贴汉字的英文标点。
   - `scripts/check_post_images.py`：约束文章配图必须本地化，检查图片尺寸、中文 `alt` 与 SVG 配色契约。
   - `tests/test_seo.py` 与 `tests/test_project.py`：校验 Sitemap、canonical、唯一 H1、内部链接可达性、JSON-LD 结构化数据及无警告构建。
   - `tests/hugo-release.test.cjs`：Node 单测，覆盖 Hugo 新稳定版自动检测与 Issue 提醒逻辑。
   - `.githooks/pre-commit` 与 `.claude/settings.json`（调用 `scripts/check_blog_stack_doc.py`）：改动网站搭建流程、模板、脚本或配置但未同步更新本文时，在提交前自动提醒确认是否需要更新文档（确认无需更新时可通过 `SKIP_BLOG_STACK_DOC_CHECK=1` 放行）。
2. **端到端浏览器回归（`npm test`）**
   - 完整执行 `hugo --gc --minify --cleanDestinationDir` 生产构建，再由 `tests/site.mjs` 拉起本地服务并用 Playwright 驱动真实浏览器巡检：首页、站内搜索、主题切换、归档、分类、标签云、关于页、数学公式、配图居中与点击缩放、移动端导航以及 6 项访客统计集成场景。

一套博客系统做到这一步，平时写作只需要专注 Markdown 内容本身，剩下的构建、校验、多语言链接检查与上线都交给流水线自动兜底。
