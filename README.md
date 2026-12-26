# Apps para CachyOS + KDE

Cuatro apps pequeñas con el mismo estilo oscuro.

| App | Para qué |
|---|---|
| **Audio** | Calidad (bits y frecuencia), volumen y latencia de tu salida y micrófono |
| **Recursos** | CPU, memoria, GPU, discos, red y procesos en vivo |
| **MangoHud** | Elegir qué muestra el HUD de tus juegos, con vista previa |
| **Luces** | Color, efectos, ambientes y automatizaciones RGB (usa OpenRGB) |

## Instalar

```bash
git clone https://github.com/iPapiDiego/cachyos-apps.git
cd cachyos-apps
./install.sh
```

Si faltan paquetes, el instalador te dice el comando. Para quitarlas: `./uninstall.sh`.

## Qué esperar en otro equipo

- Probado en **un solo equipo**: CachyOS, KDE Plasma 6 (Wayland), CPU AMD y GPU NVIDIA.
- La gráfica en **Recursos** y la temperatura de GPU en **Luces** solo funcionan con NVIDIA.
- **Audio** usa tus dispositivos predeterminados (se leen al abrir). Aplicar reinicia el sonido unos segundos.
- **Luces** depende de lo que OpenRGB detecte. Para RAM y placa puede hacer falta el módulo `i2c-dev`
  (ver la documentación de OpenRGB). Úsalo bajo tu responsabilidad: escribe en tu hardware.
- Las fotos de los aparatos no vienen incluidas: clic derecho en una tarjeta para poner la tuya.
- Para aplicar luces al encender, guarda un perfil y pulsa **Usar al encender**.

## Licencia

MIT. OpenRGB y MangoHud son proyectos aparte, con sus propias licencias; aquí no se incluye su código.
