#!/bin/bash
# waits for a picture that Blender is making. args: <file> [seconds]
t0=$(date +%s); while [ $(( $(date +%s) - t0 )) -lt ${2:-150} ]; do if [ -f "$1" ] && [ $(( $(date +%s) - $(stat -c %Y "$1") )) -ge 2 ]; then echo "ready after $(( $(date +%s) - t0 )) s"; exit; fi; sleep 1; done; echo "NOT READY"
