---
title: "iOS 从零到上架 02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI"
description: "在 Xcode 创建 SwiftUI 应用，理解工程、Target、Scheme、模拟器和最低系统版本，并做一个可验证的本地计数实验。"
slug: ios-first-xcode-app
date: 2026-12-06T12:02:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "xcode", "swiftui", "swift"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

打开 Xcode 后，左边是文件，顶部是设备，中间又有项目设置。先不要试图记住每个面板。这一篇只完成一件事：创建一个工程，在模拟器里改出可见行为，再确认数据能留下来。

我们用一个“完成事项计数”的小实验认识工具。它是口袋清单的学习片段，不是建议直接提交审核的完整产品。

<!--more-->

## 创建工程时怎么填

从 Mac App Store 或 Apple 官方下载渠道安装与 Mac 系统兼容的 Xcode。首次启动按提示安装需要的平台组件。选择新建项目中的 iOS App 模板；不同 Xcode 版本可能先显示“App”，再让你选择模板。

产品名可以填 `PocketList`，界面选择 SwiftUI、语言选择 Swift。暂时不启用不理解的数据、云同步或其他额外能力。组织标识填写自己规划的反向域名式前缀，再检查最终 Bundle ID 是否唯一。这里的“组织”字段并不表示你必须是公司。

具体按钮布局以[创建 Xcode 项目文档](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app)和当前安装版本为准。不要为了追求截图一模一样安装过时工具。

## 只认识五个位置

| 位置或名词 | 现在需要知道什么 |
|---|---|
| 工程（Project） | 组织源文件和配置 |
| 构建目标（Target） | 这次要产出哪个应用或测试包 |
| 构建方案（Scheme） | 如何构建、运行和测试这些目标 |
| 运行设备 | 这次在模拟器还是实际 iPhone 上执行 |
| 编辑区与调试区 | 改代码、看错误和运行日志 |

点工程图标后出现的 Deployment Target 是应用支持的最低系统版本，不是开发电脑安装的系统版本。软件开发工具包（SDK）用于构建应用。你可以用较新的工具构建支持较旧系统的应用，但调用新 API 时仍需考虑兼容性。

## 做一个可重复的小实验

先保留模板生成的应用入口文件。找到包含 `ContentView` 的 Swift 文件，将该视图替换为：

```swift
import SwiftUI

struct ContentView: View {
    @AppStorage("completedCount") private var count = 0

    var body: some View {
        VStack(spacing: 20) {
            Text("今天完成了 \(count) 件事")
                .font(.title2)

            Button("完成一件") {
                count += 1
            }
            .buttonStyle(.borderedProminent)

            Button("重新计数") {
                count = 0
            }
        }
        .padding()
    }
}
```

`ContentView` 描述屏幕内容。`VStack` 将内容纵向排列，按钮后面的代码在点击时执行。`@AppStorage` 把这个小数值保存在用户偏好中，重新启动应用仍可读取；它适合这个实验，不是正式清单数据库的通用替代品。

在顶部选择一个已安装的 iPhone 模拟器，然后点击运行。第一次启动可能需要下载运行环境或等待模拟器开机，先看 Xcode 是否报告具体错误，不要反复点击运行。

## 怎样判断真的做对了

点击三次“完成一件”，应看到数字 3。停止运行，再重新运行同一个模拟器中的应用，数字应保留。点击“重新计数”，应回到 0。

如果点击无反应，先确认模拟器里前台运行的是刚构建的应用。如果数字重启后变回 0，检查是否用了 `@State`、换了 Bundle ID、清除了模拟器数据，或者实际上启动了另一台模拟器。卸载应用后本地数据通常会被移除，不属于“重启后丢失”的同一情形。

这组步骤是读者可执行的实验，不表示本文已经在你将使用的每一版 Xcode、系统和设备上做过验证。[运行到模拟器或真机](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)是排查工具差异的官方入口。

## 从实验走到可用产品，还差什么

完整口袋清单至少还需要添加事项、完成与撤销、删除、空列表提示、持久化和失败处理。计数实验只教会我们“界面读取数据，操作改变数据，再把必要数据保存下来”。

如果你已有网页产品，也可以选择 Capacitor 等方式共用界面，但仍需要 iOS 工程、签名、真机测试和审核。原生 SwiftUI、跨平台框架和网页外壳是实现路线，不是三种不同的上架资格。

无论选哪条路线，先用 Git 保存能运行的代码，再逐步增加功能。这个阶段完成的标志，是你能解释自己改了哪个文件、构建了哪个目标、在什么设备上验证了什么行为。

---

[上一篇：01｜注册开发者账号：免费、付费、个人和团队怎么选](/posts/ios-developer-account/) · [下一篇：03｜签名到底在做什么：证书、私钥、应用标识与描述文件](/posts/ios-signing-explained/)
