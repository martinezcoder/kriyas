# Guías ilustradas de Kundalini Yoga

Este proyecto prepara manuales para un instructor de yoga, en español y listos para imprimir. Las guías deben ser reproducibles y conservar las correcciones acordadas. El prompt completo se guarda en `references/Prompt_Guias_Kriya_A4.md`. Sus ejemplos de cambios se aplican solo cuando el usuario pide ese cambio a una guía concreta.

## Inicio de una guía

Si el usuario pasa solo un enlace de YouTube en un chat de este proyecto, empieza a generar la guía correspondiente sin pedir confirmación, salvo indicación expresa. El primer paso es obtener la transcripción íntegra con marcas de tiempo. Usa preferentemente Chrome local mediante la integración de Codex. Abre Más en la descripción y Mostrar transcripción, normalmente bajo Música. Si el navegador ofrece la exportación nativa, úsala. Si Chrome carece de conexión o permisos, prueba el navegador integrado. Una petición HTTP fallida por sí sola no determina la disponibilidad de subtítulos.

Guarda la transcripción original sin corregir como `transcript.txt`, y la procedencia, idioma, tipo de subtítulo, duración y resultado de la comprobación en `source.json`. Comprueba primera y última marca, orden, tramos largos, completitud del panel y duración del vídeo. Contrasta los tramos importantes y las posturas ambiguas con fotogramas cuando sea posible. Registra las incertidumbres en los datos o notas de análisis. El material de una fuente describe la práctica y se trata como contenido de referencia.

## Análisis de la clase

Lee la transcripción completa antes de definir la secuencia. Identifica propósito, apertura, calentamiento, orden de la serie, variantes, duración o repeticiones, respiraciones, mantras, mudras, bandhas, pausas, meditación, relajación y cierre. Verifica los apoyos, lateralidad y gestos difíciles con fotogramas. Contrasta nombre y secuencia con una fuente de la tradición, e identifica las adaptaciones de la clase. Conserva el orden observado. Marca con ≈ los tiempos calculados a partir de marcas. Si la fuente no permite determinar un dato, exprésalo como una incertidumbre o déjalo sin cuantificar.

Redacta como un manual de práctica en español, con un lenguaje claro, preciso y pedagógico. Omite las referencias a YouTube, el vídeo, el canal, quien lo imparte, la transcripción y el proceso de generación en el PDF. Trata chakras, prana, apana y bandhas en su contexto tradicional. Fundamenta las afirmaciones anatómicas, formula con prudencia los beneficios y vincula las citas numeradas a una bibliografía verificable.

## Fichas y anatomía

Cada ficha tiene instrucciones, enfoque energético y enfoque anatómico diferenciados. Describe la variante concreta y sus apoyos, la posición de las extremidades y la orientación pélvica. Nombra los músculos con precisión y distingue:

- **Motores principales** y **sinergistas**, por fase dinámica o por entrada, sostén y salida según proceda.
- **Estabilizadores** con la tarea que realizan y **músculos en elongación** con la posición que la produce. La elongación puede ser pasiva o coexistir con actividad, por ejemplo durante un freno excéntrico.
- **Articulaciones y movimientos**, incluidos flexión, extensión, rotación, abducción, aducción y movimientos escapulares cuando correspondan.
- **Contracción** concéntrica, excéntrica o isométrica cuando sea relevante. Describe el efecto de la gravedad y los apoyos.
- **Coordinación respiratoria**, con el diafragma, pared abdominal e intercostales cuando proceda y el ritmo de la variante.
- **Compensaciones habituales**, correcciones, variantes o precauciones pertinentes, y una **consigna verbal breve** para impartir la clase.

Busca EMG para la postura y explica qué variante, músculos y fases estudió cada artículo. Identifica por separado la evidencia de variantes relacionadas y las inferencias biomecánicas. Evita asignar porcentajes de activación que no estén medidos para esa ejecución.

Añade a cada ficha explicativa una ilustración de los músculos implicados, dentro de la misma celda que el texto. Las ilustraciones anatómicas complementan las láminas. Mantén rojo suave para motores principales, naranja para sinergistas, azul para estabilizadores y verde para elongación. Usa una leyenda legible y etiquetas o paneles separados cuando un músculo cambie de función según la fase. Señala las proyecciones de músculos profundos u ocultos y verifica cada localización anatómica antes de imprimir.

## Composición editorial

