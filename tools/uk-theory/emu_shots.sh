#!/bin/bash
# Screenshots of the test APK on an Android emulator. Every page is opened through ShotMode (am start -e PA_SHOT page -e PA_LANG lang).
PKG=com.memo.uktheory
mkdir -p raw
{
adb shell getprop ro.product.cpu.abilist
adb install --abi ${ABI:-arm64-v8a} -r app.apk 2>&1
} | tee raw/install.txt
grep -q Success raw/install.txt || { cat raw/install.txt; exit 1; }
ACT=$(adb shell cmd package resolve-activity --brief $PKG | tail -1 | tr -d '\r'); echo "activity $ACT" | tee -a raw/install.txt
adb shell pm grant $PKG android.permission.POST_NOTIFICATIONS </dev/null
adb logcat -c
[ -n "$SMALL" ] && adb shell wm size 720x1440 && adb shell wm density 280
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell cmd statusbar disable-for-setup true
adb shell getprop ro.opengles.version | tee -a raw/install.txt
# first start: Unity warns about the emulator hardware, press CONTINUE once
adb shell am start -W -n "$ACT" -e PA_SHOT home </dev/null; sleep 25; adb shell uiautomator dump /sdcard/u.xml </dev/null
B=$(adb shell cat /sdcard/u.xml </dev/null | grep -oiE 'text="continue"[^>]*bounds="[^"]*"' | grep -oE '\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]' | tr '][,' '   '); set -- $B; echo "continue $B" | tee -a raw/install.txt
adb shell input tap $((($1+$3)/2)) $((($2+$4)/2)) </dev/null; sleep 40
while read -r page lang <&3; do
  [ -z "$page" ] && continue
  for try in 1 2 3 4 5 6; do
    adb shell am force-stop $PKG </dev/null
    adb shell am start -W -n "$ACT" -e PA_SHOT "$page" -e PA_LANG "$lang" -e PA_COURSE b </dev/null
    for w in 1 2 3 4 5 6 7; do sleep 4; [ -z "$(adb shell pidof $PKG </dev/null)" ] && break; done
    adb shell am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS </dev/null >/dev/null; adb shell settings put global hide_error_dialogs 1 </dev/null
    [ -n "$(adb shell pidof $PKG </dev/null)" ] && break
    echo "$page $lang: app gone, again" | tee -a raw/install.txt
  done
  adb exec-out screencap -p </dev/null > "raw/${page}_${lang}.png"
done 3< tools/uk-theory/emu_go.txt
adb logcat -d -b crash > raw/crash.txt; adb logcat -d -b main,system,events | grep -v "Access denied" | tail -6000 > raw/log.txt; adb shell dumpsys activity exit-info $PKG > raw/exit.txt
ls -la raw
