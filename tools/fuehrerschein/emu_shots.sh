#!/bin/bash
# Screenshots of the test APK on an Android emulator. Every page is opened through ShotMode (am start -e PA_SHOT page -e PA_LANG lang).
PKG=com.memo.fuehrerschein
mkdir -p raw
{
adb shell getprop ro.product.cpu.abilist
adb install -r app.apk 2>&1
} | tee raw/install.txt
ACT=$(adb shell cmd package resolve-activity --brief $PKG | tail -1 | tr -d '\r'); echo "activity $ACT" | tee -a raw/install.txt
adb shell pm grant $PKG android.permission.POST_NOTIFICATIONS </dev/null
adb logcat -c
while read -r page lang <&3; do
  [ -z "$page" ] && continue
  adb shell am force-stop $PKG </dev/null
  adb shell am start -W -n "$ACT" -e PA_SHOT "$page" -e PA_LANG "$lang" -e PA_COURSE b </dev/null
  sleep 40
  adb exec-out screencap -p </dev/null > "raw/${page}_${lang}.png"
done 3< tools/fuehrerschein/emu_go.txt
adb logcat -d -b crash > raw/crash.txt; adb logcat -d -b main,system,events | grep -v "Access denied" | tail -6000 > raw/log.txt; adb shell dumpsys activity exit-info $PKG > raw/exit.txt
ls -la raw
