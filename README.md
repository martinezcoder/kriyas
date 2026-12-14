# Guías ilustradas de Kundalini Yoga

Proyecto para preparar e impartir clases en español con láminas A4, fichas docentes y referencias de práctica, anatomía y evidencia. Al abrir un chat en esta carpeta basta con indicar el enlace de YouTube de una clase. `AGENTS.md` conserva el flujo y los criterios acordados.

## Primera guía

`kriyas/relajar-espalda-baja/` contiene la transcripción exportada, la cronología contrastada, los datos editables, la bibliografía y el PDF. La procedencia se conserva en `source.json`. Las fichas y los tiempos se editan en `kriya.json`, y el registro editorial vive en `corrections.md`.

## Configuración y comandos

Requiere Python 3.11 o posterior. El paquete declara ReportLab para maquetar, Pillow para ajustar las imágenes al recuadro y pypdf para comprobar tamaño, folios y enlaces. Poppler (`pdftoppm`) permite la revisión visual. No hace falta configurar una API de pago. Si Codex expone un Python con estas dependencias, puede usarse con `PYTHONPATH=src` y `python -m kriya_guides`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/kriya-guides transcript kriyas/relajar-espalda-baja
.venv/bin/kriya-guides check kriyas/relajar-espalda-baja
.venv/bin/python -m kriya_guides.book
```

El proyecto incluye las tipografías DejaVu y su licencia en `assets/fonts/`. Para la revisión, imprime a tamaño real o renderiza todas las páginas con `pdftoppm -r 120 -png`.

## Libro y guías compactas

`libro/indice.json` contiene el orden de lectura, los recuadros comunes de cada capítulo y los ajustes de edición. Cada `laminas.json` reúne las figuras, el tiempo, las instrucciones para el alumnado y el aliento de cada ejercicio. La lista `origen` conserva la relación con los recuadros de partida. El primer cuadro usa `apertura` y el último `cierre` de `libro/apertura_cierre.json`; añade a esos cuadros las variantes de la clase. `libro/practicas_comunes.json` contiene la explicación general de Savasana y de la torsión de regreso.

El comando publica `libro/output/Libro_de_Kriyas_A4.pdf` y una guía A4 individual por kriya. Tras la introducción se imprimen las láminas de práctica con dibujos de línea negra sobre fondo blanco. Cada recuadro agrupa las fases de un ejercicio. Las fichas docentes llevan mapas musculares en color y se enlazan desde las láminas. Ambas secciones usan una rejilla 2 × 2 y su última página contiene los recuadros que falten. Savasana y la torsión de una rodilla cruzada se resumen en la secuencia y se desarrollan al principio del libro. `--solo-libro` permite regenerar únicamente el volumen. Para revisar una guía registrada, usa `kriya-guides validate <carpeta>`.

Tras validar una nueva kriya, crea un commit con la guía y la actualización del libro, súbelo a `origin/main` y verifica la publicación. [Repositorio en GitHub](https://github.com/martinezcoder/kriyas)

## Organización y decisiones

- `src/kriya_guides/transcription.py` analiza un archivo capturado por el navegador. Conserva el texto bruto y señala intervalos entre marcas para inspección, sin asumir que todos contienen habla.
- `model.py` verifica los documentos JSON, referencias, fases anatómicas y metadatos de las figuras.
- `rendering.py` aplica una plantilla común. ReportLab permite fijar la rejilla A4, insertar enlaces y distribuir fichas con longitud variable con el Python ya disponible. Typst implicaría una instalación adicional y HTML/CSS necesitaría un navegador de impresión y verificación de estilos.
- `validation.py` verifica orden y recuento de recuadros por página, destinos de las fichas, folios, A4 y presencia de los enlaces de bibliografía. La revisión de fuentes, anatomía e imágenes se hace con criterio editorial.
- `assets/poses/catalog.json` relaciona identificadores de variantes con imágenes. Una variante especular apunta al mismo archivo y el motor la refleja al colocarla. Se reutiliza solo en ejercicios bilaterales simétricos.
- `references/` conserva el prompt inicial, la guía A4 de Equilibrio de la pelvis y el ejemplo anatómico de Paschimottanasana. La maqueta de la primera edición toma Equilibrio de la pelvis como referencia disponible. El archivo The Brain Doctor citado en el prompt queda como referencia cuando se incorpore.

La obtención y el contraste de la clase se realizan en Codex, con Chrome local si está conectado y el navegador integrado como alternativa. La generación de ilustraciones usa la herramienta integrada y guarda imágenes revisadas en el catálogo. En esta primera versión `AGENTS.md` basta para iniciar el flujo en cada chat del proyecto. Una skill dedicada tendría sentido si se reutiliza el mismo procedimiento fuera de este proyecto o se incorporan más rutinas operativas.

## Correcciones e imágenes anatómicas

Cambia el JSON de la ficha y las figuras afectadas, conserva el identificador de las posturas equivalentes y asigna uno nuevo si la variante cambia. Registra el ajuste y vuelve a generar el PDF completo.

Cada ficha incluye una ilustración muscular dentro de su celda. En `figuras_anatomicas`, un mapa contiene un `pie` y uno o dos `paneles`. Cada panel identifica la `pose` del catálogo, la `fase` y los `musculos`. Cada músculo tiene nombre, función, marca y trazos `[x1, y1, x2, y2, ancho]` en píxeles de la figura base, desde la esquina superior izquierda. `proyeccion` marca con un contorno discontinuo los músculos profundos u ocultos. `mapas_musculares_por_ficha` activa la comprobación de cobertura de todas las fichas.

Las funciones `motor`, `sinergista`, `estabilizador` y `elongación` corresponden al rojo suave, naranja, azul y verde. Cuando un músculo cambia de función según la fase, identifícalo en paneles separados. También se admiten ilustraciones terminadas con `archivo` relativo a la carpeta de la kriya, `pie` y `etiquetas` que indican `musculo` y `funcion`.

## Ediciones anatómicas de guías en PDF

Las carpetas de Autoajuste de la columna, Nabhi Kriya para la digestión y The Brain Doctor contienen el PDF de partida, los datos editables de las fichas y la bibliografía añadida. El comando usa el catálogo de posturas y prepara en `fuentes/` el PDF anatómico del que se incorporan las páginas iniciales y la bibliografía. Para imprimir, usa la guía individual de `output/` o el capítulo del libro.

```sh
PYTHONPATH=src python3 -m kriya_guides.anatomy_edition kriyas/autoajuste-de-la-columna
PYTHONPATH=src python3 -m kriya_guides.anatomy_edition kriyas/nabhi-kriya-para-la-digestion
PYTHONPATH=src python3 -m kriya_guides.anatomy_edition kriyas/the-brain-doctor
```
