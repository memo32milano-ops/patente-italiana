#!/bin/bash
# Screenshots of the test APK on an Android emulator. Every page is opened through ShotMode (PA_SHOT, PA_LANG).
set -x
PKG=com.memo.fuehrerschein
adb root; sleep 5; adb wait-for-device
adb shell settings put global window_animation_scale 0
adb install -r app.apk
mkdir -p raw
adb logcat -c
while read -r page lang; do
  [ -z "$page" ] && continue
  adb shell am force-stop $PKG
  adb shell "setprop wrap.$PKG 'PA_SHOT=$page PA_LANG=$lang PA_COURSE=b'"
  adb shell am start -W -n "$(adb shell cmd package resolve-activity --brief $PKG | tail -1 | tr -d '\r')" -e PA_SHOT "$page" -e PA_LANG "$lang"
  sleep 45
  adb exec-out screencap -p > "raw/${page}_${lang}.png"
done < tools/fuehrerschein/emu_go.txt
adb logcat -d | grep -iE "Unity|AndroidRuntime|DEBUG  |memo" | tail -400 > raw/log.txt
ls -la raw
