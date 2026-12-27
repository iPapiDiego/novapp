#!/bin/bash
# Instala lo mínimo que falte y las apps.  ./install.sh [launcher|audio|recursos|mangohud|luces]
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
faltan=()
for p in python pyside6 git; do pacman -Q "$p" >/dev/null 2>&1 || faltan+=("$p"); done
if [ ${#faltan[@]} -gt 0 ]; then
  echo "Faltan paquetes. Instálalos y vuelve a ejecutar esto:"
  echo "  sudo pacman -S ${faltan[*]}"
  exit 1
fi
./instalar.py "$@"
