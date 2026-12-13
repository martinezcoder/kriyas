# Proyecto: Guías ilustradas de Kundalini Yoga

Quiero crear un proyecto para generar guías profesionales e ilustradas de kriyas de Kundalini Yoga en español, destinadas a la preparación e impartición de mis clases de yoga.

El objetivo final es que pueda proporcionarte únicamente un enlace de YouTube y que seas capaz de analizar la clase completa y generar una guía en PDF A4 lista para imprimir.

No quiero que este proyecto se limite a generar un PDF puntual. Quiero construir un sistema reutilizable, mantenible y escalable, que incorpore progresivamente las correcciones y mejoras que vayamos realizando.

## 1. Instrucciones permanentes del proyecto

Crea un archivo `AGENTS.md` en la raíz del proyecto que recoja todas las instrucciones, convenciones, requisitos de diseño y procedimientos descritos en este documento.

Cuando te proporcione un enlace de YouTube, debes interpretar automáticamente que quiero generar la guía correspondiente, salvo que indique expresamente lo contrario.

No me pidas confirmación para comenzar.

Conserva las correcciones que hagamos durante el desarrollo para evitar repetir errores en futuras guías.

## 2. Obtención de la transcripción de YouTube

Uno de los problemas que quiero solucionar es que las herramientas de navegación remota de ChatGPT no siempre consiguen acceder a YouTube.

Por ello, utiliza preferentemente mi navegador Chrome local, mediante la integración de navegador disponible en Codex, para acceder a los vídeos desde mi propia conexión a Internet.

El procedimiento manual que funciona actualmente es:

1. Abrir el enlace de YouTube.
2. Pulsar «Más» en la descripción del vídeo.
3. Desplazarse hacia abajo hasta el apartado «Transcripción», que habitualmente aparece después del apartado «Música».
4. Pulsar «Mostrar transcripción».
5. Extraer la transcripción completa, conservando todas las marcas de tiempo.

Comprueba que has obtenido la transcripción completa y que no faltan segmentos por problemas de desplazamiento o carga dinámica.

Guarda la transcripción original sin modificar.

Si existe una alternativa más fiable mediante herramientas locales, como Python, Playwright o bibliotecas específicas de YouTube, puedes evaluarla. Prioriza soluciones mantenibles y evita depender innecesariamente de servicios externos.

No des por hecho que la transcripción no está disponible simplemente porque falle una petición HTTP.

## 3. Análisis de la clase

Lee la transcripción completa e identifica:

- Nombre de la kriya.
- Propósito de la práctica.
- Apertura y mantras iniciales.
- Ejercicios de calentamiento.
- Serie principal de la kriya.
- Posturas y movimientos.
- Variantes de las posturas.
- Respiraciones.
- Duración de cada ejercicio.
- Número de repeticiones.
- Mudras.
- Bandhas.
- Mantras.
- Pausas entre ejercicios.
- Meditación.
- Relajación.
- Cierre de la clase.

Respeta escrupulosamente el orden de la práctica.

Cuando sea posible, utiliza también fotogramas del vídeo como referencia para verificar las posturas, especialmente cuando la transcripción no describa suficientemente la posición del cuerpo.

No inventes posturas, movimientos, respiraciones ni tiempos.

Si un tiempo es estimado a partir de las marcas temporales, indícalo mediante el símbolo ≈.

Distingue claramente entre la kriya tradicional y los ejercicios de preparación o las variantes que se hayan incorporado a la clase.

Contrasta el nombre y la secuencia con fuentes fiables de la tradición del Kundalini Yoga.

## 4. Redacción de las guías

La guía debe estar redactada íntegramente en español, como un manual profesional de yoga destinado a imprimirse.

No quiero una transcripción resumida ni un comentario sobre el vídeo.

Evita mencionar en el contenido de la guía:

- YouTube.
- El vídeo original.
- El canal.
- La persona que imparte la clase.
- La transcripción.
- El proceso de generación del documento.
- La inteligencia artificial.