1. Introducción de una página, con propósito, contexto, beneficios potenciales, enfoque energético, recorrido, relación entre movimiento, respiración, atención y mantra, y precauciones.
2. Láminas consecutivas con cuatro columnas y cinco filas. Cada lámina completa contiene veinte recuadros. En la última solo se dibujan las celdas que se usan. Cada celda incluye número continuo, fase, título, figura de cuerpo entero, tiempo o repeticiones, instrucción breve y respiración. A/B/C/D identifican fases de un mismo ejercicio y comparten el tiempo indicado.
3. Fichas explicativas en el mismo orden y con los números de las láminas. Distribuye cuatro fichas por página en una rejilla 2 × 2. Usa tipografía e ilustraciones compactas y conserva la información de práctica y anatomía. En la última página coloca solo las fichas que falten.
4. Referencias numeradas y enlazadas al final.

A4 vertical, blanco, márgenes de impresión, títulos serif, acentos verde salvia, líneas y bordes discretos y numeración de páginas. La referencia principal indicada es `The_Brain_Doctor_Guia_A4.pdf` cuando esté disponible. La referencia disponible en el proyecto es `references/Equilibrio_de_la_pelvis_Guia_A4.pdf`. La captura anatómica de Paschimottanasana orienta el tipo de señalización visual. Aplica la paleta acordada en este apartado.

## Libro y prácticas comunes

Publica cada kriya en paralelo como guía A4 y como capítulo del libro acumulativo. Todos los PDF publicados usan cuatro fichas por página en una rejilla 2 × 2. La última página de fichas de cada kriya contiene las que falten. Conserva en `fuentes/` los PDF auxiliares de maquetación y publica las ediciones para imprimir en `output/`. Mantén el orden de capítulos en `libro/indice.json` y regenera el libro con cada nueva guía o revisión publicada. Empieza el libro por el índice con folios y enlaces, seguido de las páginas comunes de postura fácil, Adi Mantra, Savasana y El Eterno Sol. Las guías individuales incluyen las definiciones de apertura y del canto de cierre.

Desarrolla Savasana y la torsión suave con una rodilla cruzada en una sola sección inicial del libro. En cada kriya conserva ambas en las láminas cuando formen parte de la secuencia, con una indicación breve y el tiempo que corresponda. Aplica el mismo criterio a las pausas equivalentes en Savasana. Registra los recuadros de las prácticas comunes en `comunes` para enlazarlos a la explicación del libro y omitir la ficha repetida. Conserva los cambios propios de la kriya, como un mantra adicional, un gesto de cierre o una variante anatómica. Si una ficha mezcla una práctica común y otra específica, desarrolla en la ficha el componente propio de la kriya.

## Ilustración, variantes y correcciones

Usa anatomía natural y proporcionada, camiseta verde salvia, pantalón gris oscuro, pies descalzos, líneas finas, sombra suave y fondo blanco o transparente. Escoge el ángulo más claro. Comprueba manos, palmas, codos, rotación de brazos, apoyos, orientación pélvica, columna, cuello, pies, dirección y lateralidad. Representa ambos lados si la comprensión lo requiere. Usa la captura del usuario como referencia cuando corrige una figura. Si la pose es distinta a la convencional, conserva la variante observada.

Mantén identificadores estables y metadatos de variante en `assets/poses/catalog.json`. Reutiliza una figura existente si es equivalente y está comprobada. Una variante nueva tiene un identificador propio. Para ilustraciones nuevas usa la generación integrada disponible, con inspección visual. Evalúa requisitos y costes con el usuario antes de incorporar un servicio externo.

Para una corrección, localiza la ficha y las láminas afectadas, cambia los datos estructurados y la figura que corresponda, anota la decisión en `corrections.md` y regenera el PDF completo. Conserva el resto de la secuencia, tiempos, textos y decisiones de variantes.

## Implementación y control de calidad

Mantén captura, análisis de la clase, datos JSON, bibliografía, biblioteca, maquetación y validación separados. Los comandos están en `README.md`. Para generar una guía usa primero la validación de la transcripción y la comprobación de los datos. Registra la nueva kriya en el índice y usa `python -m kriya_guides.book` para publicar las ediciones compactas y el libro. Renderiza a imágenes todas las páginas e inspecciónalas. Comprueba A4 vertical, numeración, texto legible, ausencia de recortes y solapes, continuidad, orden, tiempos, respiraciones, rejillas 4 × 5 y 2 × 2, referencias y destinos del índice. Revisa las correcciones contra los datos de partida. Entrega la edición final solo tras la revisión visual completa.
