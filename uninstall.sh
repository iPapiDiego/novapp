#!/bin/bash
# Manda a la papelera lo que puso install.sh. Tus ajustes y perfiles se conservan.
cd "$(dirname "$(readlink -f "$0")")"
systemctl --user disable --now luces.service luces-reanudar.service luces-arranque.service 2>/dev/null
quita() { [ -e "$1" ] && gio trash "$1"; }
for f in apps/*; do quita "$HOME/.local/bin/$(basename "$f")"; done
for f in lib/*.py; do quita "$HOME/.local/share/luces/$(basename "$f")"; done
for f in iconos/*.svg; do quita "$HOME/.local/share/icons/hicolor/scalable/apps/$(basename "$f")"; done
for f in servicios/*; do quita "$HOME/.config/systemd/user/$(basename "$f")"; done
for f in desktop/*; do quita "$HOME/.local/share/applications/$(basename "$f")"; done
systemctl --user daemon-reload
echo "Desinstalado."
