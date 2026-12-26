#!/bin/bash
# starts Unreal (minimized, small level) and then works through a list. args: <list> <log>
cd "$(dirname "$0")"; rm -f "$2"; bash mstart.sh nolevel >> "$2" 2>&1; bash uq.sh "$1" "$2"