Escribe directamente sobre la práctica y sobre cómo realizar los ejercicios.

Utiliza un lenguaje natural, preciso, pedagógico y profesional.

Los conceptos energéticos deben explicarse dentro del marco de la tradición yóguica, distinguiéndolos de los conocimientos anatómicos y de los efectos clínicos respaldados por evidencia científica.

## 5. Estructura obligatoria del PDF

### Primera página: introducción

Dedica una página completa a presentar la kriya.

Incluye:

- Título.
- Propósito de la práctica.
- Contexto dentro del Kundalini Yoga.
- Beneficios potenciales.
- Enfoque energético.
- Recorrido general de la sesión.
- Relación entre movimiento, respiración, atención y mantra.
- Precauciones relevantes.

Redacta varios párrafos con subtítulos breves.

Puedes añadir un recuadro discreto para explicar algún concepto especialmente relevante, como prana, apana, mulbandh, chakras o respiración de fuego.

### Láminas ilustradas

Después de la introducción, incluye las láminas de posturas.

Cada página completa debe tener exactamente:

- 4 columnas.
- 5 filas.
- 20 recuadros.

La numeración de las ilustraciones debe ser continua a lo largo de todas las páginas.

Cada recuadro debe incluir:

- Número de la ilustración.
- Fase de la práctica.
- Nombre de la postura o ejercicio.
- Ilustración de cuerpo entero.
- Duración o repeticiones.
- Instrucciones breves.
- Respiración correspondiente.

Cuando un ejercicio dinámico necesite varias imágenes, representa sus diferentes fases mediante recuadros independientes.

Utiliza las letras A, B, C y D cuando corresponda para identificar las fases de un mismo movimiento.

Deja claro cuándo varias ilustraciones pertenecen al mismo ejercicio y comparten el mismo tiempo, para evitar que se interpreten como ejercicios independientes.

En la última lámina, dibuja únicamente los recuadros necesarios. El resto de la página debe permanecer en blanco.

### Posturas y ejercicios

Después de todas las láminas, desarrolla las fichas explicativas siguiendo el mismo orden y numeración.

Cada ficha debe tener dos apartados diferenciados:

**Enfoque energético**

Explica la respiración, la atención, la intención del movimiento y su significado dentro de la tradición del Kundalini Yoga.

**Enfoque anatómico**

Explica:

- Articulaciones implicadas.
- Grupos musculares principales.
- Movilidad.
- Estabilidad.
- Fuerza.
- Coordinación.
- Función biomecánica.
- Precauciones y adaptaciones cuando sean pertinentes.

No atribuyas a una postura efectos médicos o energéticos específicos sin una base suficiente.

Identifica como interpretaciones biomecánicas aquellas explicaciones que se deduzcan del movimiento y no estén descritas expresamente en las fuentes.

### Referencias bibliográficas

Finaliza el documento con referencias numeradas y enlaces a fuentes fiables sobre:

- Kundalini Yoga.
- Tradición yóguica.
- Anatomía.
- Biomecánica.
- Respiración.
- Evidencia científica relevante.

Relaciona las referencias bibliográficas con las citas numeradas del documento.

No inventes referencias.

## 6. Diseño visual

Utiliza como referencia principal el documento `The_Brain_Doctor_Guia_A4.pdf`.

Mantén su estética y organización visual.

Características obligatorias:

- Formato A4 vertical.
- Fondo blanco.
- Márgenes adecuados para impresión.
- Títulos con tipografía serif.
- Texto limpio y legible.
- Acentos de color verde salvia.
- Diseño sobrio, natural y profesional.
- Numeración de páginas.
- Líneas y bordes discretos.
- Ausencia de elementos decorativos innecesarios.

La guía debe parecer parte de una colección editorial homogénea, de modo que todas las kriyas compartan una identidad visual.

## 7. Ilustraciones

Las ilustraciones son una parte fundamental del proyecto.

Deben representar figuras humanas con:

