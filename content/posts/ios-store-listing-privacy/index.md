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

App Store 上的介绍不是开发完成后的装饰。读者靠它决定是否下载，审核员也需要用它理解应用。资料和实际功能不一致，即使程序不崩溃，也可能带来审核与用户信任问题。

这一篇按“用户会看到什么、Apple 需要知道什么、审核员怎么操作”来整理材料。

<!--more-->

## 先列一份资料清单

| 材料 | 给谁看 | 怎样准备 |
|---|---|---|
| 名称、副标题、介绍、关键词 | 商店用户 | 说明功能与使用条件，不堆无法验证的宣传词 |
| 图标与截图 | 商店用户 | 与实际应用一致，使用虚构示例数据 |
| 支持网址、隐私政策 | 用户与审核员 | 公开可访问，内容对应真实实现 |
| 年龄分级、内容与版权信息 | Apple 与用户 | 按实际内容回答 |
| 联系人、演示登录与操作说明 | 审核团队 | 有效、可复现，与公开文案分开保存 |

不要把“官网首页”直接当成所有链接的替代品。支持页应告诉用户如何反馈问题，隐私政策应解释实际数据处理；审核密码也不应该出现在公开介绍中。

## 截图先确认语言和设备

中文和英文属于不同的商店本地化。你需要选择相应语言，填写对应文案，并上传那种语言的图片；系统不会因为截图写了中文，就自动替你把它放进中文槽位。

再核对设备类别、像素尺寸与方向。iPhone 和 iPad 截图、App 预览视频、用于自定义产品页的宣传素材并不是同一类上传入口。不要只看“可以拖文件”就直接上传。

在[截图规格页](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/)核对当前要求，使用目标模拟器或真机截取实际界面。合规的宣传排版可以解释功能，但不能用不存在的功能或虚构界面误导用户。上传入口与限制见[截图上传说明](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots/)。

对口袋清单，截图顺序可以是添加事项、查看未完成、管理已完成，而不是连续放三张登录页。截图上别留下个人姓名、真实客户内容或测试密码。

## 四种“隐私”要分开理解

**隐私政策**是给用户看的说明；**商店隐私标签**是后台填写的数据收集和使用声明；**系统权限说明**是在访问相机等资源时告诉用户原因；**隐私清单（Privacy Manifest）**是工程和部分依赖需要提供的机器可读声明。

它们服务不同环节，填完其中一项不会自动完成另外三项。没有广告，也不自动等于“不收集数据”。你还需要看登录、分析、崩溃报告、服务器日志和第三方 SDK。

先画出实际数据流：

```text
用户输入 → 手机本地保存
         → 是否上传服务器？
         → 是否交给第三方？
         → 保存多久、怎样删除？
```

只在设备上处理的数据与离开设备的数据，Apple 有不同口径。填写前逐项对照 [App Privacy Details](https://developer.apple.com/app-store/app-privacy-details/)，而不是照抄另一个应用的“不收集”。

## 示例也可能涉及隐私清单

第 02 篇用 `@AppStorage` 学习保存一个数值。准备分发时，还要核对它背后的 UserDefaults 等 API 是否涉及“必须说明使用理由的 API”，并选择与实际用途对应的官方理由。

依赖已提供清单，不代表应用自己的使用也自动被覆盖。不要为了通过校验随便填理由代码，按[隐私清单文档](https://developer.apple.com/documentation/bundleresources/adding-a-privacy-manifest-to-your-app-or-third-party-sdk)和实际调用核查。

同样，使用登录、定位或相机时，应先明确是否真的必要，再处理对应政策和权限。若应用支持创建账号，还需按[审核指南的账号删除要求](https://developer.apple.com/app-store/review/guidelines/#data-collection-and-storage)提供应用内发起删除的能力；退出登录和删除应用不等于删除服务端账号。教学计数片段并不是完整的待审核工程。

## 审核员要能看到完整功能

本地清单不需要为了审核新增账号。若产品本身要求登录，就准备有效的演示账号或符合 Apple 要求的功能完整演示模式，说明进入路径、必要配置和测试数据。

演示后台要在审核期间保持可达，不能只在开发者电脑开机时可用，也不能要求审核员访问你的 `localhost`。将演示环境与生产数据隔离；不要交出生产管理员密码。参考[完整审核所需信息](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)。

## 做一次“陌生人检查”

退出自己的管理登录，打开支持与隐私链接；换干净环境走一遍演示路径；分别查看中英文资料和各设备截图。检查是不是还有占位文案、失效链接、无权访问页面或未说明的服务器条件。

做完后，应有一份可重用的资料目录，而不是只有浏览器里填过一次的表单。把公开文案与虚构截图纳入版本管理，私密审核信息单独保存。下一篇再决定如何收费与收款。

---

[上一篇：05｜上传与 TestFlight：把测试版交给别人安装](/posts/ios-testflight-upload/) · [下一篇：07｜收费之前：买断、内购、协议、税务和小型企业计划](/posts/ios-pricing-tax-agreements/)
