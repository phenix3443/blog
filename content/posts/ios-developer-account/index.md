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

准备学习 iOS 开发、把应用装到手机上时，第一次进入 Apple 开发者网站会遇到“注册过”“付过年费”和“可以收款”三种不同状态，缺一项就可能卡在不同的地方。这一篇从免费试做讲到准备上架，帮你理清自己的身份是什么、资源在哪里管理，以及什么时候才需要付费。

<!--more-->

## 从一个 Apple 账号开始

准备注册开发者时，先用 Apple 账号登录，与手机上的 Apple 账号同属一套身份体系。进入 [Apple Developer](https://developer.apple.com/account/)，按页面要求接受开发者协议，就能免费注册。除了本来就公开的多数文档、示例和视频，免费注册后会增加测试版下载、论坛发帖和反馈等能力，也能在 Xcode 中使用个人测试团队（Personal Team），[官方账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account/)列出了这些区别。

账号持有人需对协议和应用负责：学习签名用自己的账号，登录密码自行保管，协作时使用 Apple 提供的邀请与角色权限。

## 免费身份能走到哪一步

免费注册后开始试做，你可以安装 Xcode、学习 Swift、运行模拟器，并把自己的测试应用装到个人设备。免费签名有时间和数量限制，用于个人开发测试：截至本文核对时，Apple 列出最多 10 个 App ID、3 台注册设备、每台最多 3 个此类测试应用；免费描述文件签发 7 天后到期，需重新构建安装。这些限制仅针对免费测试，具体口径见[个人测试团队说明](https://developer.apple.com/help/account/basics/about-your-developer-account/#enable-a-personal-team-in-xcode)。对初学者来说，先用免费身份跑通一个应用很合理，准备 TestFlight 或上架时再加入 Apple Developer Program。

## 付费会员买到什么

准备 TestFlight 或上架需付费加入：标准会员费为每会员年 99 美元，支持地区可能以当地货币收费，注册页显示当地实际费用；付费主要增加正式分发、签名资源管理和相关服务。打开[计划注册页](https://developer.apple.com/help/account/membership/program-enrollment/)，按你的真实身份选择个人或组织，完成双重认证、身份核验、协议与付款；成功后仍要确认会员状态有效。

选择个人身份时，商店销售者信息会使用个人法定姓名，这一点应在付款前了解。组织账号通常要求具有相应法律实体资格、验证信息与签约权限，组织名称对应真实法律主体。

## “我只有一个人，为什么还有团队”

无论个人还是组织都有开发者团队，它表示资源归属，可以只有一个人。Team ID 是 Apple 为会员身份分配的标识，Bundle ID 标识具体应用。

| 名称 | 回答的问题 | 查看位置 |
| --- | --- | --- |
| Apple 账号 | 谁在登录？ | Apple 账号设置 |
| Team ID | 哪个开发者身份拥有资源？ | Developer 账号的会员详细信息 |
| Bundle ID | 哪个应用？ | Xcode 与应用标识配置 |
| 商店数字 Apple ID | 哪条商店应用记录？ | App Store Connect 的应用信息 |

表外还有 API 的 Issuer ID，用于团队 API 密钥鉴权，第 10 篇再解释。可对照 [Team ID 官方定义](https://developer.apple.com/help/glossary/team-id)。

## 两个后台分别管理什么

明确身份和归属后，日常管理分在两个后台：去 [Apple Developer 账号](https://developer.apple.com/account/)查看会员与签名资源；去 [App Store Connect](https://appstoreconnect.apple.com/) 管理应用、构建、TestFlight、价格、审核和销售，成员邀请与应用访问权限也在其“用户和访问”中管理。个人开发者邀请的协作者仅获得商店后台权限；组织的团队权限安排有所不同，按[官方角色说明](https://developer.apple.com/help/account/access/roles/)核对。协作者用免费账号就能受邀协助已有付费团队，能操作什么，由角色与资源授权共同决定。

## 注册完检查这些结果

完成注册后，确认你能看到正确的会员身份与有效期，能找到 Team ID，能用同一个身份登录 App Store Connect；如果涉及多个团队，确认当前选中的团队属于这款应用。随后把续费提醒放进日历，记录应用归属，协作者按职责分配权限。账号信息、银行卡和税务状态是后续事项：付过年费后，收费协议和收款条件另行办理，第 07 篇接着讲。

---

[上一篇：00｜从零理解 iOS：一款 App 怎样走到用户手机上](/posts/ios-release-roadmap/) · [下一篇：02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI](/posts/ios-first-xcode-app/)
