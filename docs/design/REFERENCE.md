# 参考与实测

用户指定 https://lruihao.cn/ 作为视觉与布局参考。实际访问页面并读取其公开仓库 https://github.com/Lruihao/hugo-blog 的配置和自定义样式后确认：

- 首页为完整个人首屏、低饱和渐变、真实发文热力图；1440px 视口下内容区宽 1124px，首屏主体高 944px。
- 首页文章采用 FixIt 原生双栏，1440px 视口下单卡宽 554px。
- 文章列表为原生的最近更新区及年份分组列表。
- 标志、书法字、头像、口号与插画不属于本站素材。

页脚访问统计样式参考 https://huxinme.top/ 的 FixIt 原生页脚结构（`.footer-bottom` 下左侧版权、右侧总访客数 / 总访问量 + `由 Hugo 与 FixIt 驱动`），DOM 标识为 `visitor_site_uv`、`visitor_site_pv`。

统计后端采用自有 Cloudflare Worker + D1 同源路由 `https://blog.panghuli.cn/api/visitor-stats`（替代不稳定的公共第三方脚本）。本地预览不请求线上接口，集成测试使用模拟 JSON 响应。
