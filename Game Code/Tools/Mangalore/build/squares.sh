#!/bin/bash
# the city squares after a change of the lists: cuts them again and makes only the changed ones, no window. args: <scratch> [workers=4] [all]
cd "$(dirname "$0")"; S="$1"; W="${2:-4}"; PY="/d/AI Models/programs/py/Scripts/python"; "$PY" a132_squares.py "D:/AI Models/programs/py/Lib/site-packages" | tail -2; "$PY" squares_prep.py $W $3
for i in $(seq 0 $((W-1))); do MG_PART=$i bash cmdlet.sh u132_squares.py "$S/sq_$i.log" & done; wait; for i in $(seq 0 $((W-1))); do grep -a "MGX DONE\|Traceback\|NO LEVEL\|NOT SAVED\|^exit" "$S/sq_$i.log" | cut -c1-300 | tail -4; done; "$PY" squares_prep.py $W | sed 's/^/after: /'