- Anatomía natural y proporcionada.
- Camiseta verde salvia.
- Pantalón gris oscuro.
- Pies descalzos.
- Líneas finas.
- Sombras suaves.
- Fondo blanco o transparente.
- Estética de ilustración anatómica editorial.

Evita figuras esquemáticas de palitos, muñecos desproporcionados o imágenes con errores anatómicos.

Utiliza el ángulo que mejor permita comprender cada postura.

Comprueba especialmente:

- Posición de las manos.
- Orientación de las palmas.
- Flexión y extensión de los codos.
- Rotación de los brazos.
- Apoyos en el suelo.
- Orientación de la pelvis.
- Curvatura de la columna.
- Posición cervical.
- Posición de los pies.
- Dirección del movimiento.
- Simetría o asimetría de las extremidades.

Si una postura tiene dos lados y es necesario representarlos para comprender el ejercicio, crea ilustraciones independientes.

Cuando te proporcione capturas de pantalla de una postura, utilízalas como referencia para corregir su representación.

No sustituyas automáticamente una variante por la versión convencional de una asana.

Evalúa qué herramientas de generación de imágenes tienes realmente disponibles. Si necesitas integrar un servicio externo de generación de imágenes, explícame las alternativas, sus requisitos y sus costes antes de introducir una dependencia.

## 8. Biblioteca reutilizable de posturas

Quiero que construyas una biblioteca de ilustraciones reutilizables.

Por ejemplo:

- Sukhasana.
- Tadasana.
- Balasana.
- Adho Mukha Svanasana.
- Bhujangasana.
- Marjaryasana.
- Bitilasana.
- Baddha Konasana.
- Paschimottanasana.
- Sarvangasana.
- Savasana.
- Mudra de oración.
- Círculos sufíes.
- Flexiones espinales.
- Giros espinales.
- Saludo al sol.

Cada postura debería tener un identificador estable y metadatos que permitan identificar sus variantes.

No regeneres una ilustración si ya existe una equivalente, correcta y aprobada.

Las correcciones de una ilustración deben poder aprovecharse en futuras guías.

Sin embargo, no sobrescribas una postura válida cuando una nueva kriya requiera una variante diferente.

## 9. Arquitectura del proyecto

Diseña una arquitectura sencilla, modular y escalable.

Separa claramente las responsabilidades de:

- Obtención de transcripciones.
- Análisis de las clases.
- Representación estructurada de las kriyas.
- Gestión de fuentes bibliográficas.
- Biblioteca de posturas.
- Generación de ilustraciones.
- Plantillas de diseño.
- Generación de PDF.
- Validación de documentos.
- Correcciones y personalizaciones.

Como propuesta inicial, considera una estructura similar a:

```text
kundalini-kriya-guides/
├── AGENTS.md
├── README.md
├── pyproject.toml
├── references/
│   ├── The_Brain_Doctor_Guia_A4.pdf
│   └── Prompt_Guias_Kriya_A4.md
├── docs/
├── skills/
├── src/
│   ├── transcription/
│   ├── analysis/
│   ├── illustrations/
│   ├── rendering/
│   └── validation/
├── assets/
│   ├── poses/
│   ├── fonts/
│   └── styles/
├── templates/
├── kriyas/
│   └── <kriya-name>/
│       ├── source.yaml
│       ├── transcript.md
│       ├── kriya.yaml
│       ├── references.yaml
│       ├── corrections.md
│       ├── illustrations/
│       └── output/
└── tests/
```

Puedes modificar esta estructura si encuentras una alternativa mejor fundamentada.

Utiliza buenas prácticas de programación, evitando duplicación de código y dependencias innecesarias.

Prefiero Python para la automatización y generación de documentos, siempre que resulte adecuado.

Evalúa herramientas como ReportLab, Typst o HTML/CSS con generación de PDF. Elige la que permita reproducir con mayor fidelidad el documento de referencia y facilite el mantenimiento.

Separa el contenido de las kriyas de su presentación visual.

Representa los ejercicios mediante datos estructurados, preferiblemente YAML o JSON, para que puedan corregirse sin modificar el motor de generación de PDF.

