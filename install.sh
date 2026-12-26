#!/bin/bash
# Instala las cuatro apps solo para tu usuario (no usa root). Lo que ya exista se respalda.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
faltan=()
for p in python pyside6 python-psutil python-numpy openrgb mangohud vulkan-tools libpulse pavucontrol inter-font pacman-contrib; do
  pacman -Q "$p" >/dev/null 2>&1 || faltan+=("$p")
done
if [ ${#faltan[@]} -gt 0 ]; then
  echo "Faltan paquetes. Instálalos y vuelve a ejecutar esto:"
  echo "  sudo pacman -S ${faltan[*]}"
  exit 1
fi
marca=$(date +%Y%m%d-%H%M%S)
pon() {  # origen destino permisos
  [ -e "$2" ] && ! cmp -s "$1" "$2" && cp -a "$2" "$2.bak-$marca"
  install -D -m "$3" "$1" "$2"
}
for f in apps/*; do pon "$f" "$HOME/.local/bin/$(basename "$f")" 755; done
for f in lib/*.py; do pon "$f" "$HOME/.local/share/luces/$(basename "$f")" 644; done
for f in iconos/*.svg; do pon "$f" "$HOME/.local/share/icons/hicolor/scalable/apps/$(basename "$f")" 644; done
for f in servicios/*; do pon "$f" "$HOME/.config/systemd/user/$(basename "$f")" 644; done
mkdir -p "$HOME/.local/share/applications"
for f in desktop/*.desktop; do sed "s|@HOME@|$HOME|g" "$f" > "$HOME/.local/share/applications/$(basename "$f")"; done
systemctl --user daemon-reload
systemctl --user enable --now luces.service luces-reanudar.service
systemctl --user enable luces-arranque.service
kbuildsycoca6 >/dev/null 2>&1 || true
echo "Listo. Busca Audio, Recursos, MangoHud y Luces en el menú."
