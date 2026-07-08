#!/bin/bash

APP=$1

choice=$(echo -e "Abrir nueva ventana\nCerrar aplicación\nMostrar ventanas" | rofi -dmenu -i -p "$APP")

case "$choice" in
  "Abrir nueva ventana") "$APP" & ;;
  "Cerrar aplicación")
    # Close only the matching windows instead of pkill -f, which matches the
    # entire command line and can terminate unrelated processes.
    wmctrl -lx | grep -i "$APP" | awk '{print $1}' | while read -r win; do
      wmctrl -ic "$win"
    done
    ;;
  "Mostrar ventanas") wmctrl -lx | grep -i "$APP" ;;
esac
