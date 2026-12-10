---
title: "iOS 从零到上架 01｜注册开发者账号：免费、付费、个人和团队怎么选"
description: "讲清 Apple 账号、免费开发者、付费会员、个人与组织、Team ID，以及 Apple Developer 和 App Store Connect 的分工。"
slug: ios-developer-account
date: 2026-12-06T12:01:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "apple-developer", "app-store-connect"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

把 App 装到自己手机上、提交上架，先注册开发者账号。免费注册用于自己测试，付年费才能上架，办好收款手续才能销售收费应用。这篇讲账号、应用管理和付费时机。

<!--more-->

## 从一个 Apple 账号开始

注册可以使用手机上已有的 Apple 账号登录。进入 [Apple Developer](https://developer.apple.com/account/)，按页面要求接受开发者协议，就能免费注册开发者。

多数文档、示例和视频公开可读。免费注册还能下载苹果软件的测试版、在论坛发帖和反馈，并在 Xcode 中使用供自己测试的个人测试团队（Personal Team）。[官方账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account/)列出了这些区别。注册后，用自己的账号给应用签名（确认开发者身份），登录密码只留在自己手里。账号持有人需要对协议和应用负责；协作时使用 Apple 提供的邀请与角色权限。

## 免费身份能走到哪一步

你可以安装 Xcode、学习 Swift、运行模拟器，并把自己的测试应用装到个人设备。免费账号签名只用于自己开发测试，有时间和数量限制。截至本文核对时，Apple 列出最多 10 个 App ID（应用标识）、3 台注册设备、每台最多 3 个此类测试应用；描述文件记录允许安装的应用与设备，免费签发后 7 天到期，需重新构建安装。7 天期限只针对免费账号装在自己手机上的测试版。具体口径见[个人测试团队说明](https://developer.apple.com/help/account/basics/about-your-developer-account/#enable-a-personal-team-in-xcode)。对初学者来说，先用免费身份跑通一个应用很合理。准备通过 TestFlight 邀请别人试用或上架时，再付年费加入 Apple Developer Program。

## 付费会员买到什么

准备分发应用时，标准会员费为每年 99 美元，支持地区可能以当地货币收费。付费主要增加正式分发、管理签名所需的证书与描述文件，以及相关服务。打开[计划注册页](https://developer.apple.com/help/account/membership/program-enrollment/)，按你的真实身份选择个人或组织，完成双重认证、身份核验、协议与付款。付款成功后，再确认会员状态已经有效，才算开通全部权限。

个人开发者也可以销售收费应用。组织账号通常要求具有相应法律实体资格、验证信息与签约权限，并使用正式组织名称。个人注册时，商店销售者信息会使用个人法定姓名，这一点应在付款前了解。

## “我只有一个人，为什么还有团队”

选好身份后，开发者团队表示应用、证书等归谁管理，一个人也有团队。Team ID 标识这个团队；团队里的每款应用用 Bundle ID 区分。

| 名称 | 回答的问题 | 查看位置 |
|---|---|---|
| Apple 账号 | 谁在登录？ | Apple 账号设置 |
| Team ID | 哪个开发者身份拥有资源？ | Developer 账号的会员详细信息 |
| Bundle ID | 哪个应用？ | Xcode 与应用标识配置 |
| 商店数字 Apple ID | 哪条商店应用记录？ | App Store Connect 的应用信息 |

Team ID 之外，还有一个 Issuer ID。后者用于团队 API 密钥鉴权，第 10 篇再解释。可对照 [Team ID 官方定义](https://developer.apple.com/help/glossary/team-id)。

## 两个后台分别管理什么

这些标识分在两个后台：去 [Apple Developer 账号](https://developer.apple.com/account/)查看会员与签名资源；去 [App Store Connect](https://appstoreconnect.apple.com/)管理应用、构建（安装包）、TestFlight、价格、审核和销售。成员邀请与应用访问权限在 App Store Connect 的“用户和访问”中管理。个人开发者邀请的协作者只获得商店后台权限；组织的团队权限安排有所不同，按[官方角色说明](https://developer.apple.com/help/account/access/roles/)核对。另外，自己的免费账号也可以被邀请协助已有付费团队。能操作什么，由角色与资源授权共同决定。

## 注册完检查这些结果

确认你能看到正确的会员身份与有效期，能找到 Team ID，能用同一个身份登录 App Store Connect。如果涉及多个团队，确认当前选中的团队属于这款应用。把续费提醒放进日历，记录应用归属，协作者按职责分配权限。账号信息、银行卡和税务状态是后续事项：要收款，还得签好收费协议、备齐收款条件。第 07 篇会继续处理这条线。

---

[上一篇：00｜从零理解 iOS：一款 App 怎样走到用户手机上](/posts/ios-release-roadmap/) · [下一篇：02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI](/posts/ios-first-xcode-app/)
