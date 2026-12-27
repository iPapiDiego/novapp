#!/bin/bash
# Quita las apps (tus ajustes se conservan).
cd "$(dirname "$(readlink -f "$0")")"
exec ./instalar.py quitar "$@"
