#!/bin/bash

source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

APP_CMD="$1"
CLASS="$2"

toggle_window "$CLASS" "$APP_CMD"
