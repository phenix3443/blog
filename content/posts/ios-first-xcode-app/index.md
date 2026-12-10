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

在 Mac 上做计数应用，先打开开发工具 Xcode。新建项目后，用 Xcode 的模拟器在电脑上模拟 iPhone，运行计数应用并确认数字能保存。我们用一个“完成事项计数”的小实验认识工具。它是示例清单应用“口袋清单”的学习片段。

<!--more-->

## 创建工程时怎么填

准备做计数应用，先从 Mac App Store 或 Apple 官方渠道安装兼容当前 Mac 系统的 Xcode。首次启动选择 iOS 平台组件，供模拟 iPhone 运行。选择新建项目中的 iOS App 模板；不同 Xcode 版本可能先显示“App”，再让你选择模板。

产品名可以填 `PocketList`，界面选择 SwiftUI、语言选择 Swift。数据存储、云同步先关闭，选项见下方文档。组织标识用反向域名（如 `cn.panghuli`）；Bundle ID 是应用唯一标识，注册时检查是否被占用。选项随版本变化，见[创建 Xcode 项目文档](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app)。

## 只认识五个位置

填好这些选项并创建完成后，Xcode 会打开新工程，动手改代码并运行前先认清界面里这五个位置。

| 位置或名词 | 现在需要知道什么 |
|---|---|
| 工程（Project） | 组织源文件和配置 |
| 构建目标（Target） | 点工程图标，在 TARGETS 下选；指定生成的应用或测试包 |
| 构建方案（Scheme） | 顶部运行按钮旁的菜单，设置目标的构建、运行和测试方式 |
| 运行设备 | 这次在模拟器还是实际 iPhone 上执行 |
| 编辑区与调试区 | 改代码、看错误和运行日志 |

点工程图标后出现的 Deployment Target 是应用支持的最低系统版本。软件开发工具包（SDK）用于构建应用。新工具也能支持旧系统，调用新 API（系统提供的功能）时要核对它支持的最低系统版本。

## 做一个可重复的小实验

认清编辑区和运行设备后，就可以动手把模板改成计数界面，先保留模板生成的应用入口文件。找到包含 `ContentView` 的 Swift 文件，将该视图替换为：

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

`ContentView` 描述屏幕内容。`VStack` 将内容纵向排列，按钮后面的代码在点击时执行。`@AppStorage` 把这个小数值保存在用户偏好中，重新启动应用仍可读取。

在顶部选择一个已安装的 iPhone 模拟器，然后点击运行。第一次启动可能需要下载运行环境或等待模拟器开机，先看 Xcode 是否报告具体错误，不要反复点击运行。

## 怎样判断真的做对了

点击三次“完成一件”，应看到数字 3。停止运行，再重新运行同一个模拟器中的应用，数字应保留。点击“重新计数”，应回到 0。

如果点击无反应，先确认模拟器里前台运行的是刚构建的应用。如果数字重启后变回 0，检查是否用了 `@State`、换了 Bundle ID、清除了模拟器数据，或者实际上启动了另一台模拟器。卸载应用后本地数据通常会被移除。

[运行到模拟器或真机](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)是排查工具差异的官方入口。

## 从实验走到可用产品，还差什么

完整口袋清单至少还需要添加事项、完成与撤销、删除、空列表提示、持久化和失败处理。计数实验只教会我们“界面读取数据，操作改变数据，再把必要数据保存下来”。如果你已有网页产品，也可以选择 Capacitor 等方式共用界面，但仍需要 iOS 工程、签名、真机测试和审核。无论选哪条路线，先用 Git 保存能运行的代码，再逐步增加功能。

---

[上一篇：01｜注册开发者账号：免费、付费、个人和团队怎么选](/posts/ios-developer-account/) · [下一篇：03｜签名到底在做什么：证书、私钥、应用标识与描述文件](/posts/ios-signing-explained/)
