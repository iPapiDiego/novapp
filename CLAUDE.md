# Reglas del proyecto

Interfaces de escritorio que hacen más fácil usar Linux. Código abierto (MIT), pensadas para usuarios
sin experiencia. Hoy: CachyOS + KDE Plasma 6 (Wayland). Python 3 + PySide6.

## Código

- **Máximo 500 líneas por archivo.** Si crece, se divide por responsabilidad.
- **Nada repetido:** lo que usen dos apps (tema, colores, tarjetas, barra lateral, botones, gráficas,
  lectura y escritura de archivos) va en un paquete común de componentes.
- Separar **interfaz** y **lógica**: la lógica no importa Qt y se puede probar sola.
- Código limpio y corto: nombres claros en español, funciones pequeñas, comentarios solo para el porqué.
- Sin dependencias nuevas si la biblioteca estándar o PySide6 bastan.

Estructura:

```
bin/                 arranques cortos, uno por app
cachyapps/comun/     tema, estilo base, widgets, iconos, animaciones y archivos compartidos
cachyapps/<app>/     una carpeta por app (app.py es la ventana principal)
cachyapps/launcher/  Novapp; catalogo.py lista las apps y sus paquetes
instalar.py          lo que ejecutan install.sh y uninstall.sh
iconos/ desktop/ servicios/   lo que instala install.sh
```

Una app nueva: su carpeta, `bin/cachy-<app>`, `desktop/`, `iconos/` y una entrada en `catalogo.py`.

Para probar sin instalar: `python3 -c "from cachyapps.<app>.app import main; main()"` desde la raíz.

## Rendimiento

- En reposo, casi sin CPU: parar temporizadores y lecturas cuando la ventana no se ve.
- No bloquear la interfaz: procesos y tareas lentas van en segundo plano, con indicador de avance.
- Animaciones y gráficas solo donde aporten información; redibujar únicamente lo que cambió.
- Ningún servicio en segundo plano sin que el usuario lo active, y que se pueda apagar.

## No romper nada

- Respaldar antes de cambiar un archivo del usuario y ofrecer deshacer.
- Root solo cuando haga falta, con `pkexec` y explicando para qué. Nunca pedir contraseñas en la app.
- Si falta un programa o un aparato, avisar con un mensaje claro; no fallar en silencio ni cerrarse.
- Actualizar nunca borra ajustes, perfiles ni fotos del usuario.

## Para cualquier usuario

- Nada atado a un equipo: detectar aparatos, rutas, distro y GPU.
- Textos en español sencillo, sin jerga.
- El usuario nunca necesita la terminal: instalar, actualizar y quitar se hacen con botones.
- El icono común se elige según la distro (`ID` y `LOGO` de `/etc/os-release`), con uno propio de respaldo.
- Mismo estilo en todas las apps.
- Los textos usan la fuente del sistema: nunca fijar una familia en el código.

## Privacidad y licencias

- Nunca subir datos personales, rutas de un usuario, claves ni capturas con información privada.
- No incluir fotos de fabricantes, logos ajenos ni código con licencia incompatible con MIT.
- Sin telemetría.

## Antes de dar algo por hecho

- Abrir cada app afectada y comprobar que no hay errores; revisar la pantalla, no solo el código.
- Probar la lógica con datos simulados. No cambiar luces, audio ni configuración real sin avisar.
- Decir qué se probó y qué no. Actualizar el README si cambia cómo se usa.

## Estado actual

El proyecto y el centro de apps se llaman **Novapp** (por dentro, `launcher` y prefijo `cachy-`).

El código ya está repartido en `comun/` y una carpeta por app, sin archivos de más de 500 líneas.
El Novapp ya instala, abre, quita y actualiza, con el icono de la distro.
Pendiente: pruebas automáticas en el repositorio y probar en otro equipo la instalación de paquetes
y la actualización desde GitHub.
Quedan piezas parecidas entre apps (barra lateral, tarjetas) que conviene unificar al tocarlas.
