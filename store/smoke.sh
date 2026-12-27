adb install -g universal.apk; P=com.memo.glowgates; adb logcat -c
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null
for i in 1 2 3 4; do sleep 25; adb exec-out screencap -p > s/$i.png; done
adb shell input tap 540 1200; sleep 8; adb exec-out screencap -p > s/5.png
adb shell pidof $P > s/pid.txt
adb shell input keyevent 3; sleep 4; adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null; sleep 12; adb exec-out screencap -p > s/6.png
adb shell pidof $P >> s/pid.txt; adb logcat -d > s/log.txt; adb shell wm size
