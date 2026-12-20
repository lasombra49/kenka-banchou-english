#!/bin/bash
# snap.sh name [keys...] : press keys (via xkey) then screenshot (half size)
n=$1; shift; [ $# -gt 0 ] && python3 /home/claude/emu/xkey.py :1 "$@"; import -display :1 -window root -crop 1050x660+0+0 -resize 60% /home/claude/emu/$n.png
