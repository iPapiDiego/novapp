#!/usr/bin/python3 -I
# Instala las apps solo para tu usuario:  ./instalar.py [app...]   ·   ./instalar.py quitar [app...]
import os, sys

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)
from cachyapps.launcher.instalador import main

sys.exit(main(REPO, sys.argv[1:]))
