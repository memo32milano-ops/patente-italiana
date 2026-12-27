P=com.memo.glowgates; sleep 60; adb install -g universal.apk; adb shell settings put secure immersive_mode_confirmations confirmed; sleep 10; adb logcat -c
go() { adb shell am start -W -n $P/com.unity3d.player.UnityPlayerActivity | grep -E "Status|TotalTime"; }
for i in 1 2 3 4 5; do go; sleep 14; echo "launch $i pid $(adb shell pidof $P)" | tee -a s/pid.txt; adb exec-out screencap -p > s/l$i.png; [ $i -lt 5 ] && adb shell am force-stop $P; sleep 2; done
sleep 10; adb shell input swipe 470 1330 30 1330 900; sleep 4; adb exec-out screencap -p > s/p1.png
adb shell input swipe 880 1200 30 1200 1200; sleep 4; adb exec-out screencap -p > s/p2.png
adb shell input swipe 690 900 690 2000 1200; sleep 9; adb exec-out screencap -p > s/p3.png
echo "end pid $(adb shell pidof $P)" >> s/pid.txt; adb logcat -d > s/log.txt
