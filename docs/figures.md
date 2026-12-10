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
| `palette.illus_*` | 见 `style.json` | 拟物插图（如身份证、工牌这类日常类比图）专用的配色：`illus_ink` 线条和文字、`illus_note` 次要文字、`illus_rule` 卡片上的示意横线、`illus_photo` 照片底色、`illus_blue` / `illus_mint` / `illus_orange` 三种卡片色、`illus_canvas` 画布；流程图仍用上面的基础色 |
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
- 一张图只讲一件事。线性流程从左往右排，四步以内排成一行；更长的流程折成几行，每个框写明所在的行和列；可选或回退的支路放在主路旁边，不放在下面；一般两行，最多三行。
- 图高不超过宽的 0.75 倍；按显示宽度算，最小的字不小于 12 像素。superagent 的 `blog-figure` 出图和检查时拦下不合格的图。
- 导出：优先 SVG，`viewBox` 宽 `export.width`；必须用位图时导出 PNG，宽不小于 1600 像素，推荐 2000 像素。

## 画图工具

配图用 superagent 的 `blog-figure` 画，按图的种类选工具：

| 图 | 工具 |
|---|---|
| 步骤流程、链条、映射关系（框和箭头） | `blog-figure render <规格.json> <图.svg>`，从 JSON 规格画 |
| 时序图（谁按什么顺序给谁发什么）、类图（类型和它们的关系）、状态图（状态和状态之间的转换） | `blog-figure plantuml <源文件.puml> <图.svg>`，用 PlantUML 画 |

PlantUML 源文件只写一张图，加一行注释写替代文字：

```plantuml
@startuml
' alt: 开发者归档上传构建，苹果处理完成后把 TestFlight 邀请发给测试者。
hide footbox
participant "开发者" as D
participant "App Store Connect" as A
participant "测试者" as T
D -> A: 上传构建
A --> D: 处理完成通知
A -> T: 发送 TestFlight 邀请
@enduml
```

- 不写 `skinparam`、`<style>`、`!theme`、`!include` 和颜色。`blog-figure` 按 `style.json` 生成主题，插在 `@startuml` 之后：标题、说明、连线标签的字号和其他图相同，框是白底深灰边，画布是浅灰圆角卡片，字体换成博客的字体栈。
- SVG 的显示宽度是 `viewBox` 宽乘以 `export.display_width / export.width`，字按显示宽度和其他图一样大；`viewBox` 宽不超过 `export.width`，即显示不超过 700 像素。
- 时序图控制在四个参与者、六条消息左右，再长就太高，拆成两张；状态图和类图可以写 `left to right direction` 横排。
- PlantUML 用自带的 Smetana 排版，不需要 Graphviz；用 MIT 许可的版本（`plantuml-mit-<版本>.jar`），以 `SANDBOX` 安全配置运行，不读文件和网址。
- 源文件存在 SVG 的 `<metadata>` 里，`blog-figure spec <图.svg>` 取回，改了重画。
- PlantUML 识别出的图不是时序图、类图或状态图（例如活动图、组件图）、比 `export.width` 宽、高度或字号超标、用了色板以外的颜色时，`blog-figure` 拒绝出图；活动图和流程改用 `blog-figure render` 画。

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
