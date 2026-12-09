# 博客

使用 [Hugo](https://gohugo.io/) 和 [FixIt](https://github.com/hugo-fixit/FixIt) 构建的中文技术博客。

- 主站：<https://blog.panghuli.cn/>
- Hugo：0.170.1
- FixIt：v1.0.0-rc.5（官方当前最新发布版本，版本名称仍带候选标记）
- Dart Sass：通过项目依赖 `sass-embedded` 1.108.2 提供，不需要全局安装。

## 本地开发

准备 Node.js 22 或更高版本、Go 和 Hugo 0.170.1：

```bash
npm ci
npm run dev
npm run dev -- -D  # 包含草稿
```

打开终端输出的本地地址，默认是 <http://localhost:1313/>。

```bash
npm run build          # 构建到 public/，清理旧主题遗留的输出
make check             # 脚本、配置和草稿构建检查，需要 Python 3 和 ShellCheck
npx playwright install chromium
npm test               # 完整构建及浏览器检查
```

安装依赖时会为原生 Dart Sass 生成 `node_modules/.bin/dart-sass` 别名，Hugo 直接使用其嵌入式协议。使用 npm 或 Makefile 入口时，会自动找到该编译器。

使用 npm 或 Makefile 开发入口时，会自动使用项目内的 Dart Sass。若要直接使用 Hugo 命令，可全局安装 Sass 官方 npm 发行包：

```bash
make install-sass  # 执行 npm install --global sass-embedded@1.108.2
hugo server -D
```

该安装是可选的全局安装，不会修改项目锁定的 `sass-embedded` 版本。全局安装与项目内依赖均使用 `sass-embedded` 1.108.2。

开发环境仅忽略 FixIt 关于开发模式的预期提示 `warning-dev-env`；其他警告和构建错误仍会报出。`make check` 包含启用草稿并遇到警告即失败的构建检查。

浏览器检查覆盖首页、发文热力图、搜索、深浅色切换和偏好保存、文章公式、归档分页、分类、标签、关于页、手机导航及访问统计集成。截图输出到系统临时目录下的 `blog-fixit-validation/`。

## 内容和配置

- `content/posts/`：文章；文章路径和 slug 保持原有规则。
- `config/_default/`：FixIt 主站配置，使用新版的 snake_case 参数。
- `make build-fixit`：使用主站配置构建可选子域名，通过 `--baseURL` 覆盖地址。
- `archetypes/default.md`：新文章模板。
- `layouts/shortcodes/gist.html`：保留的自定义短代码。
- `layouts/robots.txt`：覆盖 FixIt 的同名模板，允许抓取 CSS、JS 和图片，`Sitemap` 单独成行。
- `layouts/_partials/base/head/index.html`：覆盖 FixIt 的 head 模板，补列表页描述、文章 BlogPosting 和 BreadcrumbList 结构化数据，归档页只保留一条 canonical；改动清单写在文件开头，升级 FixIt 时和上游同名文件比对合并。
- `layouts/_markup/render-image.html`：单独成段的图片渲染为居中的 `<figure>`，标题作图注，缺替代文字时构建失败。
- `assets/figures/style.json`：文章配图的配色、字体和导出尺寸，规范与检查规则见 `docs/figures.md`。

```bash
hugo new content posts/post-name/index.md
```

每篇文章（包括草稿）都填写非空的 `categories` 和 `tags`，使用 YAML 数组：

```yaml
categories: [云原生]
tags: [kubernetes, helm, helm-chart]
```

中文正文使用全角标点。`make check` 运行 `scripts/check_cjk_punctuation.py`，紧挨汉字的半角 `"`、`(`、`)`、`,`、`:`、`;`、`!`、`?` 会报错并给出文件和行列；代码、front matter、URL、链接目标、HTML 注释和标签、Hugo 短代码不检查。中文弯引号由 `assets/scss/custom.scss` 的 `CJK Quotes` 字体只对 U+2018/2019/201C/201D 换用本机中文字体，显示为全宽。

`categories` 选择一个主要主题：以太坊、区块链、密码学、Go、JavaScript、Rust、云原生、系统运维、网络、开发工具、软件工程、人工智能、家庭服务、算法、旅行或随笔。`tags` 标记文章涉及的工具、协议和具体技术点，英文统一使用小写，多个单词用连字符连接；统一使用 `go`、`kubernetes`、`zk-rollup`、`openzeppelin` 等写法，避免同义标签分散。系列文章继续使用 `series` 组织。

旧 Bootstrap、Next 主题配置和专用模板已移除。评论服务未配置；需要启用时填写 FixIt 对应的服务参数。

## 部署

- GitHub Pages：`.github/workflows/hugo.yml`。
- PR 检查：`.github/workflows/check.yml`，运行脚本检查、完整构建和浏览器测试。

推送到 `main` 的站点构建输入变更会触发 GitHub Pages 发布。本地构建与测试不会发布。

## Hugo 更新提醒

`.github/workflows/check-hugo-release.yml` 每周一北京时间 09:17 查询 Hugo 官方最新稳定版，也支持在 Actions 页面手动运行。定时任务需合入仓库默认分支后才会生效。

以 `.hugo-version` 为当前版本，构建工作流和版本提醒共用这份文件；发现更高版本时创建中文 Issue，包含发布说明和需要同步更新的文件。已存在该版本的提醒时不重复创建，包括已经关闭的 Issue。候选版、测试版和草稿发布不触发提醒。

工作流使用内置 `GITHUB_TOKEN` 的 `contents: read` 和 `issues: write` 权限，不需要额外密钥。它只创建更新提醒，不自动改版本或部署。GitHub 的定时调度可能延迟。

## 访问统计

首页和内页显示本页、今日、累计的浏览量与访客数，使用不蒜子公开服务。配置位于 `params.visitor_statistics`，通过 FixIt 的自定义区域加载。

只在生产构建且访问域名与 `baseURL` 一致时请求计数；本地开发和预览不计入，未收到数据时显示 `—`。统计依服务方口径累积，接入前的历史访问量不会自动补回。主站与子域名分别统计。

浏览器测试使用模拟服务数据验证六项指标，不向真实统计服务提交测试流量。
