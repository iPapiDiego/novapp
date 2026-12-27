<div align="center">

<img src="iconos/cachy-launcher.svg" width="96" alt="">

# Novapp

**Usa Linux sin pelearte con comandos.**

Apps sencillas y bonitas para tu sonido, tu equipo, tus juegos, Proton y tus luces.<br>
Hechas para **CachyOS + KDE Plasma** · Código abierto

<img src="capturas/launcher.png" width="720" alt="Novapp: el centro desde donde se instala todo">

</div>

## 🚀 Instalar en 3 pasos

1. Arriba en esta página, pulsa **Code → Download ZIP**.
2. Descomprime el archivo.
3. Haz doble clic en **Instalar**.

Se abre **Novapp**. Elige las apps que quieras y pulsa **Instalar**.
Si falta algún programa, te avisa y el sistema te pide tu contraseña.

## ✨ Las apps

### 🎧 Audio
Calidad, volumen y latencia de tus auriculares y tu micrófono, con el sonido en vivo.

<img src="capturas/audio.png" width="720" alt="App Audio">

### 📊 Recursos
Procesador, memoria, gráfica, discos, red y programas abiertos, todo de un vistazo.

<img src="capturas/recursos.png" width="720" alt="App Recursos">

### 🎮 MangoHud
Elige qué ves en pantalla mientras juegas y míralo antes de guardar.

<img src="capturas/mangohud.png" width="720" alt="App MangoHud">

### 🌈 Luces
Colores y efectos para todo tu equipo, con ambientes y horarios.

<img src="capturas/luces.png" width="720" alt="App Luces">

### 🚀 Proton
Instala y actualiza GE-Proton, Proton-CachyOS y DW-Proton para Steam, ve qué juego usa cada uno y lee las notas de cada versión.

<img src="capturas/proton.png" width="720" alt="App Proton">

## 🔄 Actualizar y quitar

Todo desde **Novapp**: busca novedades al abrirse, **Actualizar todo** las instala
y **Quitar** elimina la app que ya no quieras. Tus ajustes se conservan.

## 💡 Bueno saberlo

- De momento se han probado en **un solo equipo** (CPU AMD, gráfica NVIDIA).
- La gráfica en Recursos y la temperatura de GPU en Luces solo funcionan con NVIDIA.
- Al cambiar la calidad en Audio, el sonido se corta unos segundos.
- Luces usa OpenRGB y escribe en tu hardware: úsala bajo tu responsabilidad.
  Para RAM y placa puede hacer falta el módulo `i2c-dev`.
- Las fotos de los aparatos no vienen incluidas: clic derecho en una tarjeta para poner la tuya.

## ❤️ Nuestra filosofía

- **Para las personas:** nada de comandos para usarlo.
- **Ligeras y fluidas:** gastan poco.
- **Sin romper nada:** piden permiso antes de cambiar el sistema.
- **Abiertas:** léelas, cámbialas y compártelas.

## 🛠️ Para quien programa

```bash
git clone https://github.com/iPapiDiego/novapp.git
cd novapp
./install.sh            # todo · ./install.sh audio luces · ./uninstall.sh
```

Antes de tocar el código, lee [`CLAUDE.md`](CLAUDE.md): son las reglas del proyecto.

**Lo que viene:** más apps y más distros.

## Licencia

[MIT](LICENSE). OpenRGB y MangoHud son proyectos aparte, con sus propias licencias.
