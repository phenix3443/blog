<!-- studio-header:start -->
<div align="center">

<a href="https://github.com/panghuli-studio"><img src="https://avatars.githubusercontent.com/u/314172019?v=4" alt="博客" width="88" height="88"></a>

# 博客

**blog.panghuli.cn 的源码。中文技术博客，用 Hugo 和 FixIt 主题构建，推送到 main 后自动发布。**

<a href="https://blog.panghuli.cn/">博客首页</a> · <a href="#quick-start">快速开始</a> · <a href="#usage">写文章</a> · <a href="#development">开发</a> · <a href="#documentation">文档</a> · <a href="https://github.com/panghuli-studio/blog/issues">问题反馈</a>

<a href="https://github.com/panghuli-studio/blog/actions/workflows/check.yml"><img src="https://github.com/panghuli-studio/blog/actions/workflows/check.yml/badge.svg" alt="Check site"></a>
<a href="https://github.com/panghuli-studio/blog/actions/workflows/hugo.yml"><img src="https://github.com/panghuli-studio/blog/actions/workflows/hugo.yml/badge.svg" alt="Deploy Hugo site to Pages"></a>

</div>
<!-- studio-header:end -->

<a id="overview"></a>

## 项目介绍

<https://blog.panghuli.cn/> 的源码。中文技术博客，用 [Hugo](https://gohugo.io/) 和 [FixIt](https://github.com/hugo-fixit/FixIt) 主题构建，推送到 `main` 后自动发布。

<a id="quick-start"></a>

## 快速开始

需要：

- Hugo：0.170.1（以 `.hugo-version` 为准）
- Go：1.20 或更高，Hugo 通过它拉取 FixIt 主题，主题版本由 `go.mod` 固定
- Node.js：22 或更高，用来安装项目内的 Dart Sass 和 Playwright
- Python 3 和 ShellCheck：`make check` 用

仓库没有子模块，直接克隆：

```bash
git clone https://github.com/panghuli-studio/blog.git
cd blog
npm ci        # 同时生成项目内的 Dart Sass，不需要全局安装 Sass
npm run dev   # 打开 http://localhost:1313/
npm run dev -- -D   # 连草稿一起预览
```

`make` 列出全部常用命令。直接运行 `hugo` 而不经过 npm 或 Makefile 时，先 `make install-sass` 全局安装同版本的 Dart Sass。

<a id="usage"></a>

## 写文章

```bash
hugo new content posts/<slug>/index.md
```

每篇文章是 `content/posts/<slug>/` 下的一个目录（页面包），正文和配图放在一起。模板在 `archetypes/default.md`，新文章默认是草稿，发布前把 `draft` 改成 `false`。

需要留意的 front matter 字段：

| 字段 | 写法 |
| --- | --- |
| `description` | 一两句话概括全文，用作搜索结果和分享卡片的摘要；留空时取 `<!--more-->` 之前的正文 |
| `slug` | 文章地址，发布后不再改 |
| `categories` | 必填，只选一个：以太坊、区块链、密码学、Go、JavaScript、Rust、云原生、系统运维、网络、开发工具、软件工程、人工智能、家庭服务、算法、旅行、随笔 |
| `tags` | 必填，写涉及的工具和技术点；英文小写，多个单词用连字符，如 `kubernetes`、`zk-rollup` |
| `series` | 系列文章填同一个系列名，如 `[如何一步步搭建家庭网络服务]` |
| `math` | 用到公式时设为 `true` |

写作约定：

- 中文正文用全角标点，紧挨汉字的半角 `,`、`:`、`(` 等会被 `make check` 拦下。
- 加粗的首尾紧挨全角标点又贴着汉字时不生效，例如 `**描述文件（Provisioning Profile）**把` 会原样显示星号。把括注移到加粗外面写成 `**描述文件**（Provisioning Profile）把`；构建结果里出现字面 `**` 会被 `make check` 拦下。
- 段首缩进两字由样式统一处理，正文里不要手动加空格。
- 配图放在文章目录里，替代文字必填且用中文；单独成段的图自动居中显示，点开后可缩放，引号里的标题作为图注。配色、尺寸和检查规则见 [docs/figures.md](docs/figures.md)，样式数值在 `assets/figures/style.json`。

