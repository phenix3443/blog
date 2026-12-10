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

想把自己写的 App 装到手机上，再让别人从 App Store 下载，先要注册开发者账号。免费注册用于自己测试，付年费才能提交上架，销售收费应用还要签协议、填银行与税务信息。这篇讲清何时付费、选个人还是组织，以及账号和应用在哪里管理。

<!--more-->

## 从一个 Apple 账号开始

先用手机上已有的 Apple 账号登录。进入 [Apple Developer](https://developer.apple.com/account/)，按页面要求接受开发者协议，就能免费注册开发者。文档、示例和视频多数公开，注册后还可下载 Xcode 和 Apple 系统测试版、在论坛发帖与反馈。[官方账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account/)列出了这些区别。在 Xcode 中安装到手机时，个人测试团队（Personal Team）就是免费测试身份。安装前的签名确认应用由谁提供；请用自己的账号学习，保管好密码。账号持有人对协议和应用负责；请人协助时，用邀请分配权限。

## 免费身份能走到哪一步

注册后，你可以安装 Xcode、学习 Swift、运行模拟器，并把自己的测试应用装到个人设备。免费账号签名限自己开发测试，有时间与数量限制。截至本文核对时，Apple 列出最多 10 个识别应用的 App ID、3 台注册设备、每台最多 3 个此类测试应用；描述文件是应用在设备上的运行许可，签发 7 天后到期，需重新构建安装。7 天期限只针对免费账号装在自己手机上的测试版。具体口径见[个人测试团队说明](https://developer.apple.com/help/account/basics/about-your-developer-account/#enable-a-personal-team-in-xcode)。对初学者来说，先用免费身份跑通一个应用很合理。要用 TestFlight 邀人试用或上架，再加入付年费的 Apple Developer Program。

## 付费会员买到什么

准备分发应用时，会员标准年费为 99 美元，支持地区可能以当地货币收费。付费可正式分发、管理签名用的证书与描述文件、使用相关服务。打开[计划注册页](https://developer.apple.com/help/account/membership/program-enrollment/)，按你的真实身份选择个人或组织，完成双重认证、身份核验、协议与付款。确认会员生效后即可使用这些功能。个人会员可销售收费应用，商店显示本人法定姓名；组织需有以自身名义签约的法律资格，提供验证信息、有签约权限，使用正式组织名称。付款前选好。

## “我只有一个人，为什么还有团队”

注册后，Apple 用“团队”表示证书和应用归属，一人也有团队。Team ID 是会员编号；Bundle ID 区分应用，商店用数字 Apple ID 标识应用记录。

| 名称 | 回答的问题 | 查看位置 |
|---|---|---|
| Apple 账号 | 谁在登录？ | Apple 账号设置 |
| Team ID | 哪个开发者身份拥有证书和应用？ | Developer 账号的会员详细信息 |
| Bundle ID | 哪个应用？ | Xcode 与 Developer 的应用标识设置 |
| 商店数字 Apple ID | 哪条商店应用记录？ | 商店管理后台 App Store Connect 的应用信息 |

可对照 [Team ID 官方定义](https://developer.apple.com/help/glossary/team-id)。第 10 篇讲程序登录后台所用的团队 API 密钥时，会解释其身份编号 Issuer ID。

## 两个后台分别管理什么

查这些编号时，按用途进入两个后台：去 [Apple Developer 账号](https://developer.apple.com/account/)查看会员、证书与描述文件；去 [App Store Connect](https://appstoreconnect.apple.com/)管理应用、构建（安装包）、TestFlight、价格、审核和销售。成员邀请与应用访问权限在 App Store Connect 的“用户和访问”中管理。个人会员可授予协作者商店后台权限；组织还可授予证书与描述文件权限，按[官方角色说明](https://developer.apple.com/help/account/access/roles/)核对。协作者可用免费账号接受付费团队邀请；邀请时选好职责角色和可访问的应用，决定对方能做什么。

## 注册完检查这些结果

注册后，确认会员身份与有效期，找到 Team ID，用同一身份登录 App Store Connect。若还受邀加入其他团队，选中应用所属团队。在日历里记下续费日期与应用所属团队，协作者按职责分配权限。销售收费应用还要另签《收费应用协议》，补齐收款账号、银行卡与税务信息。第 07 篇会继续处理这条线。

---

[上一篇：00｜从零理解 iOS：一款 App 怎样走到用户手机上](/posts/ios-release-roadmap/) · [下一篇：02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI](/posts/ios-first-xcode-app/)
