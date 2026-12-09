# 文章配图规范

所有文章配图共用一套样式，数值只在 `assets/figures/style.json` 定义一次。手绘图、程序生成的图（例如 superagent 的配图渲染器）都从这个文件取值，本文说明每个键的含义和使用规则。改样式只改 `style.json`，再同步本文。

## style.json 的键

下列键名是对外约定，渲染器按名字读取，不改名、不删除；可以新增键。

| 键 | 值 | 用途 |
|---|---|---|
| `palette.background` | `#f5f5f5` | 画布背景，浅灰 |
| `palette.box` | `#ffffff` | 普通步骤框填充 |
| `palette.line` | `#4f5d75` | 连线、箭头、框线 |
| `palette.text` | `#2d3142` | 标题和正文文字 |
| `palette.muted` | `#7a8399` | 次要说明、连线标签、图例文字 |
| `palette.accent` | `#eb6c36` | 唯一强调色（橙），只标一条主路径或一个关键节点 |
| `font.family` | 中文无衬线字体栈 | 所有文字 |
| `font.title_size` | `23` | 框内标题字号，显示为 16 像素 |
| `font.body_size` | `20` | 框内说明字号，显示为 14 像素 |
| `stroke.width` | `2` | 普通线宽 |
| `radius` | `10` | 矩形框圆角 |
| `export.width` | `1000` | SVG `viewBox` 宽度；导出 PNG 时乘以 `export.png_scale` |
| `export.display_width` | `700` | SVG 的 `width` 属性，即图在正文中显示的最大宽度（CSS 像素）；字号按 `700 / 1000` 换算成显示像素 |

扩展键：

| 键 | 值 | 用途 |
|---|---|---|
| `version` | `1` | 文件格式版本，键名有不兼容变动时加一 |
| `palette.accent_fill` | `#f3e9e5` | 强调节点的浅橙填充，与 `accent` 描边配合 |
| `palette.terminal_fill` | `#e4e5e8` | 起止节点（胶囊形）填充 |
| `palette.divider` | `#e1e1e3` | 图例上方的分隔线 |
| `font.mono_family` | 等宽字体栈 | 代码、命令、字段名 |
| `font.label_size` | `18` | 连线标签、图例文字，显示为 12.6 像素 |
| `font.title_weight` / `font.body_weight` | `600` / `400` | 标题和说明的字重 |
| `stroke.accent_width` | `2.5` | 强调路径线宽 |
| `stroke.arrow_size` | `10` | 箭头长度 |
| `legend.position` | `bottom` | 图例放在底部，左对齐，上方一条 `divider` 分隔线 |
| `legend.title` | `图例` | 图例标题 |
| `legend.min_items` / `legend.max_items` | `2` / `5` | 图里用到至少 2 种形状或线型才加图例，最多 5 项 |
| `export.png_scale` | `2` | PNG 导出倍率，宽 `1000 × 2 = 2000` 像素 |
| `export.padding` | `24` | 画布四周留白，显示约 17 像素 |

字号、线宽、圆角都以 `export.width` 为基准的 SVG 用户单位计；图按 `export.display_width` 显示，栏宽不够时等比缩小。

## 字号与留白

不论用什么工具画，图里的字都要和正文协调。正文是 16 像素，按图在桌面端的显示宽度 700 像素算：

| 文字 | 显示字号 |
|---|---|
| 框内标题 | 与正文同大或略小，15 到 16 像素 |
| 框内说明 | 13 到 14 像素 |
| 连线标签、图例 | 12 到 13 像素，不小于 12 像素 |

- 显示宽度 700 像素：1280 像素宽的屏幕上正文栏约 692 像素，图基本占满一栏、不缩小；更宽的屏幕上图保持 700 像素居中，不放大。参照 GitLab 文档、Cloudflare 博客、Vercel 博客的配图，显示宽度在 684 到 716 像素之间（1440 像素宽窗口实测）。
- 图要紧凑：画布四周留白约 16 像素，不在画布外再套底色卡片或宽边框；框内上下各留约一行说明文字的空白，行与行之间约 40 像素。底色只用 `background` 这种很浅的灰，和正文背景区分开即可。
- 图高按 700 像素宽显示时最好不超过 450 像素，在 1080 像素高的屏幕上占不到一半，读者看图时还能看到上下文。

## 画图规则

- 背景用 `background`，框用 `box`，文字用 `text` 和 `muted`，线用 `line`。SVG 的 `fill` 和 `stroke` 只用 `palette` 里的颜色；`none`、`transparent`、`currentColor` 和 `url(#…)` 渐变引用不受限制。
- 强调色只有 `accent` 一种，一张图里只标一条主路径或一个关键节点；需要第二种强调时说明图太复杂，拆成两张。
- 图里文字用中文，术语和代码保留原文。
- 一张图只讲一件事。线性流程从左往右排，一行最多三个框，放不下就折到第二行；可选或回退的支路放在主路旁边，不放在下面；一般两行，最多三行。只有三四步、没有支路的直链用编号列表，不画图。
- 图高不超过宽的 0.75 倍；按显示宽度算，最小的字不小于 12 像素。superagent 的 `blog-figure` 出图和检查时拦下不合格的图。
- 导出：优先 SVG，`viewBox` 宽 `export.width`；必须用位图时导出 PNG，宽不小于 1600 像素，推荐 2000 像素。

## 放置与引用

- 图片放在文章的页面包里（`content/posts/<文章>/index.md` 所在目录或其子目录），不引用外部图片地址，不放 `static/`。
- 界面截图放在页面包的 `screenshots/` 子目录，不受配色和宽度规则限制，但同样要求替代文字。
- Markdown 写法：

  ```markdown
  ![iOS 发布流程：开发、签名、上传、审核、上架](ios-release-flow.svg "iOS 发布流程")
  ```

  替代文字（alt）必填，用中文描述图的内容；引号里的标题可选，作为图注显示在图下方。

`layouts/_markup/render-image.html` 把每张图渲染成居中的 `<figure>`：图按自身宽度显示，不放大，宽不超过正文栏，高不超过视口高度减 10rem（超出时等比缩小）；有标题时显示图注；深色模式下图片带圆角和细边框，浅色背景的图不会贴着深色页面。

文章里单独成段的图包在 FixIt 内置的 lightgallery 链接里：点开后在查看器里放大、拖动，手机上可双指缩放，Esc 或关闭按钮退出后焦点回到原图。查看器给图垫白底，透明底的线框图也看得清。开关在 `config/_default/hugo.yaml` 的 `cascade`，只对 `/posts/` 生效；单篇文章在 front matter 写 `lightgallery: false` 可关闭。lightGallery 的焦点归还、按钮中文名和 Esc 一次关闭由 `assets/js/figure-viewer.js` 补齐。

## 检查

`make check` 运行 `scripts/check_post_images.py`：

- 图片必须在文章页面包内，禁止外链图片；
- alt 非空且包含中文；
- 页面包内 SVG 的 `fill`、`stroke` 只用 `palette` 颜色（`screenshots/` 下除外）；
- PNG、JPEG 宽度不小于 1600 像素（`screenshots/` 下除外）。

已有文章的存量问题记录在 `scripts/check_post_images.baseline`，检查只拦新增问题；修好一条就从基线删掉一条，基线里已不存在的问题也会报错。
