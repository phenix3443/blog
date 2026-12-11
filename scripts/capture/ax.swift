// Accessibility helper for capture/xcode.py, compiled on the runner: swiftc -O ax.swift -o ax
//   ax trusted                              prints whether this process may use accessibility
//   ax windows <app>                        JSON list of {title, role, subrole, frame}, front first
//   ax cgwindows <app>                      JSON list of {frame} of the app's on-screen windows, from the window
//                                           server (Device Hub shows no windows to accessibility)
//   ax dump <app> <depth>                   the front window's element tree, one line per element
//   ax find <app> <role> <text> [depth]     JSON frame of the first element with this role whose
//                                           title, description, value or identifier is <text>
//   ax press <app> <role> <text> [depth]    AXPress on that element
//   ax value <app> <role> <text> [depth]    that element's value
//   ax focus <app> <role> <text> [depth]    gives that element the keyboard focus
//   ax activate <app>                       brings the app to the front
//   ax click <x> <y>                        a left click at this screen point
//   ax type <text>                          types the text
//   ax key <code> [cmd,shift,opt,ctrl]      presses a key with modifiers
//   ax ocr <png>                            JSON list of {text, x, y, w, h}: the text in the image, as fractions
//                                           of its size from the top left
//   ax pressdefault <app>                   AXPress on the bottom-right plain button of the front window
// <app> is a process name (Xcode, Simulator). Searches go through the windows front first, depth first.
import AppKit
import ApplicationServices
import Vision

func fail(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }

func attr(_ e: AXUIElement, _ name: String) -> AnyObject? {
    var v: AnyObject?
    return AXUIElementCopyAttributeValue(e, name as CFString, &v) == .success ? v : nil
}

func text(_ e: AXUIElement, _ name: String) -> String? {
    guard let v = attr(e, name) else { return nil }
    if let s = v as? String { return s }
    if let n = v as? NSNumber { return n.stringValue }
    return nil
}

func frame(_ e: AXUIElement) -> [String: Int]? {
    guard let p = attr(e, kAXPositionAttribute), let s = attr(e, kAXSizeAttribute) else { return nil }
    var pt = CGPoint.zero, sz = CGSize.zero
    AXValueGetValue(p as! AXValue, .cgPoint, &pt)
    AXValueGetValue(s as! AXValue, .cgSize, &sz)
    return ["x": Int(pt.x), "y": Int(pt.y), "w": Int(sz.width), "h": Int(sz.height)]
}

func kids(_ e: AXUIElement) -> [AXUIElement] { (attr(e, kAXChildrenAttribute) as? [AXUIElement]) ?? [] }

func app(_ name: String) -> AXUIElement {
    guard let a = NSWorkspace.shared.runningApplications.first(where: { $0.localizedName == name }) else { fail("no process \(name)") }
    let el = AXUIElementCreateApplication(a.processIdentifier)
    AXUIElementSetMessagingTimeout(el, 3)
    return el
}

func windows(_ a: AXUIElement) -> [AXUIElement] { (attr(a, kAXWindowsAttribute) as? [AXUIElement]) ?? [] }

func orNull(_ v: Any?) -> Any { v ?? NSNull() }

func json(_ o: Any) -> String { String(data: try! JSONSerialization.data(withJSONObject: o, options: [.sortedKeys]), encoding: .utf8)! }

func search(_ a: AXUIElement, _ role: String, _ want: String, _ depth: Int) -> AXUIElement? {
    func walk(_ e: AXUIElement, _ d: Int) -> AXUIElement? {
        if text(e, kAXRoleAttribute) == role,
           [kAXTitleAttribute, kAXDescriptionAttribute, kAXValueAttribute, kAXIdentifierAttribute].contains(where: { text(e, $0) == want }) {
            return e
        }
        if d >= depth { return nil }
        for k in kids(e) { if let f = walk(k, d + 1) { return f } }
        return nil
    }
    for w in windows(a) { if let f = walk(w, 0) { return f } }
    return nil
}

