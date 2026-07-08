#!/bin/bash
# Shared helpers for the polybar/rofi scripts.
#
# Source this file from another script with:
#     source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

# Find the first window id whose WM class matches (case-insensitive substring).
# Usage: find_window CLASS
find_window() {
    wmctrl -lx | awk -v cls="$1" 'tolower($3) ~ tolower(cls) {print $1; exit}'
}

# Count non-desktop windows whose WM class matches (case-insensitive substring).
# Usage: count_windows CLASS
count_windows() {
    wmctrl -lx | grep -i "$1" | grep -vc "desktop"
}

# Launch a command detached in the background.
# Usage: launch_app CMD [ARGS...]
launch_app() {
    "$@" &
}

# Toggle a window: launch the command if no window matches, minimize it if it
# is currently focused, otherwise raise/focus it.
# Usage: toggle_window CLASS CMD [ARGS...]
toggle_window() {
    local class="$1"
    shift

    local win
    win=$(find_window "$class")

    if [ -z "$win" ]; then
        launch_app "$@"
        return 0
    fi

    local active
    active=$(xdotool getactivewindow 2>/dev/null)

    if [ "$active" = "$win" ]; then
        xdotool windowminimize "$win"
    else
        wmctrl -ia "$win"
    fi
}

# Show a rofi dmenu prompt with the project's standard flags.
# Options are read from stdin; extra rofi args may be appended.
# Usage: printf '%s\n' "$OPTIONS" | rofi_menu PROMPT [EXTRA_ROFI_ARGS...]
rofi_menu() {
    local prompt="$1"
    shift
    rofi -dmenu -i -p "$prompt" "$@"
}
