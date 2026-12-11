#!/usr/bin/env bash
set -uo pipefail
out=${1:?out dir}; mkdir -p "$out"
here=$(cd "$(dirname "$0")" && pwd)
dump() { osascript -l JavaScript "$here/axdump.js" "$1" "${2:-7}" > "$out/$3.ax.txt" 2>&1 || true; }
shot() { screencapture -x "$out/$1.png" || echo "screencapture failed: $1"; }
pause() { sleep "$1"; }
ax() { osascript -e "tell application \"System Events\" to tell process \"Xcode\" to $1" || echo "ax failed: $1"; }
xcode_app=$(cd "$(xcode-select -p)/../.." && pwd)
swift "$here/display.swift" 1600 >/dev/null
open "$xcode_app"; pause 30; shot 01-launch
ax 'click checkbox 1 of group 1 of scroll area 1 of scroll area 1 of group 1 of window 1'
pause 1; shot 01b-toggled; ax 'click button 1 of group 1 of window 1'
pause 4; shot 01c-agent; ax 'click last button of group 1 of window 1'
pause 4; shot 01d-whatsnew; dump Xcode 4 01d
ax 'click last button of group 1 of window "What’s New in Xcode"'
pause 5; shot 01e-welcome; dump Xcode 8 01e-welcome
ax 'set frontmost to true'
ax 'keystroke "n" using {command down, shift down}'
pause 6; shot 02-template; dump Xcode 14 02-template
ax 'key code 36'
pause 4; shot 03-options; dump Xcode 14 03-options
ax 'keystroke "Counter"'
pause 1; shot 03b-typed; dump Xcode 14 03b-typed
