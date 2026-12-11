#!/usr/bin/env bash
set -uo pipefail
out=${1:?out dir}; mkdir -p "$out"
here=$(cd "$(dirname "$0")" && pwd)
dump() { osascript -l JavaScript "$here/axdump.js" "$1" "${2:-7}" > "$out/$3.ax.txt" 2>&1 || true; }
shot() { screencapture -x "$out/$1.png" || echo "screencapture failed: $1"; }
pause() { sleep "$1"; }
system_profiler SPDisplaysDataType | tee "$out/display.txt"
xcodebuild -version; xcrun simctl list devices available | head -30
open -a Xcode; pause 25; shot 01-launch; dump Xcode 5 01-launch
osascript -e 'tell application "Xcode" to activate' -e 'delay 1' -e 'tell application "System Events" to keystroke "n" using {command down, shift down}'
pause 6; shot 02-template; dump Xcode 9 02-template
osascript -e 'tell application "System Events" to key code 36'
pause 4; shot 03-options; dump Xcode 9 03-options
