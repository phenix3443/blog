// swift display.swift [width]  lists the main display's modes and switches to the widest one up to width.
import CoreGraphics
import Foundation

let maxWidth = CommandLine.arguments.count > 1 ? Int(CommandLine.arguments[1])! : 1600
let display = CGMainDisplayID()
let options = [kCGDisplayShowDuplicateLowResolutionModes: kCFBooleanTrue] as CFDictionary
let modes = (CGDisplayCopyAllDisplayModes(display, options) as? [CGDisplayMode]) ?? []
for m in modes {
    print("mode \(m.width)x\(m.height) pixels \(m.pixelWidth)x\(m.pixelHeight) usable=\(m.isUsableForDesktopGUI())")
}
let best = modes.filter { $0.isUsableForDesktopGUI() && $0.width <= maxWidth }
    .max { ($0.width, $0.pixelWidth) < ($1.width, $1.pixelWidth) }
if let best {
    var config: CGDisplayConfigRef?
    CGBeginDisplayConfiguration(&config)
    CGConfigureDisplayWithDisplayMode(config, display, best, nil)
    let err = CGCompleteDisplayConfiguration(config, .permanently)
    print("set \(best.width)x\(best.height) pixels \(best.pixelWidth)x\(best.pixelHeight) err=\(err.rawValue)")
}
