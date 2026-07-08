#!/bin/bash

source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

APP=$1

choice=$(printf '%s\n' "Abrir nueva ventana" "Cerrar aplicación" "Mostrar ventanas" | rofi_menu "$APP")

case "$choice" in
  "Abrir nueva ventana") launch_app "$APP" ;;
  "Cerrar aplicación") pkill -f "$APP" ;;
  "Mostrar ventanas") wmctrl -lx | grep -i "$APP" ;;
esac
