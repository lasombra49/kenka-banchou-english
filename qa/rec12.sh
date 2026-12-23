#!/bin/bash
cd /home/claude/emu; export KB_CRC=BB39CE9F
bash runscene.sh $1 /home/claude/w/v12.iso gate; sleep $2; python3 xkey.py :1 F10; sleep 5; cp "$(ls videos/*.mp4 | head -1)" v12_$1.mp4; pkill -f squashfs-root/AppRun; echo done $1; ffprobe -v error -show_entries format=duration -of csv=p=0 v12_$1.mp4