let args = CommandLine.arguments
guard args.count >= 2 else { fail("usage: ax <command> ...") }
switch args[1] {
case "trusted":
    print(AXIsProcessTrusted())
case "windows":
    print(json(windows(app(args[2])).map { w -> [String: Any] in
        ["title": orNull(text(w, kAXTitleAttribute)), "role": orNull(text(w, kAXRoleAttribute)),
         "subrole": orNull(text(w, kAXSubroleAttribute)), "frame": orNull(frame(w))]
    }))
case "dump":
    let max = Int(args[3]) ?? 8
    var out: [String] = []
    func walk(_ e: AXUIElement, _ d: Int) {
        var bits = [(text(e, kAXRoleAttribute) ?? "?") + (text(e, kAXSubroleAttribute).map { "/" + $0 } ?? "")]
        for n in [kAXTitleAttribute, kAXDescriptionAttribute, kAXIdentifierAttribute, kAXValueAttribute] {
            if let v = text(e, n), !v.isEmpty { bits.append("\(n.dropFirst(2))=\(String(v.prefix(60)).debugDescription)") }
        }
        if let f = frame(e) { bits.append("@\(f["x"]!),\(f["y"]!) \(f["w"]!)x\(f["h"]!)") }
        out.append(String(repeating: "  ", count: d) + bits.joined(separator: " "))
        if d < max { kids(e).forEach { walk($0, d + 1) } }
    }
    windows(app(args[2])).forEach { walk($0, 0) }
    print(out.joined(separator: "\n"))
case "find", "press", "focus", "value":
    let depth = args.count > 5 ? Int(args[5]) ?? 30 : 30
    guard let e = search(app(args[2]), args[3], args[4], depth) else { fail("no \(args[3]) \"\(args[4])\" in \(args[2])") }
    switch args[1] {
    case "find": print(json(frame(e) ?? [:]))
    case "value": print(text(e, kAXValueAttribute) ?? "")
    case "focus": AXUIElementSetAttributeValue(e, kAXFocusedAttribute as CFString, kCFBooleanTrue); print("ok")
    default: AXUIElementPerformAction(e, kAXPressAction as CFString); print("ok")
    }
case "cgwindows":
    let list = (CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]]) ?? []
    print(json(list.filter { ($0[kCGWindowOwnerName as String] as? String) == args[2] && ($0[kCGWindowLayer as String] as? Int) == 0 }.compactMap { w -> [String: Any]? in
        guard let b = w[kCGWindowBounds as String] as? [String: Any] else { return nil }
        let n = { (k: String) in Int((b[k] as? NSNumber)?.doubleValue ?? 0) }
        return ["frame": ["x": n("X"), "y": n("Y"), "w": n("Width"), "h": n("Height")]]
    }))
case "activate":
    guard let a = NSWorkspace.shared.runningApplications.first(where: { $0.localizedName == args[2] }) else { fail("no process \(args[2])") }
    a.activate()
    print("ok")
case "click":
    let pt = CGPoint(x: Double(args[2])!, y: Double(args[3])!)
    for t in [CGEventType.mouseMoved, .leftMouseDown, .leftMouseUp] {
        // no flags: a modifier of an earlier key would turn the click into a command-click
        let e = CGEvent(mouseEventSource: CGEventSource(stateID: .privateState), mouseType: t, mouseCursorPosition: pt, mouseButton: .left)!
        e.flags = []
        e.post(tap: .cghidEventTap)
        usleep(80_000)
    }
    print("ok")
case "type":
    for ch in args[2].utf16 {
        for down in [true, false] {
            // a private source and no flags: a modifier of an earlier key must not reach the typed text
            let e = CGEvent(keyboardEventSource: CGEventSource(stateID: .privateState), virtualKey: 0, keyDown: down)!
            e.flags = []
            var c = ch
            e.keyboardSetUnicodeString(stringLength: 1, unicodeString: &c)
            e.post(tap: .cghidEventTap)
        }
        usleep(20_000)
    }
    print("ok")
case "key":
    var flags = CGEventFlags()
    for m in (args.count > 3 ? args[3] : "").split(separator: ",") {
        switch m {
        case "cmd": flags.insert(.maskCommand)
        case "shift": flags.insert(.maskShift)
        case "opt": flags.insert(.maskAlternate)
        case "ctrl": flags.insert(.maskControl)
        default: fail("unknown modifier \(m)")
        }
    }
    for down in [true, false] {
        let e = CGEvent(keyboardEventSource: CGEventSource(stateID: .privateState), virtualKey: CGKeyCode(Int(args[2])!), keyDown: down)!
        e.flags = flags
        e.post(tap: .cghidEventTap)
        usleep(30_000)
    }
    print("ok")
case "ocr":
    guard let img = NSImage(contentsOfFile: args[2]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { fail("cannot read \(args[2])") }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["zh-Hans", "en-US"]
    // the runner's virtual machine has no Neural Engine; the accurate recognizer fails there without this
    req.usesCPUOnly = true
    try VNImageRequestHandler(cgImage: cg).perform([req])
    let found = (req.results ?? []).compactMap { o -> [String: Any]? in
        guard let t = o.topCandidates(1).first else { return nil }
        let b = o.boundingBox
        return ["text": t.string, "x": b.minX, "y": 1 - b.maxY, "w": b.width, "h": b.height]
    }
    print(json(found))
case "pressdefault":
    guard let w = windows(app(args[2])).first else { fail("no window") }
    var buttons: [(AXUIElement, [String: Int])] = []
    func walk(_ e: AXUIElement, _ d: Int) {
        if text(e, kAXRoleAttribute) == "AXButton", text(e, kAXSubroleAttribute) == nil, let f = frame(e) { buttons.append((e, f)) }
        if d < 4 { kids(e).forEach { walk($0, d + 1) } }
    }
    walk(w, 0)
    guard let best = buttons.max(by: { ($0.1["x"]! + $0.1["y"]!) < ($1.1["x"]! + $1.1["y"]!) }) else { fail("no button") }
    AXUIElementPerformAction(best.0, kAXPressAction as CFString)
    print("ok")
default:
    fail("unknown command \(args[1])")
}
