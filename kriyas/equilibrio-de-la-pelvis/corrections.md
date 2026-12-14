# Equilibrio de la pelvis · edición anatómica

Las láminas en blanco y negro reúnen por ejercicio la rueda y su variante de puente, las fases del saludo al sol y los dos lados de la cuadrupedia. La ficha de quietud sigue enlazada al cuadro de cierre.

Las láminas se redibujan con los rostros sencillos y los contornos únicos de *Despertar nuestro trueno interior*. Se comprueba el apoyo de manos en gato-vaca, los pies del saludo al sol y los dos lados de la cuadrupedia.

La edición compacta conserva en las láminas el reposo del recuadro 15 y Savasana y la torsión de los recuadros 31–32. La explicación común se consulta en el libro. El pistón y Balasana conservan sus fichas.

## 4 de diciembre de 2026

- La edición incorpora la introducción y las dos láminas directamente del PDF aportado. Las páginas 2 y 3 conservan sus recuadros, figuras, textos y folios.
- Las fichas de práctica mantienen el orden, los tiempos, las respiraciones y las variantes de la edición original. La ampliación coloca junto al texto los mapas de las fases y de los apoyos, así como el detalle de la tijera y la respiración por la boca.
- La ficha de saludo al sol conserva la vuelta con ambos lados y los doce pasos. La figura 21 se usa para la referencia de pie. El mapa de la oración ilustra la colocación de las palmas que indica el texto. Las posiciones repetidas comparten mapa y muestran sus números de paso.
- En el reposo, el color señala músculos respiratorios. En las fases con carga, distingue motores, sinergistas, estabilizadores y elongación. El contorno discontinuo indica proyecciones profundas u ocultas. La bibliografía describe la variante y la fase de los estudios de electromiografía relacionados.
- Las ilustraciones reutilizadas mantienen la procedencia y su variante en el catálogo. Las bases nuevas se generaron con la herramienta integrada y se guardaron en `assets/poses/equilibrio-pelvis/`. Las marcas anatómicas y las etiquetas editables se componen desde `kriya.json`.

## Regeneración

Desde la raíz, con las dependencias del proyecto disponibles.

```sh
PYTHONPATH=src python3 kriyas/equilibrio-de-la-pelvis/render.py
```

La comprobación automática valida el hash del documento de partida, el tamaño A4, los folios, la cobertura de 01–36 y de los doce pasos del saludo al sol, los enlaces y los flujos de contenido de las primeras tres páginas. En la revisión de entrega se inspeccionaron las 26 páginas y se comprobó la identidad píxel a píxel de las páginas 1–3 con el adjunto a 144 ppp.

## Indicaciones para las figuras nuevas

Las indicaciones siguientes se usaron con la generación integrada. Las primeras nueve se acompañaron de un encuadre editorial para una guía A4 de Kundalini. Se pidió una sola figura con proporciones naturales, contorno de grafito fino, sombra contenida, camiseta salvia, pantalón carbón, pies descalzos, fondo blanco, cuerpo completo y sin marcas ni texto. Para las manos y el gesto respiratorio, se pidió el encuadre indicado en la variante.

| Archivo en el catálogo | Indicación visual |
| --- | --- |
| `saludo-sol-oracion-de-pie.png` | Pranamasana de frente, pies juntos con el peso repartido, piernas largas, palmas al esternón y codos en diagonal hacia abajo. |
| `saludo-sol-brazos-arriba.png` | Perfil, pies juntos sobre el suelo, brazos extendidos arriba y separados al ancho de los hombros, palmas hacia dentro y extensión suave de la espalda alta. |
| `saludo-sol-flexion-de-pie.png` | Uttanasana de perfil, flexión de caderas con la pelvis sobre los talones, rodillas blandas, manos al suelo junto a los pies y cabeza suelta. |
| `saludo-sol-zancada-baja.png` | Zancada baja en perfil, pie izquierdo entre las palmas y rodilla derecha y espinilla apoyadas detrás. |
| `saludo-sol-plancha-alta.png` | Perfil de plancha con palmas bajo hombros, codos extendidos, puntas apoyadas y línea continua de cabeza a talones. |
| `saludo-sol-ocho-apoyos.png` | Perfil de ocho apoyos, mentón, pecho bajo y rodillas cerca del suelo, palmas junto a costillas, codos hacia atrás, caderas altas y dedos del pie recogidos. |
| `mariposa-rodillas-bajas.png` | Vista frontal de mariposa, tronco erguido, rodillas bajas, plantas juntas y manos sujetando ambos pies. |
| `detalle-palmar-tijera.png` | Mano derecha vista por la palma, índice y medio separados en V, anular y meñique plegados bajo el pulgar, muñeca neutra y contornos palmares visibles. |
| `tijera-respiracion-boca-o.png` | Vista frontal, labios formando una O pequeña, mandíbula suelta, codos junto al tronco, antebrazos verticales y ambas manos en tijera. |
| `saludo-sol-cobra-baja.png` | Cobra muy baja de perfil, pelvis, muslos y empeines apoyados, esternón elevado unos centímetros, cuello en continuidad, codos cerca de costillas y mirada baja. |
| `detalle-palmar-tijera-cerrada.png` | Detalle palmar de la mano derecha con índice y medio largos y juntos, anular y meñique plegados y pulgar sobre ellos. Grafito neutro, sin marcas. |