<a id="development"></a>

## 开发

### 检查

提交前两条都要通过，PR 上的 CI 跑的是同样的命令：

| 命令 | 检查内容 |
| --- | --- |
| `make check` | Shell 脚本和 Hugo 版本提醒脚本；开启草稿构建且不允许警告；Hugo 版本各处一致；配图位置、替代文字、配色和宽度；中文标点；页面里没有未渲染的 `**`；SEO（robots.txt、站点地图、canonical、结构化数据、列表页描述、标题不重复、站内链接都能打开、图标大小） |
| `npm test` | 完整构建后用浏览器检查首页、搜索、深浅色切换、归档、分类、标签、关于页、公式、配图及手机上点开缩放、手机导航和访问统计 |

第一次跑 `npm test` 前先执行 `npx playwright install chromium`。

### 发布

- 推送到 `main` 且改动涉及站点内容、模板、配置或依赖时，`.github/workflows/hugo.yml` 构建站点并发布到 GitHub Pages。也可以在 Actions 页面手动运行。
- 域名 `blog.panghuli.cn` 的 DNS 和 HTTPS 由 Cloudflare 提供，回源到 GitHub Pages。
- 发布失败先看 Actions 里的 `Deploy Hugo site to Pages`；构建成功但站点打不开，查 Cloudflare 的 DNS 记录和仓库 Pages 设置里的自定义域名。
- `.github/workflows/check-hugo-release.yml` 每周检查 Hugo 新版本，有新版时开 Issue 提醒，不自动升级。

### 目录

| 路径 | 内容 |
| --- | --- |
| `content/posts/` | 文章 |
| `config/_default/` | 站点和 FixIt 主题配置（参数用 snake_case） |
| `layouts/` | 覆盖主题的模板：页头 SEO 信息、`robots.txt`、图片渲染、短代码 |
| `assets/scss/custom.scss` | 自定义样式 |
| `assets/figures/style.json` | 文章配图样式 |
| `archetypes/` | 新文章模板 |
| `scripts/` | 检查脚本 |
| `tests/` | `make check` 和 `npm test` 的测试 |
| `.github/workflows/` | PR 检查、发布、Hugo 版本提醒 |

<a id="documentation"></a>

## 文档

| 文档 | 内容 |
| --- | --- |
| [docs/figures.md](docs/figures.md) | 文章配图的样式、放置和检查规则 |
| [docs/ci.md](docs/ci.md) | CI 运行规则 |
| [DESIGN.md](DESIGN.md) | 站点视觉设计 |
| [docs/design/](docs/design/) | 视觉改版的需求与评审 |

<a id="license"></a>

## 许可

文章内容以 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 发布，文章页底部有标注。仓库里的代码没有单独的许可文件。

<a id="support"></a>

## 支持

<!-- studio-support:start -->
<div align="center">

<a href="https://github.com/sponsors/panghuli-studio"><img src="https://img.shields.io/badge/GitHub-Sponsors-30363d?style=for-the-badge&amp;logo=githubsponsors&amp;logoColor=EA4AAA" alt="GitHub Sponsors" height="28"></a>
<a href="https://paypal.me/phenix3443"><img src="https://img.shields.io/badge/PayPal-00457C?style=for-the-badge&amp;logo=paypal&amp;logoColor=white" alt="PayPal" height="28"></a>
<a href="https://panghuli-studio.github.io/.github/sponsor/?open=wechat"><img src="https://img.shields.io/badge/WeChat-07C160?style=for-the-badge&amp;logo=wechat&amp;logoColor=white" alt="WeChat Pay" height="28"></a>
<a href="https://panghuli-studio.github.io/.github/sponsor/?open=alipay"><img src="https://img.shields.io/badge/Alipay-1677FF?style=for-the-badge&amp;logo=alipay&amp;logoColor=white" alt="Alipay" height="28"></a>

</div>
<!-- studio-support:end -->
