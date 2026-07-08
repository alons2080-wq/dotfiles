#!/bin/bash

if ! command -v polybar >/dev/null 2>&1; then
    echo "launch.sh: polybar is not installed or not in PATH" >&2
    exit 1
fi

# Stop any running instances (ignore "no process found" from killall)
killall polybar 2>/dev/null

while pgrep -x polybar >/dev/null; do sleep 1; done

polybar main &
polybar_pid=$!

# Give polybar a moment to start, then confirm it is actually running
sleep 1
if ! kill -0 "$polybar_pid" 2>/dev/null; then
    echo "launch.sh: polybar exited immediately after launch" >&2
    exit 1
fi

