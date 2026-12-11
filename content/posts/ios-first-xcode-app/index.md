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

第 01 篇讲清了开发者账号怎么选，用免费身份就能在 Mac 上安装开发工具 Xcode 开始学习。打开 Xcode 后，左边是文件，顶部是设备，中间又有项目设置。先不要试图记住每个面板。这一篇只完成一件事：创建一个工程，在模拟器里改出可见行为，再确认数据能留下来。我们用一个“完成事项计数”的小实验认识工具。

<!--more-->

## 创建工程时怎么填

从 Mac App Store 安装 Xcode。首次启动按提示安装需要的平台组件。

![Xcode 首次启动的 Components 窗口：macOS 已内置，iOS 组件约 15.9 GB、开关已打开，右下角是 Download & Install 按钮](screenshots/xcode-components.png "首次启动：打开 iOS 的开关，点 Download & Install")

![Xcode 的欢迎窗口，中间有 Open、Clone 和 New Project 三个按钮](screenshots/xcode-welcome.png "组件装好后出现欢迎窗口，点 New Project")

选择新建项目中的 iOS App 模板；不同 Xcode 版本可能先显示“App”，再让你选择模板。

![新建项目的列表：App、Command Line Tool、Package、Playground 和最下面的 Choose Template…](screenshots/xcode-new-project.png "Xcode 27 先显示这个列表；要选 iOS 模板，点最下面的 Choose Template…")

![模板选择窗口：顶部选中 iOS，Application 下选中 App，右下角是 Next 按钮](screenshots/xcode-template.png "顶部选 iOS，选中 App，点 Next")

产品名可以填 `Counter`，界面选择 SwiftUI、语言选择 Swift。暂时不启用不理解的数据、云同步或其他额外能力。组织标识填写自己规划的反向域名式前缀，再检查最终 Bundle ID 是否唯一。

![项目选项：Product Name 填 Counter，Organization Identifier 填 com.example，Bundle Identifier 显示 com.example.Counter，Interface 是 SwiftUI，Language 是 Swift](screenshots/xcode-options.png "点 Next，选一个保存位置，再点 Create")

各版本 Xcode 的按钮位置见[创建 Xcode 项目文档](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app)。

## 只认识五个位置

填好这些选项并创建完成后，Xcode 会打开新工程，动手改代码并运行前先认清界面里这五个位置，下图按编号标出。

![Xcode 主界面，五处编号：1 左侧的工程和文件列表，2 中间 TARGETS 下的 Counter，3 顶部的 Counter，4 顶部的 iPhone 设备名，5 中间的设置区和下方的调试区](screenshots/xcode-main.png)

1. 工程（Project）：组织源文件和配置。
2. 构建目标（Target）：这次要产出哪个应用或测试包。
3. 构建方案（Scheme）：如何构建、运行和测试这些目标。
4. 运行设备：这次在模拟器还是实际 iPhone 上执行。
5. 编辑区与调试区：改代码、看错误和运行日志。

点工程图标后出现的 Deployment Target 是应用支持的最低系统版本，不是开发电脑安装的系统版本。软件开发工具包（SDK）用于构建应用。你可以用较新的工具构建支持较旧系统的应用，但调用新 API 时仍需考虑兼容性。

## 做一个可重复的小实验

认清编辑区和运行设备后，就可以动手把模板改成计数界面，先保留模板生成的应用入口文件。找到包含 `ContentView` 的 Swift 文件，将该视图替换为：

![左侧选中 ContentView，中间是模板生成的代码，右侧预览里是地球图标和 Hello, world!](screenshots/xcode-code-template.png "替换前：模板生成的 ContentView 和它的预览")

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

![中间换成计数代码；这段代码没有 #Preview，右侧的预览随之关闭](screenshots/xcode-code-counter.png "替换后的 ContentView，效果在下面的模拟器里看")

`ContentView` 描述屏幕内容。`VStack` 将内容纵向排列，按钮后面的代码在点击时执行。`@AppStorage` 把这个小数值保存在用户偏好中，重新启动应用仍可读取；它适合这个实验。在顶部选择一个已安装的 iPhone 模拟器，然后点击运行。第一次启动可能需要下载运行环境或等待模拟器开机，先看 Xcode 是否报告具体错误，不要反复点击运行。

![点开顶部的运行设备，Simulators 下列出已安装的 iPhone 和 iPad 模拟器](screenshots/xcode-destinations.png "点顶部的设备名，在 Simulators 下选一台 iPhone，本文选 iPhone 17")

![点左上角的运行按钮后，模拟器窗口打开，显示“今天完成了 0 件事”](screenshots/xcode-running.png "运行后：模拟器里打开的就是刚改好的应用")

## 怎样判断真的做对了

点击三次“完成一件”，应看到数字 3。

![模拟器里的计数界面显示“今天完成了 3 件事”](screenshots/simulator-count-3.png "点三次“完成一件”后")

停止运行，再重新运行同一个模拟器中的应用，数字应保留。点击“重新计数”，应回到 0。如果点击无反应，先确认模拟器里前台运行的是刚构建的应用。如果数字重启后变回 0，检查是否用了 `@State`、换了 Bundle ID、清除了模拟器数据，或者实际上启动了另一台模拟器。卸载应用后本地数据通常会被移除。[运行到模拟器或真机](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)是排查工具差异的官方入口。

## 从实验走到可用产品，还差什么

计数实验只教会我们“界面读取数据，操作改变数据，再把必要数据保存下来”。如果你已有网页产品，也可以选择 Capacitor 等方式共用界面，但仍需要 iOS 工程、签名、真机测试和审核。原生 SwiftUI、跨平台框架和网页外壳是实现路线。无论选哪条路线，先用 Git 保存能运行的代码，再逐步增加功能。

---

[上一篇：01｜注册开发者账号：免费、付费、个人和团队怎么选](/posts/ios-developer-account/) · [下一篇：03｜签名到底在做什么：证书、私钥、应用标识与描述文件](/posts/ios-signing-explained/)
