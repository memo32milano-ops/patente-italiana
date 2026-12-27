adb install -g universal.apk; P=com.memo.glowgates; adb logcat -c
adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null
sleep 45; adb exec-out screencap -p > s/1.png; sleep 25; adb exec-out screencap -p > s/2.png
adb shell input keyevent 4; sleep 5; adb exec-out screencap -p > s/3.png
adb shell input swipe 470 1000 1050 1000 900; sleep 6; adb exec-out screencap -p > s/4.png
adb shell input keyevent 3; sleep 4; adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null; sleep 12; adb exec-out screencap -p > s/5.png
adb shell pidof $P > s/pid.txt; adb logcat -d > s/log.txt; adb shell wm size
grep -E "FATAL|AndroidRuntime|E Unity|Unity   :|Ads  " s/log.txt | head -60 || true
