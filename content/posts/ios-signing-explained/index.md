---
title: "iOS 从零到上架 03｜签名到底在做什么：证书、私钥、应用标识与描述文件"
description: "用开发安装和商店分发两种场景解释 iOS 签名，分清证书、私钥、描述文件和 API 密钥，并按证据排查常见签名失败。"
slug: ios-signing-explained
date: 2026-12-06T12:03:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "code-signing", "xcode", "app-store-connect"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

把第一款 iOS 应用装到手机或上架前，要先做签名，证明它来自你的开发者账号。这一步可能遇到“找不到签名证书”报错，因为签名依赖几项互相对应的文件。这一篇先区分装到自己手机与上架商店两种用途，理清这些文件各自负责什么，再说明怎样让 Xcode 自动管理，以及报错后怎样定位。

<!--more-->

## 先问：给谁安装

准备签名前先分清安装对象：开发时从 Xcode 装到自己的 iPhone，与提交 App Store 是两种用途。开发签名需要满足设备与开发授权条件；商店分发使用相应的分发流程，最终用户不需要逐个把设备登记到你的开发者账号。因此，“能在我的手机运行”不能证明同一个产物就可以上传商店，模拟器构建也不能直接当作 iPhone 分发包。Apple 在[证书说明](https://developer.apple.com/help/account/certificates/certificates-overview/)中区分了相关用途。

## 四种材料放在同一张图里

两种安装用途都依赖团队名下的四种材料：私钥、证书、应用标识和描述文件。**私钥**是真正用于签名的秘密材料。**证书**包含公钥和身份等信息，由 Apple 签发。下载到的证书不一定包含配对私钥，这就是为什么把 `.cer` 复制到另一台电脑，仍可能无法签名。**应用标识**对应具体 App；**描述文件（Provisioning Profile）**把相应应用、签名资源和授权能力组合起来。开发描述文件还涉及注册测试设备。[开发描述文件的创建要求](https://developer.apple.com/help/account/provisioning-profiles/create-a-development-provisioning-profile/)能帮助理解这些关联。`.p12` 常用于导出证书及配对私钥，导出时可设密码。

![开发者团队向 Apple 申请证书、注册应用标识；证书与 Mac 钥匙串里的私钥配对，私钥给 App 安装包做数字签名；证书和应用标识写入描述文件，描述文件还写明授权能力（开发用的还列出测试设备），随安装包一起交给系统，安装前一并核对。](signing-materials.svg)

## 初学者先用自动签名

理解这四种材料后，配置可以交给工具处理：在 Xcode 的应用 Target 中找到 Signing & Capabilities，选择正确的 Team，并启用自动管理签名。确认 Bundle ID 唯一，连接并配对测试设备，让 Xcode 管理支持自动处理的资源。自动管理时，工具替你准备、匹配证书和描述文件。遇到问题仍要检查 Team、应用标识、能力和设备是否对应。工程中填写你有签名权限的团队 Team ID。Team ID 标识对应团队，签名权限取决于账号授权。

## 报错先定位缺哪一层

自动管理时遇到报错，对照下图逐层定位缺哪一层。先记录完整错误所在的构建步骤，再核对资源。证书撤销会影响依赖它的工作流，不能把“撤销全部重来”当成无害的第一步。

![签名报错后逐层核对三项，每层通过再看下一层：Xcode 里能选到团队，否则检查登录账号和团队授权；钥匙串里有与证书配对的私钥，否则从原来的 Mac 导出 .p12 导入，CI 上只放加密后的签名私钥；描述文件与 Bundle ID、证书、设备和能力逐项对应，否则更新描述文件，新增能力后同样要更新；三层都通过后重新签名。](signing-troubleshoot.svg)

## API 密钥为什么不在这条签名链里

App Store Connect API 密钥让发布工具访问 Apple 后台，例如查询版本、上传相关流程或管理资料。它不是给应用代码做数字签名的私钥。下图列出发布时常见的三件事各用哪套凭据。

![三件事各用一套凭据：给应用签名用签名证书、配对私钥和描述文件；自动访问商店后台用 App Store Connect API 密钥及其角色权限；让用户登录你的服务用你自己应用的认证与会话机制。](release-credentials.svg)

这三套凭据可能一起出现在发布机器上，但不能互相替代。API 密钥的范围见[官方创建说明](https://developer.apple.com/documentation/appstoreconnectapi/creating-api-keys-for-app-store-connect-api)。

## 怎样保存才方便以后更新

工程配置与构建脚本进入 Git；私钥、导出密码和 API 密钥进入合适的私密存储。迁移电脑时按授权迁移必要签名材料，并在新环境重新验证，不靠“旧电脑当时能用”的记忆。在私密保存之外，任何准备公开的截图、日志、示例配置都去掉私钥内容、设备标识与个人信息。

---

[上一篇：02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI](/posts/ios-first-xcode-app/) · [下一篇：04｜真机调试与测试：应用能打开以后还要检查什么](/posts/ios-testing-on-device/)
