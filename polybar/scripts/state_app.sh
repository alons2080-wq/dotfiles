#!/bin/bash

ICON="$1"
CLASS="$2"

if [ -z "$ICON" ] || [ -z "$CLASS" ]; then
    echo "state_app.sh: usage: state_app.sh <icon> <window_class>" >&2
    exit 1
fi

COUNT=$(wmctrl -lx | grep -i "$CLASS" | grep -v "desktop" | wc -l)

if [ "$COUNT" -gt 0 ]; then
    echo "$ICON ●$COUNT"
else
    echo "$ICON"
fi
