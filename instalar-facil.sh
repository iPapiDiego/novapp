#!/bin/bash
# Instalación con doble clic (la lanza «Instalar.desktop»): sin escribir comandos.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
titulo="Novapp"
fallo() { kdialog --title "$titulo" --error "$1"; exit 1; }

faltan=()
for p in python pyside6 git; do pacman -Q "$p" >/dev/null 2>&1 || faltan+=("$p"); done
if [ ${#faltan[@]} -gt 0 ]; then
  kdialog --title "$titulo" --yesno "Antes hay que instalar: ${faltan[*]}.\nEl sistema te pedirá tu contraseña. ¿Seguir?" || exit 0
  pkexec pacman -S --needed --noconfirm "${faltan[@]}" || fallo "No se pudo instalar. Actualiza tu sistema e inténtalo otra vez."
fi

# si se descargó como ZIP no puede actualizarse: se baja la copia que sí puede
if [ ! -d .git ]; then
  copia="$HOME/.local/share/cachyos-apps/repo"
  [ -d "$copia/.git" ] || git clone -q https://github.com/iPapiDiego/novapp.git "$copia" \
    || fallo "No pude descargar las apps. Revisa tu conexión."
  cd "$copia" || exit 1
fi

./instalar.py launcher || fallo "No se pudo instalar."
exec "$HOME/.local/bin/cachy-launcher"
