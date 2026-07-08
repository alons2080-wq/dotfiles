#!/bin/bash

source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

ICON="$1"
CLASS="$2"

COUNT=$(count_windows "$CLASS")

if [ "$COUNT" -gt 0 ]; then
    echo "$ICON ●$COUNT"
else
    echo "$ICON"
fi
