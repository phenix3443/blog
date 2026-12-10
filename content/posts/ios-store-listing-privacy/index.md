---
title: "iOS 从零到上架 06｜准备商店资料：截图、多语言、隐私与审核账号"
description: "逐项准备 App Store 名称、介绍、截图、隐私政策和演示环境，区分本地化、隐私标签、系统权限与隐私清单。"
slug: ios-store-listing-privacy
date: 2026-12-06T12:06:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "app-store-connect", "privacy", "localization"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

上架前，先准备好 App Store 上的介绍。读者靠它决定是否下载，审核员也需要用它理解应用。资料和实际功能不一致，即使程序不崩溃，也可能带来审核与用户信任问题。

这一篇按“用户会看到什么、Apple 需要知道什么、审核员怎么操作”来整理材料。

<!--more-->

## 先列一份资料清单

正式填写前，先按查看对象把要交的材料列齐。

| 材料 | 给谁看 | 怎样准备 |
|---|---|---|
| 名称、副标题、介绍、关键词 | 商店用户 | 说明功能与使用条件，不堆无法验证的宣传词 |
| 图标与截图 | 商店用户 | 与实际应用一致，使用虚构示例数据 |
| 支持网址、隐私政策 | 用户与审核员 | 公开可访问，内容对应真实实现 |
| 年龄分级、内容与版权信息 | Apple 与用户 | 按实际内容回答 |
| 联系人、演示登录与操作说明 | 审核团队 | 有效、可复现，与公开文案分开保存 |

不要把“官网首页”直接当成所有链接的替代品。支持页应告诉用户如何反馈问题，隐私政策应解释实际数据处理；审核密码也不应该出现在公开介绍中。

## 截图先确认语言和设备

列完清单，准备截图时先区分中英文的商店本地化。你需要选择相应语言，填写对应文案，并上传那种语言的图片。

再核对设备类别、像素尺寸与方向。iPhone 和 iPad 截图、App 预览视频、用于自定义产品页的宣传素材并不是同一类上传入口。不要只看“可以拖文件”就直接上传。

在[截图规格页](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/)核对当前要求，使用目标模拟器或真机截取实际界面。合规的宣传排版可以解释功能，但不能用不存在的功能或虚构界面误导用户。上传入口与限制见[截图上传说明](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots/)。

对口袋清单，截图顺序可以是添加事项、查看未完成、管理已完成。截图上别留下个人姓名、真实客户内容或测试密码。

## 四种“隐私”要分开理解

准备好截图，再整理隐私材料：**隐私政策**给用户看；**商店隐私标签**在后台声明数据收集与使用；**系统权限说明**告诉用户访问相机等资源的原因；**隐私清单（Privacy Manifest）**是工程和部分第三方依赖库附带、供系统读取的隐私说明文件。

它们服务不同环节，需要分别准备。核对数据收集时，除广告外，还要查登录、使用统计分析、崩溃报告、服务器日志和接入的第三方组件（SDK）。

先画出实际数据流：

```text
用户输入 → 手机本地保存
         → 是否上传服务器？
         → 是否交给第三方？
         → 保存多久、怎样删除？
```

只在设备上处理的数据与离开设备的数据，Apple 有不同口径。填写前逐项对照 [App Privacy Details](https://developer.apple.com/app-store/app-privacy-details/)，而不是照抄另一个应用的“不收集”。

## 示例也可能涉及隐私清单

核对完数据收集，再看隐私清单：第 02 篇用 `@AppStorage` 保存过一个数值。准备分发时，核对它调用的 UserDefaults 等系统接口（API）；若属要求申报的接口，在隐私清单里按实际用途选官方理由代码。

依赖库自带清单之外，应用自身的接口调用仍要核查。不要为了通过校验随便填理由代码，按[隐私清单文档](https://developer.apple.com/documentation/bundleresources/adding-a-privacy-manifest-to-your-app-or-third-party-sdk)和实际调用核查。

同样，使用登录、定位或相机时，应先明确是否真的必要，再处理对应政策和权限。若应用支持创建账号，还需按[审核指南的账号删除要求](https://developer.apple.com/app-store/review/guidelines/#data-collection-and-storage)提供应用内发起删除的能力；退出登录和删除应用不等于删除服务端账号。教学计数片段并不是完整的待审核工程。

## 审核员要能看到完整功能

核对完隐私材料，接着准备审核访问信息：纯本地清单直接送审即可。若产品本身要求登录，就准备有效的演示账号或符合 Apple 要求的功能完整演示模式，说明进入路径、必要配置和测试数据。

演示后台要在审核期间保持可达，不能只在开发者电脑开机时可用，也不能要求审核员访问你的 `localhost`。将演示环境与生产数据隔离；不要交出生产管理员密码。参考[完整审核所需信息](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)。

## 做一次“陌生人检查”

准备好演示信息后，退出管理登录，打开支持与隐私链接；换干净环境测试演示路径；分别查看中英文资料和各设备截图。检查是不是还有占位文案、失效链接、无权访问页面或未说明的服务器条件。

把公开文案与虚构截图纳入版本管理，私密审核信息单独保存。下一篇再决定如何收费与收款。

---

[上一篇：05｜上传与 TestFlight：把测试版交给别人安装](/posts/ios-testflight-upload/) · [下一篇：07｜收费之前：买断、内购、协议、税务和小型企业计划](/posts/ios-pricing-tax-agreements/)
