#!/usr/bin/env bash
set -uo pipefail
out=${1:?out dir}; mkdir -p "$out"
here=$(cd "$(dirname "$0")" && pwd)
dump() { osascript -l JavaScript "$here/axdump.js" "$1" "${2:-7}" > "$out/$3.ax.txt" 2>&1 || true; }
shot() { screencapture -x "$out/$1.png" || echo "screencapture failed: $1"; }
pause() { sleep "$1"; }
xcode_app=$(cd "$(xcode-select -p)/../.." && pwd)
echo "Xcode at $xcode_app"
swift "$here/display.swift" 1600 >/dev/null; xcrun simctl list runtimes | tee "$out/display.txt"
defaults read com.apple.dt.Xcode > "$out/xcode-defaults.txt" 2>&1
open "$xcode_app"; pause 30; shot 01-launch; dump Xcode 6 01-launch
osascript -e 'tell application "System Events" to tell process "Xcode" to click button 1 of group 1 of window 1'
for i in 1 2 3 4 5 6; do pause 10; shot "01-after-install-$i"; done; dump Xcode 8 01-after-install
osascript -e 'tell application "System Events" to set frontmost of process "Xcode" to true' -e 'delay 1' -e 'tell application "System Events" to keystroke "n" using {command down, shift down}'
pause 6; shot 02-template; dump Xcode 12 02-template
osascript -e 'tell application "System Events" to key code 36'
pause 4; shot 03-options; dump Xcode 12 03-options
