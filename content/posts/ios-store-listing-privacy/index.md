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

上架前要先准备 App Store 上的介绍。读者靠它决定是否下载，审核员也需要用它理解应用。资料和实际功能不一致，即使程序不崩溃，也可能带来审核与用户信任问题。这一篇按“用户会看到什么、Apple 需要知道什么、审核员怎么操作”来整理材料。

<!--more-->

## 先列一份资料清单

动手整理前，先按受众列出上架材料。

| 材料 | 给谁看 | 怎样准备 |
| --- | --- | --- |
| 名称、副标题、介绍、关键词 | 商店用户 | 说明功能与使用条件，不堆无法验证的宣传词 |
| 图标与截图 | 商店用户 | 与实际应用一致，使用虚构示例数据 |
| 支持网址、隐私政策 | 用户与审核员 | 公开可访问，内容对应真实实现 |
| 年龄分级、内容与版权信息 | Apple 与用户 | 按实际内容回答 |
| 联系人、演示登录与操作说明 | 审核团队 | 有效、可复现，与公开文案分开保存 |

支持页应告诉用户如何反馈问题，隐私政策应解释实际数据处理；审核密码也不应该出现在公开介绍中。

## 截图先确认语言和设备

准备清单里的截图时，先分清中英文商店本地化。你需要选择相应语言，填写对应文案，并上传那种语言的图片。再核对设备类别、像素尺寸与方向。iPhone 和 iPad 截图、App 预览视频、自定义产品页（推广页）素材各有入口，按需上传。不要只看“可以拖文件”就直接上传。按[截图规格页](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/)列出的设备，选真机或在电脑上模拟该设备运行后截图。

合规的宣传排版可以解释功能，但不能用不存在的功能或虚构界面误导用户。上传入口与限制见[截图上传说明](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots/)。对口袋清单，截图顺序可以是添加事项、查看未完成、管理已完成，而不是连续放三张登录页。截图上别留下个人姓名、真实客户内容或测试密码。

## 四种“隐私”要分开理解

截图之外，清单里的隐私分四项：**隐私政策**是给用户看的说明；**商店隐私标签**是后台填写的数据收集和使用声明；**系统权限说明**是在访问相机等资源时告诉用户原因；**隐私清单（Privacy Manifest）**是应用和部分依赖（外部组件）供系统读取的声明文件。核对数据收集时，广告只是其中一项。你还需要看登录、分析、崩溃报告、服务器日志和[第三方组件](https://developer.apple.com/documentation/xcode/adding-package-dependencies-to-your-app)。先画出实际数据流：

![数据可能流向手机、服务器或第三方，逐处核对保存期限和删除方式。](privacy-data-flow.svg)

```text
用户输入 → 手机本地保存
         → 是否上传服务器？
         → 是否交给第三方？
         → 保存多久、怎样删除？
```

Apple 的“收集”指数据传出设备后，超过处理请求所需时间仍可访问；核对是否处理完就丢弃数据。逐项核对 [App Privacy Details](https://developer.apple.com/app-store/app-privacy-details/) 的定义。

## 示例也可能涉及隐私清单

核对隐私清单时，也要看[第 02 篇的 `@AppStorage` 示例](/posts/ios-first-xcode-app/)。它用系统接口（API）UserDefaults 保存数值；分发前按[官方列表](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api)选符合实际用途和限制的理由代码（Apple 的用途编号），[填入隐私清单](https://developer.apple.com/documentation/technotes/tn3183-adding-required-reason-api-entries-to-your-privacy-manifest)。按[创建步骤](https://developer.apple.com/documentation/bundleresources/adding-a-privacy-manifest-to-your-app-or-third-party-sdk)在 Xcode 添加清单，再核对自己的代码及外部组件的清单、文档。不要为了通过校验随便填理由代码，按[隐私清单文档](https://developer.apple.com/documentation/bundleresources/adding-a-privacy-manifest-to-your-app-or-third-party-sdk)和实际调用核查。

同样，使用登录、定位或相机时，应先明确是否真的必要，再处理对应政策和权限。若应用支持创建账号，还需按[审核指南的账号删除要求](https://developer.apple.com/app-store/review/guidelines/#data-collection-and-storage)提供应用内发起删除的能力；退出登录和删除应用不等于删除服务端账号。教学计数片段只做演示，送审按完整工程核查。

## 审核员要能看到完整功能

隐私核对后，让审核员体验完整功能；仅在手机保存事项的清单应用可直接打开。产品要求登录时，准备有效演示账号或符合 Apple 要求的完整演示模式，写明进入路径、必要配置和测试数据。演示后台要在审核期间保持可达，不能只在开发者电脑开机时可用，也不能要求审核员访问你的 `localhost`。将演示环境与生产数据隔离；不要交出生产管理员密码。参考[完整审核所需信息](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)。

## 做一次“陌生人检查”

资料与演示环境备齐后，退出管理登录，打开支持与隐私链接；用未登录、无旧数据的新装应用测试演示路径；分别查看中英文资料和各设备截图。再查占位文案、失效链接、无权访问页面和未说明的服务器条件。做完后，整理资料目录供以后复用。公开文案与虚构截图按版本存档、记录修改，私密审核信息单独保存。下一篇再决定如何收费与收款。

---

[上一篇：05｜上传与 TestFlight：把测试版交给别人安装](/posts/ios-testflight-upload/) · [下一篇：07｜收费之前：买断、内购、协议、税务和小型企业计划](/posts/ios-pricing-tax-agreements/)
