#!/bin/bash
# rec.sh SCENE SECONDS : record one scene of the honorifics build -> hon_SCENE.mp4
cd /home/claude/emu; export KB_CRC=B4BD7137
bash runscene.sh $1 /home/claude/w/hon.iso gate_hon; sleep $2; python3 xkey.py :1 F10; sleep 5; cp "$(ls videos/*.mp4 | head -1)" hon_$1.mp4
