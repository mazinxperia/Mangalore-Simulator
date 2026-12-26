#!/bin/bash
# one worker for everything that goes into Unreal: runs the lines of a list one after the other (python mrun.py <line>); new lines may be added at the end at any time; the line STOP ends it. args: <list> <log> [<log to wait for> <word>]
cd "$(dirname "$0")"; Q="$1"; L="$2"; touch "$Q"; n=1
[ -n "$3" ] && until grep -q "$4" "$3" 2>/dev/null; do sleep 3; done
while true; do
  c=$(wc -l < "$Q"); if [ "$n" -gt "$c" ]; then sleep 2; continue; fi
  l=$(sed -n "${n}p" "$Q" | tr -d '\r'); n=$((n+1)); [ -z "$l" ] && continue; [ "$l" = STOP ] && break
  echo "== $l $(date +%H:%M:%S)" >> "$L"
  case "$l" in say\ *) echo "${l#say }" >> "$L";; sh\ *) bash ${l#sh } 2>&1 | cut -c1-1500 >> "$L";; *) python mrun.py $l 2>&1 | cut -c1-1500 >> "$L";; esac
done
echo QUEUESTOP >> "$L"
