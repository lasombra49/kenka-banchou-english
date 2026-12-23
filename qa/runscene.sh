#!/bin/bash
# runscene.sh N ISO : jump the gate scene to cutscene N, load the gate state, start capture, trigger. Leaves PCSX2 running.
N=$1; ISO=${2:-/home/claude/w/en45.iso}; STATE=${3:-gate}; E=/home/claude/emu; X="python3 $E/xkey.py :1"   # honorifics: KB_CRC=B4BD7137 runscene.sh N hon.iso gate_hon
python3 /home/claude/w/tools/scenejump.py $N $ISO >/dev/null
pkill -f squashfs-root/AppRun; sleep 2; pgrep Xvfb >/dev/null || (Xvfb :1 -screen 0 1280x960x24 >/dev/null 2>&1 &); sleep 1
mkdir -p $E/videos/old; mv $E/videos/*.mp4 $E/videos/old/ 2>/dev/null
(cd $E && DISPLAY=:1 QT_QPA_PLATFORM=xcb ./v29/squashfs-root/AppRun -statefile $E/sstates/$STATE.p2s -- $ISO > pcsx2.log 2>&1 &)
sleep 30; $X Return; sleep 2; $X F10; sleep 1
$X Up 3 Right 1 Up 4; $X c; sleep 10; $E/snap.sh trig_$N
