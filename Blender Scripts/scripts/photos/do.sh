#!/bin/bash
# gives one step to the open Blender and waits for the answer. args: <file.py> [seconds]
W="/c/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/scripts/photos/work/live"; n="$(date +%s%N)_$(basename "$1")"; cp "$1" "$W/in/$n.part"; mv "$W/in/$n.part" "$W/in/$n"
for i in $(seq 1 $((${2:-100}*2))); do [ -f "$W/out/$n.txt" ] && { cat "$W/out/$n.txt"; exit; }; sleep .5; done; echo "STILL WORKING $n"