## 10. Correcciones posteriores

El flujo de trabajo debe permitir que, tras recibir una guía, pueda indicarte correcciones como:

- En la ilustración 6, las manos deben estar sobre las piernas.
- En la ilustración 10, cambia la orientación de las palmas.
- En el ejercicio 16, la cabeza puede caer hacia atrás si no existe un problema cervical.
- El ejercicio 18 tiene una extensión de columna más pronunciada.
- Sustituye los ejercicios 21 y 22 por una vuelta completa de saludo al sol, representada mediante Tadasana y Adho Mukha Svanasana.
- Añade una postura de mariposa.
- Divide un ejercicio en cuatro fases.
- Especifica tres respiraciones profundas antes de cambiar de lado.

Estas correcciones son ejemplos reales del tipo de ajustes que realizo habitualmente.

No interpretes estos ejemplos como modificaciones obligatorias para todas las kriyas.

Las correcciones deben aplicarse únicamente a los elementos indicados, conservando el resto del documento.

Actualiza tanto los datos estructurados como las ilustraciones correspondientes.

Regenera el PDF completo manteniendo su coherencia visual, numeración y referencias.

## 11. Validación y control de calidad

Antes de entregar cualquier PDF:

1. Renderiza todas sus páginas como imágenes.
2. Revisa visualmente todas las páginas.
3. Comprueba el formato A4 vertical.
4. Comprueba que no hay textos recortados ni solapamientos.
5. Comprueba que las ilustraciones son legibles.
6. Comprueba la numeración continua.
7. Comprueba la correspondencia entre ilustraciones y fichas explicativas.
8. Comprueba los tiempos y respiraciones.
9. Comprueba que las láminas completas contienen 20 recuadros.
10. Comprueba que la última lámina no contiene recuadros vacíos innecesarios.
11. Comprueba las referencias bibliográficas.
12. Comprueba que las modificaciones solicitadas no han alterado elementos ajenos a ellas.

Automatiza las validaciones que puedan realizarse mediante código y complementa las comprobaciones automáticas con revisión visual.

No entregues un PDF como terminado si sabes que contiene errores importantes.

## 12. Automatización mediante skills

Evalúa la creación de una skill personalizada de Codex para encapsular el flujo de generación de guías.

El objetivo es que, una vez configurado el proyecto, pueda proporcionar simplemente un enlace como este:

https://www.youtube.com/watch?v=meA4GmjpS1A

Y que ejecutes automáticamente el flujo completo:

1. Obtener la transcripción.
2. Analizar la clase.
3. Contrastar las fuentes.
4. Estructurar los ejercicios.
5. Identificar las ilustraciones necesarias.
6. Reutilizar las ilustraciones existentes.
7. Generar las ilustraciones nuevas.
8. Maquetar el documento.
9. Validar el PDF.
10. Entregar el resultado.

Si algún paso requiere mi intervención, explícame exactamente qué necesito hacer y por qué.

## 13. Primera tarea

Comienza inicializando este proyecto.

Antes de implementar componentes:

- Revisa los documentos de referencia que te he proporcionado.
- Comprueba las capacidades disponibles en tu entorno.
- Comprueba el acceso a mi navegador local.
- Identifica las herramientas de generación de imágenes disponibles.
- Determina las dependencias necesarias.
- Establece la arquitectura inicial.
- Crea el archivo `AGENTS.md`.
- Documenta las decisiones técnicas en el repositorio.

Desarrolla el sistema de forma incremental, verificando el funcionamiento de cada componente.

Utiliza como primera prueba real la siguiente clase de Kundalini Yoga:

https://www.youtube.com/watch?v=meA4GmjpS1A

Corresponde a una kriya para relajar la espalda baja.

El primer hito será conseguir la transcripción completa utilizando mi navegador local.

Una vez conseguido, continúa con el desarrollo del sistema y la generación de la primera guía.

No te limites a proponer una arquitectura: trabaja directamente sobre los archivos del proyecto.