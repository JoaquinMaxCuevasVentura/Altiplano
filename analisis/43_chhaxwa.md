# 43. *Chhaxwa*

27 de noviembre de 2026. El autor aprobó el título propuesto en `analisis/42` (§8), ***Chhaxwa*. Cinco pruebas de construcción a partir de *Altiplano***, y pidió rehacer el proyecto paralelo a partir de ese replanteamiento, olvidando lo que hizo GPT. Durante el trabajo añadió dos pedidos:

- investigar antes de modelar en Blender, en GitHub y en lo que haga falta para lograr materiales procedurales e iluminación realistas, y modelar las pruebas de forma hiperrealista;
- explorar formas en cada una de las cinco pruebas, con cinco referencias que adjuntó;
- armar el documento del proyecto con la influencia del diseño editorial de *Obra gruesa*, en Typst o en SILE.

## 1. Lo que se hizo

Una carpeta nueva, `chhaxwa/`, en la rama del artículo:

| Archivo | Qué es |
|---|---|
| `LEEME.md` | El proyecto: qué es, su estado, las cinco pruebas, las reglas, las referencias, lo que no se usa y la declaración de IA |
| `01_la_cosecha.md` a `05_el_fogon.md` | Una prueba por archivo: el pasaje, la técnica con su fuente, la regla, los pasos, las medidas con su origen, qué se mide, los precedentes, qué se pierde al cambiar de escala y los cuidados |
| `ficha_de_registro.md` | La ficha que se llena cada vez que se hace una prueba, y cómo se fotografía |
| `fuentes.md` | Las fuentes de las técnicas con sus páginas, las referencias del método y cómo se hicieron los cálculos |
| `investigacion_blender.md` | La investigación previa al modelado, lo que se probó y lo que se propone |
| `exploracion_formal.md` | Las cinco referencias leídas como operaciones formales y las quince formas |
| `blender/` | El código: materiales, generadores y estudio (`comun.py`), las quince maquetas (`formas.py`), el render (`renderizar.py`) y el prototipo en el paisaje |
| `renders/` | Los renders de las quince maquetas de forma y del prototipo |
| `documento/` | El documento del proyecto en Typst (`chhaxwa.typ`), su PDF y el guion que lo compila |

**No se usó nada de la rama `proyecto/la-tierra-que-queda`:** ni su modelo, ni sus imágenes, ni sus guiones, ni sus dibujos de detalle. Esa rama queda como registro. La prueba 2 parte ahora de una frase del artículo y no de la idea de GPT que `analisis/42` (§5) quería conservar.

## 2. Las medidas

- **La casa de la prueba 5** sale de la tabla 1 de Šolc (2011 [1975]: 93-94). Se tomó la mediana de los 17 dormitorios de adobe con techo a dos aguas: 5,75 × 3,30 m y 2,1 m de alto. Con todas las casas de adobe a dos aguas (67) da 5,70 × 3,27 m. Los muros son de 2 m, la medida de la novela (p. 30).
- **El techo** tiene una pendiente de unos 45°. Sale de las fajas de 2,5 m, que se apoyan en el muro y se doblan 20 cm sobre el caballete (Šolc, 2011 [1975]: 105 y 107), y coincide con las fotos de la armadura (ibid.: figs. 20 y 21). El caballete queda a unos 3,6 m del piso.
- **El sol.** Se calculó su posición en La Paz para el 21 de junio, el 20 de marzo y el 21 de diciembre con las fórmulas de la NOAA (prueba 5). En junio, el sol pasa por el noreste hacia las 10 de la mañana, a 35° de altura, y en diciembre no pasa nunca por el noreste. Un agujero de 15 cm en un muro de 40 cm solo deja pasar el sol cuando este está a menos de unos 20° de su eje, así que la dirección del *t'uju* elige la fecha y la hora en que entra el sol.
- **Lo que no tiene fuente** se marcó como decisión del proyecto en cada tabla. Entre otras cosas, la medida de la puerta, la del *t'uju*, la del bloque de champa y las medidas de la pirca de la prueba 2.

## 3. Una precisión a `analisis/41`

El hallazgo F5 comparó la cumbrera del modelo de GPT, de 4,21 m, con los dos metros que da la novela. Con los datos de Šolc, una *chujlla* con muros de 2 m y techo de *p'ira* tiene el caballete a unos 3,6 m. La altura de la cumbrera, por sí sola, no contradice la novela. Lo que sí la contradice en ese modelo son los aleros a 3,09 y 4,09 m, que doblan la altura de los muros, y la cubierta de tierra en lugar de paja. F5 se sostiene por esas dos razones.

## 4. Las láminas que se dejaron

El primer plan, que venía de `analisis/42` (§6), era dibujar las pruebas en láminas A3 con axonometrías de proceso trazadas en SVG por un guion propio. Las seis láminas se hicieron, pero los dibujos tenían errores en el orden de las caras y mucho espacio vacío. Cuando el autor pidió modelar en Blender se dejaron, porque Blender puede dar las mismas axonometrías en línea a partir del modelo, con Freestyle, que se probó y funciona. Las láminas no entran al repositorio; quedan en la carpeta de trabajo de la sesión y el archivo del proyecto las registra como material descartado.

## 5. La investigación sobre Blender

Está en `chhaxwa/investigacion_blender.md`. En resumen:

- **Proyectos de código abierto:** Infinigen, para materiales procedurales escritos como código; BlenderProc, como modelo de trabajo con guiones; Bullet Constraints Builder, para derrumbes de mampostería; Meshroom, para escanear material real, y AgX, para el color. Los generadores de pircas y de techos de paja que mejor resuelven son pagados y no se usan.
- **Luz:** el cielo de dispersión múltiple de Blender 5.0, con la altitud del altiplano y el sol de la tabla de la prueba 5. Se comprobó con un render de prueba que el giro del sol en Blender es el acimut de la tabla.
- **Materiales:** colores dentro de los albedos físicos y texturas escaneadas libres de Poly Haven. Lo más fiel sería escanear el material real del lugar.
- **Lo probado:** Blender 5.0.1 como módulo de Python, Cycles en la CPU, el eliminador de ruido, AgX y Freestyle. Un prototipo de pirca en el altiplano tardó 4 minutos y 18 segundos. La simulación de un montón con cuerpos rígidos funciona pero todavía no da datos confiables: hay que calibrarla.

**Una regla en tensión.** La regla 3 del proyecto dice que el modelo en el computador solo mide y planifica. Los renders hiperrealistas la cambian y pueden pasar por fotos. Se propone tratarlos como predicciones, rotulados siempre como renders, y compararlos con las fotos de las maquetas cuando existan. Lo decide el autor.

## 6. La exploración formal

Está en `chhaxwa/exploracion_formal.md`. Las cinco referencias se leyeron como cinco operaciones: la masa sobre lo liviano, la masa ahuecada, el montón como apoyo, la proporción y las capas, el óculo y el pozo. Cada una se ató a una técnica o un dato del altiplano. De ahí salen quince formas, tres por prueba, modeladas como maquetas de estudio a 1:5, 1:10 o 1:20, con una figura de madera para la escala. Una de las referencias parece ser una pieza de granito de Smiljan Radić y Marcela Correa; *Obra gruesa* cuenta que cortaron «a mitad el granito de 19 toneladas» para *El Niño Escondido en un Pez* (Radić, 2017: 230-231). El autor puede confirmarlo. Las otras dos referencias sin autor nombrado hay que acreditarlas antes de mostrar.

## 7. El documento

Se eligió Typst antes que SILE porque se instala como paquete de Python (`pip install typst`) y no necesita compilar nada. Las dos son libres. De *Obra gruesa* se tomaron seis rasgos, mirando de nuevo las páginas del extracto: la grotesca pequeña, los números de página enormes en negrita, los títulos verticales, las fichas negras con texto blanco y puntos guía, la página gris de entrada y la segunda voz en gris. En el libro esa voz es el inglés. Aquí es la novela, para que el pasaje de cada prueba corra al lado de su técnica. La página es de 23 × 24 cm y cada prueba es un par de páginas enfrentadas. La letra es Inter, una grotesca libre; la del libro no se identificó.

## 8. Verificación

- **Citas.** Todas las citas nuevas se cotejaron en su página: la novela (pp. 8, 9, 10, 30, 31, 32, 41, 72, 79, 154, 155 y 156), Šolc (pp. 93-94, 102, 105-111), Squier (pp. 255, 313 y 391-393), Yampara Blanco (p. 13), Suárez Jordán (p. 130), Vitulas-Quille y Reynoso-Machaca (pp. 5, 9-11), Bertonio (pp. 77, 132, 246, 276 y 330) y *Obra gruesa* (pp. 24, 78, 190, 204, 214, 216, 226 y 230-231). Las traducciones de Squier y de Vitulas-Quille y Reynoso-Machaca son nuestras.
- **Fuentes de la web.** La investigación sobre Blender se hizo con búsquedas del 27 de noviembre. Los datos de los proyectos y de los artículos vienen de sus páginas de presentación y de los resúmenes de las búsquedas, no de una lectura completa. El catálogo de Poly Haven se consultó directamente en su API.
- **Lo que no se usó.** Ningún archivo de la rama de GPT, ninguna imagen de las referencias y ninguna imagen hecha con IA.

## 9. Lo que decide el autor

- Si se reescribe la regla 3 para admitir renders como predicciones.
- Cuáles de las quince formas se desarrollan, y en qué orden se hacen las pruebas. Se propone empezar por la 2.
- La autoría de las referencias R1 y R5, y si R4 es *El Niño Escondido en un Pez*.
- Si se pide permiso a `studio_cifuentes_ethz`.
- Si los dos metros de la novela son los muros, como se leyó aquí, o la altura total de la *chujlla* (prueba 5).

## 10. Más tarde, el mismo día: la elección del autor y las piezas

El autor miró las quince formas y eligió dos, recomponiéndolas:

- **E1. La montaña habitada** (prueba 1): el cono de piedra de 1B, más chato, con la entrada forrada de queñua de 1C.
- **E2. El corral techado** (prueba 2): el cerramiento de 2C con el techo de ichu de 5C o, como sugirió, el de 4C. Se modelaron las dos versiones y el autor elige.

Para las pruebas 3, 4 y 5 pidió más opciones en diagrama, para recomponerlas él. Se hicieron 27 piezas en diagrama (modelos de masas blancos, con contornos y una figura de 1,65 m), en `chhaxwa/renders/piezas/`, con `chhaxwa/blender/piezas.py`: ocho para el dintel, diez para la *p'ira* y nueve para el fogón. A ellas se suma la serie del tiempo, que muestra E2 en cuatro estados, del techo nuevo a la pirca caída. Mandó en tres tandas quince referencias más y sus fotos de los adobitos de la Huaca Pucllana. Las piezas que salen de ellas y la descripción de cada referencia están en `chhaxwa/exploracion_formal.md` (§6 y §7).

Dos cautelas:

- **Los adobitos de la Huaca Pucllana** son una técnica de la costa, de la cultura Lima, y no del altiplano. Para que entren con la regla 1 hace falta una fuente publicada, con su página. Las fotos son del autor y no se suben al repositorio sin que él lo pida.
- **Las quince formas de la exploración** quedan como registro, renderizadas a media resolución. Solo E1 y E2 están a resolución completa.

El documento en Typst suma las formas elegidas, la serie del tiempo y tres páginas de piezas, y pasa a 22 páginas.

## 11. Uso de IA

Claude (Anthropic) redactó los textos de `chhaxwa/` y este registro, leyó las fuentes, hizo la investigación, calculó las medidas y escribió el código de Blender y del documento. Los renders son elaboración propia con asistencia de IA. Ninguna imagen viene de un generador de imágenes. El artículo no cambia y su declaración de IA sigue siendo cierta.

## 12. Más tarde, el mismo día: las cinco exploraciones

El autor cerró la exploración con cinco obras y pidió rehacer el documento alrededor de ellas. En el camino tomó estas decisiones:

- **E1 y E2** quedan como estaban. E2 lleva el techo de cono.
- **La tercera** iba a ser una A de piedra amontonada con tierra apisonada entre los dos muros, sobre una base de pirca, a partir de la referencia R6. Se modeló y el autor la descartó. La reemplaza *La torre de champa*, su interpretación de R8 con los materiales del proyecto: hiladas de champa, una V volada entre dos apoyos que son una pirca y un montón, lajas pasantes y un techo de un agua de fajas de *p'ira* atado a piedras hincadas en el muro, la segunda *chhaxwa* de Bertonio.
- **La chullpa (E4)** lleva la base de piedra, y no de madera, y una pirámide de adobitos de pie, como se le propuso.
- **La casa (E5)** lleva una bóveda de adobe por aproximación de hiladas. Primero se modeló con cúpula, y el autor aclaró que en su referencia (R16) es una bóveda.

**Las fuentes nuevas.** Se buscaron y se cotejaron en su página:

- en Squier (1877), las chullpas de Palca (pp. 243-244), de Acora (pp. 352-354) y la cornisa de las casas de champa del Ramis (pp. 391-392). Dan la cámara cubierta por hiladas voladas, la plataforma de piedra, la boca al este de dieciocho pulgadas, la cornisa de ichu prensado y la altura de 16 pies que tiene E4;
- para el aparejo de librero de la Huaca Pucllana, la ponencia de Agüero Benites y otros (2015: 3 y 6), que es la fuente que faltaba para los adobitos (§10). Allí también se recuerda que en la sierra se construía casi solo con piedra, y E4 lo dice.

En Squier (1877: 352) aparece además Hatuncolla, el señorío del lago Umayo al que pertenecían las chullpas de Sillustani. Es el mismo nombre que el *ayllu* de la novela, Jatun-Kolla. No se usa en el proyecto. Queda anotado por si el autor lo quiere.

**Lo que se hizo:**

| Archivo | Qué es |
|---|---|
| `chhaxwa/exploraciones.md` | Las cinco exploraciones, con sus medidas y su origen, la tabla que las cruza con las pruebas y lo que decide el autor |
| `chhaxwa/blender/formas.py` | E3, E4 y E5 (y `comun.py`, con los adobes como instancias y la hilada que se corta en los vanos) |
| `chhaxwa/blender/diagramas.py` | Un corte de cada exploración y las cinco a la misma escala, en masas con contornos |
| `chhaxwa/renders/render_forma_E3.jpg` a `E5.jpg` y `renders/diagramas/` | Los renders a resolución completa y los seis diagramas |
| `chhaxwa/documento/` | El documento rehecho, en 22 páginas |

**Las medidas.** Las que no tienen fuente están marcadas como proyecto en `exploraciones.md`. Dos tienen consecuencias que el autor debe ver:

- la torre de champa tiene de 4,2 a 5,4 m, y hay que probar primero si se sostiene;
- la casa de la bóveda llega a 2,6 m, más que los dos metros de la novela, porque una bóveda volada sobre 3,30 m necesita casi dos metros de alto.

**Una imagen de exploración.** El autor preguntó qué opinaba de una imagen de una cúpula de anillos de tierra sobre una base de piedra redonda, con ichu arriba. Se le respondió que tiene fuentes (el putuco y la cámara de la chullpa de Palca), pero que repite la figura de E1, que el ichu tapa la salida del humo y que la piedra es de río y no de cosecha. Se le propuso usarla para repensar E1 o dejarla fuera. Si la imagen viene de un generador, no entra al documento (regla 5). Lo decide el autor.

**Verificación.** Las citas nuevas de la novela (pp. 30, 32, 154, 155 y 156), de Squier y de Agüero Benites y otros se cotejaron en su texto. El documento se compiló sin errores y se revisó página por página. Los diagramas se pasaron a 64 colores.

**Pendiente.** El autor sugirió QCAD para los dibujos de detalle. QCAD no está en los paquetes de este entorno. Su formato es DXF, que puede escribir la biblioteca libre `ezdxf` desde Python, así que se propone dibujar los detalles en DXF, editables en QCAD.

**Uso de IA.** Claude (Anthropic) buscó y cotejó las fuentes nuevas, redactó `exploraciones.md` y los textos del documento, y escribió el código de los modelos, de los diagramas y del documento. Las formas y las decisiones son del autor. Ninguna imagen del proyecto viene de un generador de imágenes.

## 13. Más tarde, el mismo día: una candidata, la casa redonda

El autor volvió a preguntar qué opinaba de la imagen de la cúpula de tierra sobre una base de piedra (§12). Se le respondió con cuatro correcciones, y pidió hacerlas y analizar a cuál de las cinco exploraciones podría reemplazar.

**Lo que se hizo.** La forma E6 en `chhaxwa/blender/formas.py`, su render (`renders/render_forma_E6.jpg`) y su corte (`renders/diagramas/diagrama_x6.png`), y la sección «Una candidata: la casa redonda» en `chhaxwa/exploraciones.md`. Las correcciones:

- la piedra de la cosecha en lugar de la de río;
- un dintel de laja sobre la puerta;
- el óculo abierto bajo un sombrero de ichu;
- la tierra revocada en anillos que escurren el agua;
- el *t'uju* al noreste.

Al modelarla apareció una sexta: una cúpula por aproximación de hiladas se cierra en cono, así que la forma baja de la imagen solo puede ser un relleno de tierra sobre una cámara volada.

**Una fuente que cambia el análisis.** Yampara Blanco describe el *muruqu uta*, la casa redonda de todos los días, con la puerta al este, el fogón y el *t'uju* al noreste (2019: 13), y la pareja que forma con la casa cuadrada o rectangular, el *taru uta* (ibid.: 9). La candidata es esa casa redonda. El putuco, en cambio, suele ser cuadrado (Vitulas-Quille y Reynoso-Machaca, 2025: 5). Las citas se cotejaron en su página.

**El análisis.** Se propone que reemplace a E2, el corral techado. Las razones:

- comparte con E2 la pirca redonda de doble cara;
- con E5 forma la pareja de casas que describe Yampara Blanco;
- E1, que lleva el título, queda intacta.

Reemplazar a E1 o a E5 también es posible, con lo que pierde cada caso (`exploraciones.md`). El documento no se cambió: se rehace cuando el autor elija.

**Uso de IA.** Claude (Anthropic) modeló la candidata, buscó y cotejó la fuente de la casa redonda y redactó el análisis. La imagen del autor no se subió al repositorio.

## 14. Más tarde, el mismo día: la casa redonda como E3 y la *pirwa* como E6

El autor decidió que la casa redonda reemplazara a la torre de champa (E3), y no a E2 como se le proponía. Se le advirtió que la torre traía tres cosas que ninguna otra obra tenía, y pidió pasárselas a la casa:

- **el umbral:** se entra por un paso de piedra con jambas de 60 cm y tres hiladas que vuelan 10 cm hasta cerrarse a 96 cm, la regla de la prueba 3, y el pasaje del «dintel de Jatun-Kolla» (p. 155) pasa a esta casa;
- **la *p'ira*:** la tierra se cubre con seis cursos de fajas de 0,7 m traslapadas como tejuelas, que además resuelven el agua de la lluvia;
- **la *chhaxwa*:** los palos del sombrero de ichu se atan a tres piedras hincadas en el collar del óculo, y unas lajas hincadas sirven de escalones.

Después preguntó si convenía mejorar la torre para que ocupara otro lugar y, si aportaba, incluirla como sexta exploración. Se juzgó que sí, si tenía un uso. Yampara Blanco describe las *pirwas* de la vivienda aymara como «silos aéreos de granos, quinua y papas deshidratadas», con una boca arriba para cargar y otra abajo para sacar (2019: 14), y la novela termina con un «pronóstico de abundancia, de trojes altos y almiares llenos» (p. 157). La torre volvió como E6, *La pirwa*:

- se bajó a 3,6 y 4,6 m;
- las lajas pasantes se ordenaron en una escalera hasta una boca de carga;
- en la clave de la V se puso una trampa para sacar lo guardado. Que esa boca esté abajo y no a un costado es decisión del proyecto.

Las citas de Yampara Blanco (pp. 9, 13 y 14) y de la novela (pp. 16, 155 y 157) se cotejaron en su texto.

**La serie queda de seis.** Va de una cosecha a otra: el montón de piedras (E1), la pirca (E2), la casa redonda (E3), la tumba (E4), la casa rectangular (E5) y el troje (E6). E3 y E5 forman la pareja de casas de Yampara Blanco, y E6 es una de sus *pirwas*. E3 es la única obra que usa las cinco pruebas.

**Lo que cambió en los archivos:**

- `formas.py`: E3 es la casa redonda y E6 la *pirwa*, y la candidata E6 desaparece;
- `diagramas.py`: tiene los cortes de las seis y la serie de seis a la misma escala;
- `exploraciones.md` se rehízo para las seis;
- el documento pasa a veinticuatro páginas, con la tabla de seis filas y un par de páginas para E6;
- los renders y los cortes de E3 y E6 se reemplazaron, y los de la torre y de la candidata quedan en la historia de la rama.

**Uso de IA.** Claude (Anthropic) modeló los cambios, buscó y cotejó las fuentes de la *pirwa* y redactó los textos. Las decisiones son del autor.

## 15. Más tarde, el mismo día: los pasajes desde el artículo, la *p'ira* de E2 y E5 a dos metros

El autor pidió tres cambios.

**Los pasajes, desde el artículo.** Se leyó el artículo «Cosecha de piedras» para elegir el pasaje de cada exploración entre los que el artículo ya lee en términos de construcción:

| | Pasajes de la novela | Lo que el artículo lee en ellos |
|---|---|---|
| E1 | La «montaña de piedras» (p. 9) | El montón como arquitectura mínima |
| E2 | Las pircas «derruidas» y los techos «desfondados» (p. 79); las pircas «compuestas» (p. 156) | Reparar el techo y el lindero |
| E3 | El «portal de su chujlla» (p. 34); el «dintel de Jatun-Kolla» (p. 155) | El umbral de la casa y del *ayllu* |
| E4 | Las piedras amontonadas sobre el cadáver (p. 35); el «informe montón» de la mina (p. 154) | Habitar y enterrar casi no se distinguen |
| E5 | Las *chujllas* «rectangulares y chatas» (p. 30); las herramientas colgadas (p. 31) | La casa como caja de herramientas, cerca del *taru uta* |
| E6 | Los «trojes altos» y la «atalaya de la esperanza» (p. 157) | La casa como recipiente que guarda la cosecha, y la memoria del retorno |

Leídas de a pares repiten la tesis del artículo:

- E1 y E4 son el montón en que se habita y el montón en que se entierra;
- E3 y E5 son las dos casas;
- E2 y E6 son el lindero y el troje.

Los pasajes se cotejaron en el texto de la novela. Las lecturas son del artículo, y asignarlas a las obras es una propuesta.

**La *p'ira* bajo el ichu de E2.** Al modelarla apareció un error del modelo anterior. Los ocho palos estaban dentro del corral y terminaban a 2,3 m, mientras el cono, a ese radio, estaba a 3,8 m, así que el techo quedaba en el aire. Para poner pares y *p'ira* los palos pasaron a la pirca, donde miden 1,7 m. En la entrada hay dos palos que bajan hasta el suelo. Sobre los palos van un anillo atado, dieciséis pares, las fajas de *p'ira* y el ichu. La franja de cielo de 90 cm se mantiene.

**E5 a dos metros.** El bloque baja de 2,6 a 2 m, los de la novela (p. 30). Para que la bóveda quepa, arranca a 35 cm, la altura de los camastros, y cada hilada vuela de 11 a 13 cm desde el principio, de modo que la clave queda a 1,9 m. La sección se vuelve apuntada, como la cámara de la chullpa de Acora (Squier, 1877: 353). Un vuelo de 13 cm es un tercio del largo del adobe, y hay que probar que se sostiene.

**Uso de IA.** Claude (Anthropic) leyó el artículo, propuso los pasajes, cotejó las citas y cambió los modelos, los cortes, los textos y el documento.

## 16. 28 de noviembre: las láminas de detalle, sin figuras y con grosores

El autor propuso QCAD (Community Edition, GPLv3) para los dibujos de detalle, porque trabaja sobre DXF. QCAD no se puede instalar en este entorno, así que las láminas se dibujan con código, con la biblioteca ezdxf, y se guardan en DXF, que QCAD abre y edita. El guion es `chhaxwa/detalles/dibujar_detalles.py`. Cada lámina es un A3 apaisado a una sola escala, dibujado en metros reales; E1 va a 1:25 y las demás a 1:20.

| Lámina | Qué muestra |
|---|---|
| 1. E1 | Corte por la boca: la cámara volada, el dintel de lajas y la caja de queñua |
| 2. E2 | Corte por la pirca y el alero: las caras, el relleno, el palo, el anillo, el par, la *p'ira* y el ichu |
| 3. E3 | Corte de oeste a este por el paso: la pirca, la cúpula de champa, el relleno, las fajas traslapadas y el sombrero |
| 4. E4 | Corte por la boca: las pilas, la cama de lajas, la cámara de adobitos y su dintel; el aparejo de librero y la cornisa |
| 5. E5 | Corte de través por el fogón: el bloque, la bóveda volada, el relleno y la clave abierta |
| 6. E6 | Corte a lo largo: los apoyos, la V, el piso, la trampa y lo guardado; la *chhaxwa* en un corte de través |

**Dos pedidos a mitad del trabajo.** El autor pidió quitar las figuras humanas, que se veían mal, de las láminas y de los modelos, y cuidar los grosores de línea, porque las primeras vistas tenían un solo grosor.

- **Las figuras.** `blender/comun.py` tiene ahora `FIGURAS = False`, que apaga la figura de madera en todos los modelos. Se rehicieron sin figuras los quince renders de forma, los siete de las exploraciones, las 31 piezas y los siete diagramas. Se corrigieron los pies y los textos que nombraban la figura de 1,65 m. Las láminas no llevan figuras.
- **Los grosores.** Las capas siguen la jerarquía del dibujo de arquitectura. Lo cortado lleva un contorno de 0,50 mm, y sus juntas, de 0,18 mm. El suelo va a 0,70 mm, lo que se ve más allá del corte va en gris a 0,18 mm y lo oculto, en trazos. Los sombreados van en gris a 0,09 mm, uno por material, y las cotas y las guías, en gris oscuro a 0,13 mm. El contorno grueso sale de unir las piezas cortadas con shapely, de modo que las juntas interiores quedan finas. Los patrones son de la lista de AutoCAD, que QCAD también trae. Las primeras vistas salían con un solo grosor por otra causa. El motor de matplotlib de ezdxf toma los milímetros como si fueran puntos, y hubo que multiplicarlos por 2,835. El DXF no cambia por eso.

**Lo que las láminas resolvieron.** Dibujar a escala obligó a decidir cosas que los modelos dejaban abiertas. Quedan marcadas como decisiones del proyecto en las láminas y en `chhaxwa/exploraciones.md`:

- E1 lleva un dintel de lajas sobre el paso, entre la cámara y la caja de queñua.
- En E2, el anillo va sobre los palos y recibe los pares, justo bajo la *p'ira*.
- En E4, la cámara se forra de adobitos, y el dintel de la boca va de la cámara a la cara.
- En E5, el camastro es un banco de adobe de 0,70 × 0,35 m contra el muro sur.
- E6 lleva un piso de palos de queñua de muro a muro sobre la V, con la trampa bajo un hueco.

**Tres correcciones.** Las láminas mostraron tres medidas mal escritas.

- Los palos de E2 miden 1,4 m, y no 1,7 como dice el §15. Se ajustaron el modelo y el diagrama para que el anillo cargue los pares.
- La última hilada de la bóveda de E5 deja una rendija de 43 cm, y no de 30. Las lajas la cierran a 1,86 m.
- El paso de E3 mide 96 cm hasta lo alto de la hilada que lo cierra, como pide la regla de la prueba 3. Al centro, en cambio, quedan 84 cm libres, porque las dos mitades de esa hilada se tocan por abajo.

Se corrigieron `exploraciones.md` y el documento.

**El documento.** Las seis láminas entran en el documento en una serie aparte, L1 a L6, para no mover la numeración de las figuras. Tiene ahora treinta páginas. Las láminas también están juntas en `chhaxwa/detalles/laminas_de_detalle.pdf`, en A3, para imprimirlas.

**Las exploraciones paramétricas.** El autor preguntó por herramientas para explorar las seis obras de forma paramétrica y generativa mientras se dibujan los detalles. La propuesta, que el autor tiene que aprobar antes de hacerla:

- **Aquí:** Python con bpy, que ya modela las maquetas y puede armar Geometry Nodes desde código, y build123d, que se instala con pip y exporta a STEP y DXF. ezdxf sigue para las láminas.
- **En el escritorio del autor:** Sverchok y Tissue en Blender, y FreeCAD, que se usan con su interfaz gráfica.
- **Las variantes:** cada exploración se vuelve una función cuyos parámetros son las reglas de construcción, como el vuelo por hilada, el arranque, la piedra de una cosecha o el largo de las fajas. Cada variante se dibuja con una marca que dice si cumple esas reglas.
- **El piloto:** E5, porque tiene un límite de la novela, los dos metros, y una regla que probar, el vuelo de 13 cm.

**Uso de IA.** Claude (Anthropic) escribió el guion de las láminas y su dibujo, el interruptor de las figuras, las correcciones y este registro, y rehízo las imágenes y el documento.

## 17. Más tarde, el mismo día: el piloto paramétrico en E5 y la bóveda verdadera

El autor aprobó el piloto de exploración paramétrica en E5. Está en `chhaxwa/parametrico/`, con su `LEEME.md`.

**Hiladas voladas.** `boveda_e5.py` vuelve la bóveda una función de sus reglas. Cambian el arranque, el vuelo de la primera hilada y el de la última, en 825 variantes, y lo demás queda como en `exploraciones.md`. Cada variante tiene que cumplir tres reglas:

- **A.** La clave, con sus lajas, no pasa de 2 m (p. 30).
- **C.** El relleno carga las colas y deja 30 cm de parapeto.
- **K.** La rendija la cierra una laja.

Como lo que vuela el adobe lo mide la prueba 3, se probaron tres escenarios. Si vuela 12 cm, cumplen 18 variantes; si vuela un tercio de su largo, 42, y si vuela 15 cm, 120. Por debajo de unos 11 cm ninguna cabe en dos metros. En cada escenario se eligió la de más ancho para estar sentado:

- con un tercio, es la E5 que ya estaba, en el borde de la regla C;
- con 15 cm, la bóveda arranca a 60 cm y gasta 112 adobes y 1,8 m³ de relleno menos.

En ninguna variante con hiladas voladas se está de pie en más de 44 cm de ancho.

**La bóveda verdadera.** A mitad del trabajo el autor preguntó si E5 podía tener una bóveda convencional, y después mandó la foto de un arco de adobe de dovelas, cada adobe con la junta hacia el centro. La foto no se sube al repositorio. `boveda_e5_verdadera.py` prueba 258 bóvedas de medio punto, catenarias y rebajadas, con anillos de 10, 20 o 40 cm según cómo se ponga el adobe. Como una bóveda verdadera empuja, la regla del vuelo se cambia por dos de equilibrio:

- **E.** Tiene que caber una línea de presiones dentro del anillo, buscada entre todos los empujes y alturas de la clave.
- **S.** La resultante de media casa tiene que caer dentro de la base del muro.

Cumplen 145. Con dovelas de canto, de 20 cm, como las de la foto, las elegidas dejan de 0,93 a 1,20 m de ancho para estar de pie, contra 0,43 m de E5, y gastan de 558 a 718 adobes, contra 728. La cuenta es plana, con pesos supuestos sin medir, y no mide la resistencia del adobe ni el deslizamiento de las juntas. Que la catenaria pueda levantarse sin cimbra, como las bóvedas nubias, no está cotejado en las fuentes del proyecto; el medio punto y la rebajada piden cimbra.

**Los nodos.** `boveda_e5_nodos.py` arma la bóveda en Geometry Nodes, con los parámetros como controles y un interruptor entre hiladas voladas y bóveda verdadera de dovelas trabadas. Guarda `e5_parametrica.blend` y un render de cuatro variantes. Al compararlos apareció una diferencia de redondeo. Para E5 la cuenta de hiladas da justo 12,5: Python redondeaba al par (12) y Blender hacia arriba (13). Ahora los dos toman el entero de abajo en el empate, que es lo que ya daba E5. El guion comprueba que los nodos dan las mismas hiladas y la misma clave que el cálculo.

**El documento.** Suma cinco figuras en una serie aparte, P1 a P5: el campo, la matriz, las elegidas, la comparación con la bóveda verdadera y el render de los nodos. Tiene ahora treinta y cuatro páginas.

**Lo que decide el autor.**

- Si E5 sigue con hiladas voladas o pasa a una bóveda verdadera. Eso cambiaría la técnica que la ata a la prueba 3 y a la chullpa de Acora, y pediría una prueba del arco y, salvo en la catenaria, cimbra. Mientras tanto, el modelo y la lámina de E5 no cambian.
- Si el piloto sigue con las otras cinco exploraciones.

**Uso de IA.** Claude (Anthropic) propuso el piloto, escribió los guiones, los nodos y las láminas, hizo las cuentas y redactó estos textos.

## 18. Más tarde, el mismo día: E5 sigue volando hiladas

El autor eligió para E5 la bóveda de hiladas voladas y descartó la bóveda verdadera de dovelas. Coincide con lo que se le propuso:

- volar hiladas es la técnica con que se cierran las seis obras, y una bóveda de dovelas haría de E5 la excepción;
- la forma de E5 depende de lo que mida la prueba 3, y una bóveda de dovelas pediría otra prueba, la del arco;
- volar hiladas no pide cimbra, y en el altiplano falta la madera (Squier, 1877: 313);
- la bóveda volada es de la misma familia que la cámara de la chullpa de Acora (ibid.: 353).

El precio es el espacio. Dentro se está de pie solo en una franja de unos 43 cm al centro, y el resto se usa sentado, en cuclillas o acostado. Si la prueba 3 muestra que el adobe vuela 15 cm, conviene la variante que arranca a 60 cm. Las bóvedas de dovelas quedan en el piloto como una alternativa estudiada, y `exploraciones.md` y el documento lo dicen así.

El autor pidió además seguir el piloto paramétrico con las otras cinco exploraciones.

## 19. Más tarde, el mismo día: el piloto en las otras cinco

El piloto pasó a E1, E2, E3, E4 y E6. Cada una tiene un guion en `chhaxwa/parametrico/` (`montana_e1.py`, `corral_e2.py`, `cupula_e3.py`, `chullpa_e4.py` y `pirwa_e6.py`), y `piloto.py` reúne lo común: la tabla de variantes, el campo y la lámina en DXF con una matriz de cortes. `todas.py` corre los cinco. La prueba 3 entra como en E5, pero como fracción del largo de la pieza: 0,30, un tercio o 0,375. Las reglas sin fuente se marcan como del proyecto.

| Exploración | Qué cambia | Reglas | Variantes | Cumplen |
|---|---|---|---|---|
| E1 | Radio al pie, radio de la cámara, vuelo | Talud de 40° como mucho (supuesto de la prueba 1); colas cubiertas | 324 | 120 la forma; 42 con un tercio |
| E2 | Diámetro, alto del cono, pares | Pendiente de 45° o más (prueba 4); pares a 70 cm o menos en el alero, el ancho de la faja (prueba 4) | 189 | 19 |
| E3 | Radio del cuarto, alto de la pirca, vuelos de la cúpula | La pirca cubre el paso de 96 cm y su laja (prueba 3); colas cubiertas | 360 | 270 la forma; 180 con un tercio |
| E4 | Vuelo de la cámara, retiro de la pirámide, pieza del forro | Colas en el relleno; una hilada sobre la laja de cierre; retiro de 7 cm como mucho (proyecto) | 140 | 90 la forma; 50 con un tercio |
| E6 | Vuelo de la V, alto | Clave a 1,70 m o más (proyecto); lado alto de 4,6 m como mucho, el que aceptó el autor | 100 | 18 |

**Lo que encontró.**

- **E1.** El cono dibujado termina en punta justo en el borde del óculo, y las últimas hiladas de la cámara no tienen piedra encima de su cola. Con un collar de 40 cm, el talud sube a 42,1°. La cámara vuela 13,5 cm, más que un tercio de los 40 cm de la piedra, y solo cumple si la piedra vuela 0,375. Con un tercio, la que da más piso por metro cúbico de piedra vuela 12 cm, tiene un pie de 4,2 m de radio y pide 51,8 m³ de piedra, 118 parcelas de la prueba 1 en lugar de 66. Con una cámara de 2 m que vuele 12 cm, el cono cumple con la piedra de ahora, 28,9 m³.
- **E2.** Con dieciséis pares, el alero de 3,4 m de radio los deja a 1,34 m, casi el doble del ancho de una faja. El corral de 6 m necesita 32 pares; la más barata tiene un cono de 3,1 m, a 45°, con 138 m de queñua en lugar de 88 y 64 fajas. Las correas, otra salida, no están en el piloto. Ninguna fuente del proyecto dice si la queñua da pares de 3,3 m.
- **E3.** El relleno cubre las colas en todas. La actual vuela hasta 12,7 cm y cumple con un tercio. Si la champa vuela solo 0,30 de su largo, conviene volar de 8 a 12 cm: 18 hiladas, 3,44 m de alto, 8,7 m² de pie en lugar de 7,9 y unos 80 bloques más.
- **E4.** La cámara vuela 10 cm con adobitos de pie de 14 cm de fondo, y no cumple en ningún escenario. Con adobitos tiene que volar 4 cm, con nueve hiladas voladas y 2,52 m de alto. Con un forro de adobes de 40 cm, los de E5, la cámara de ahora cumple en los tres.
- **E6.** La actual, que vuela 6 cm, es la que más guarda, 5,75 m³. Con 7 cm o más, la clave baja de 1,70 m.

**Los dibujos.** Cada exploración tiene un campo (P6, P8, P10, P12 y P14) y una lámina A3 con su matriz de cortes (P7, P9, P11, P13 y P15), a 1:100, salvo E2, a 1:200. En los campos, una V marca las variantes que cumplen la forma pero piden que la pieza vuele más de un tercio. El documento suma un par de páginas por exploración y llega a cuarenta y cuatro.

**Lo que decide el autor.**

- En E1, si la montaña crece para cubrir las colas o si la cámara se achica a 2 m.
- En E2, si el techo lleva 32 pares o correas.
- En E3, cuál de las tres maneras de volar, cuando la prueba 3 dé su resultado.
- En E4, si la cámara se forra de adobes de 40 cm o se vuelve alta y angosta.

Los modelos de Blender y las láminas de detalle no cambian hasta que el autor decida.

**Uso de IA.** Claude (Anthropic) escribió los guiones y las láminas, hizo las cuentas y redactó estos textos.

## 20. Más tarde, el mismo día: lo que se decidió con el piloto

El autor eligió las correas para E2 y pidió que en E1, E3 y E4 se tomara la mejor decisión para cada exploración. Se tomaron con los criterios que el piloto ya usaba: que la variante valga en los tres escenarios de la prueba 3, que conserve lo que el autor había elegido antes y que gaste poco material para lo que da.

| Exploración | Antes | Ahora | Por qué |
|---|---|---|---|
| E1 | Pie de 3,6 m de radio, 2,6 m de alto, cámara que vuela 13,5 cm, sin collar; unos 28 m³ | Pie de 4,2 m, 2,8 m de alto, vuelo de 12 cm y collar de 40 cm alrededor del óculo; unos 52 m³, 118 parcelas | Conserva la cámara de 2,8 m, vale en los tres escenarios y da más piso por metro cúbico de piedra que la cámara de 2 m. Se descartó achicar la cámara, que cumplía con la piedra de antes |
| E2 | Dieciséis pares; las fajas cruzaban 1,34 m en el alero | Ocho anillos de correas sobre los pares, cada 64 cm a lo largo del faldón; los pares bajan 5 cm y los palos miden 1,33 m | La decisión del autor. Las correas suman 93 m, y la queñua del techo, 180 m, contra 144 con 32 pares, pero ninguna correa pasa de 1,34 m |
| E3 | La cúpula vuela de 10 a 13 cm: 16 hiladas y 3,20 m | Vuela de 8 a 12 cm: 18 hiladas, 3,44 m y siete cursos de fajas | Vale en los tres escenarios y deja 8,7 m² de pie en lugar de 7,9, a cambio de unos 80 bloques más |
| E4 | La cámara vuela 10 cm con adobitos de 14 cm: no cumple en ningún escenario | Vuela 4 cm con los mismos adobitos: nueve hiladas voladas, 2,52 m de alto y una laja que la cierra a 4 m | La pirámide queda de una sola pieza, el adobito de pie que pidió el autor, y cumple en los tres escenarios. Se descartó el forro de adobes de 40 cm |

**Lo que se rehízo.**

- **Modelos y diagramas.** `blender/formas.py` y `blender/diagramas.py` llevan las medidas nuevas. Se rehicieron los renders de E1, E2 y E3 y los diagramas de E1 a E4 y de la serie, que corre 60 cm a las otras cinco porque E1 creció. La chullpa por fuera no cambia.
- **Láminas de detalle.**
  - En la 1, el cono no cabe entero a 1:25 y se corta al norte con una línea de rotura. El paso de la boca se alarga: el dintel de lajas va de la cámara a la caja de queñua, que sigue saliendo 55 cm más allá del pie.
  - La 2 suma las correas.
  - En la 3, la cúpula y su nivel se calculan, y se quitó la cota total, que cruzaba el cuadro de rotulación.
  - La 4 pasa a 1:25, para que entre la cámara, que llega a 4 m.
- **El piloto.** En cada guion, `ACTUAL` pasa a ser la variante de ahora, y `ANTES` guarda la de antes, que el campo marca como «la de antes». En E2 se agregan las correas como sistema, y las fajas se cuentan por superficie: 33 para el techo de E2, en lugar de las 32 o 64 que salían contando por pares. Por eso en E2 cumplen 52 variantes y no 19 como en el §19, y la matriz P9 dibuja el techo con correas.
- **Textos y documento.** `exploraciones.md` suma «Lo que se decidió». Se pusieron al día sus tablas, las páginas de E1 a E4, las láminas L1 a L4 y las páginas del piloto en el documento.

La cámara de E4, alta y angosta, queda más cerca del arco apuntado de la chullpa de Acora (Squier, 1877: 353), que el proyecto ya citaba para E5. Se compara solo la forma.

**Lo que decide el autor.** Si acepta las tres decisiones que se tomaron por él. Cada guion guarda las variantes de antes, así que volver atrás es cambiar una constante.

**Uso de IA.** Claude (Anthropic) tomó las tres decisiones que el autor le pidió, cambió los modelos, los diagramas, las láminas y los guiones y redactó estos textos.

## 21. 29 de noviembre: la segunda generación, analizada

El autor propuso cuatro exploraciones nuevas, f1 a f4, «más arriesgadas, poéticas y fieles tanto a *Cosecha de piedras* como a Radić», y pidió revisar antes si eran coherentes con el proyecto y mejorarlas donde se pudiera. El análisis está en `chhaxwa/segunda_generacion.md`. No se modeló nada.

**Lo que se comprobó.** En el extracto de *Obra gruesa* están *Corral* (Radić, 2017: 204), la *Casa para el Poema del Ángulo Recto* (ibid.: 190) y *El Niño Escondido en un Pez* (ibid.: 230-231). *Meeting Point* (pp. 38-43) y *Habitación* (pp. 46-53) solo aparecen en el índice, así que no se pudo comprobar lo que las propuestas toman de ellas. El texto de la *Casa para el Poema* no habla de una rampa. *Pedra Tosca*, *La Trufa*, el *Quincho* de Iglesia y la obra de Al Borde no están en ninguna fuente del proyecto. Tampoco se encontró una «miniatura 15» con piedras colgadas.

**Lo que se propone cambiar.**

- **Nombres.** La *chhaxwa* de Bertonio es una piedra hincada en la pared para atar los palos del techo (2011 [1612]: 330). Las piedras que cuelgan de un techo pasan a llamarse lastre, hecho con la *ch'äta* que sale del muro.
- **f1.** El techo cuelga de un marco propio, como la tienda de *Corral*, y se amarra a *chhaxwa* hincadas en la pirca. Se dibuja en el tiempo.
- **f2.** Se forra con *p'ira* en lugar de un enrejado translúcido. La rampa termina en el dintel de 96 cm de la prueba 3, que ninguna de las cuatro usaba. La altura de dos metros sale de la novela (p. 30).
- **f3.** Callapos en lugar de placas metálicas, como en el plano 450 (p. 145). El riesgo estaba planteado al revés. Con los supuestos del proyecto, el empuje de un montón de 160 parcelas, unos 10 kN por metro, no amenaza codales de queñua de 8 cm. El riesgo real depende de la inclinación de las paredes y del grosor de los codales. Su falla se dibuja como el «informe montón de rocas, lodo y maderos astillados» de la p. 154.
- **f4.** Se diferencia de f1. El círculo del radio urbano decide qué tramo de pirca se vacía, y el relleno que sale es el contrapeso de la palanca. La cubierta pasa a tener un agua de 45°, como pide la prueba 4. Con 90 kg/m² supuestos, el relleno de 1,4 a 2,8 m de pirca equilibra un techo de 24 m².

**Lo que decide el autor.** Si acepta las versiones mejoradas y si f1 y f4 se diferencian o se unen. También tiene que dar las páginas o las fuentes de las referencias sin comprobar. Se recomienda empezar por f3.

**Uso de IA.** Claude (Anthropic) cotejó las propuestas con el artículo, las pruebas y el extracto de *Obra gruesa*, hizo las cuentas y redactó el análisis.

## 22. Más tarde, el mismo día: la segunda generación, modelada

El autor aceptó todo lo que propone el §21: «Aplica las mejores que sugieres, estoy de acuerdo con todo lo que dijiste». Las cuatro se modelaron, con sus diagramas, y f3 y f4 tienen su piloto. Lo que se modeló, con sus medidas y su origen, está al final de `chhaxwa/segunda_generacion.md`, en «Lo que se modeló».

- **Los modelos.** `blender/segunda.py` arma F1 a F4 y los suma a la lista de `formas.py`; `blender/diagramas_segunda.py` arma los diagramas f1 a f4 y los suma a `diagramas.py`. El diagrama de f1 muestra el corral en cuatro tiempos, en fila.
- **Lo que cambió al modelar.** La celda de f3 no puede moldearse con ichu y sacarlo después, porque la piedra suelta se viene abajo, así que se vuela y el ichu queda como forro. Las piezas largas de queñua se hacen de trozos cortos empalmados y atados, porque ninguna fuente del proyecto da su largo.
- **Los pilotos.** `parametrico/trinchera_f3.py` barre 390 variantes de f3 con la cuña de Coulomb: con los palos de 10 cm la queñua trabaja al 12 % como mucho, y con ramas de 4 cm ninguna variante cumple, porque se doblan los postes. `parametrico/palanca_f4.py` barre 330 variantes de f4 y encontró que la palanca dibujada, con 2,3 m de cola, no se equilibraba con todo el relleno del círculo (daba el 84 %) y que su viga de 14 cm trabajaría al 138 % sobre la pila. `todas.py` corre los dos con los otros cinco.
- **Lo que se decidió.** Para que f4 cumpla lo que el autor aceptó, su cola pasó a 2,9 m, las redes a 0,40 m de radio, y cada palanca se armó con dos cordones de 10 cm a 50 cm. Primero se probó un mástil con tirantes, que no sirvió porque el tirante a la punta atravesaba el techo.
- **El documento.** Suma la sección «La segunda generación»: una página de presentación con un cuadro, el diagrama de f1 en cuatro tiempos (figura 30), las cuatro exploraciones (figuras 31 a 37) y los pilotos de f3 y f4 (P16 a P19). Va antes de las fuentes, para no cambiar la numeración de las figuras de las pruebas, y llega a 58 páginas.

**Lo que dejó el modelo.** El puente de f1 es lo más arriesgado de las cuatro. Con 90 kg/m² supuestos, el cono pesa unas 4,8 t y cuelga del medio de una viga de 8,8 m de luz, cuyos cordones trabajarían con unos 230 kN, y el de abajo tira a través de empalmes atados.

**Lo que decide el autor.** Si el cono de f1 sigue colgado del puente o pasa a colgar de cuatro palos que se juntan sobre su punta, sin viga. Si f3 pasa a la variante que gasta menos queñua, con un forro de 1,2 m y palos de 6 cm. Si la rampa de f2 se alinea con el sol. Las referencias del §21 siguen sin comprobar.

**Uso de IA.** Claude (Anthropic) modeló las cuatro exploraciones, escribió los pilotos y tomó la decisión de f4, que hacía falta para que la palanca funcionara. También redactó estos textos.

## 23. Más tarde, el mismo día: las exploraciones finales

El autor eligió seis exploraciones finales: E1, E2, E3, E4, E5 y f3. E6, f1, f2 y f4 quedan como registro. Pidió cambios con dibujos e imágenes suyas, que no se suben al repositorio porque las imágenes son exploración. Al final pidió que no se rehagan los renders finales, las láminas ni el documento hasta que las exploraciones estén decididas.

- **E1.** La entrada pasa a ser una bóveda de cañón de adobe, de medio punto, de 80 cm de luz.
- **E3.** Sobre un disco de lajas, la pirámide truncada de adobitos de E4 envuelve la cúpula de champa, con la boca de E4 y el sombrero de ichu. La pirca se ensancha a 1,64 m al pie.
- **E4.** Sobre las pilas y la cama de lajas va la forma 2B entera, con sus columnas de mitad y mitad y su techo de ichu a 45°.
- **f3.** Es una montaña de 4 m de radio partida por una trinchera de 1,35 m, forrada con placas de acero corten, con troncos de queñua y un techo de ichu de un agua. El piloto, rehecho para las placas, mostró que las de 10 mm se doblarían 16 cm, y el modelo pasó a 22 mm.
- **f1.** Se modeló una versión dibujada por el autor, con postes en el relleno y sogas a redes de lastre, y después la descartó.

**Lo que se rehízo y lo que no.** Están al día los modelos (`blender/formas.py` y `blender/segunda.py`), los diagramas en código (`blender/diagramas.py` y `diagramas_segunda.py`, con una serie nueva de las seis finales) y los pilotos de E3 y f3. Las láminas L1, L3 y L4 se rehicieron antes del pedido del autor y quedan como borrador. Los renders y los diagramas de `renders/` y el documento siguen siendo los de antes. Se rehacen cuando las exploraciones estén decididas.

**Lo que decide el autor.** Si el techo de f3 queda de un agua con unos 12°, contra los 45° de la prueba 4. Si E4, que deja de ser una tumba cerrada, sigue llamándose «La chullpa». Además, tiene otras exploraciones para desarrollar aparte.

**Uso de IA.** Claude (Anthropic) modeló los cambios, rehízo los pilotos de E3 y f3, tomó la decisión de la placa de f3, que hacía falta para que cumpliera, y redactó estos textos.

## 24. Más tarde, el mismo día: f5 y f6, para contemplar

El autor trajo dos exploraciones más y pidió desarrollarlas «para contemplarlas también». Se llaman f5, *La cúpula y la trinchera*, y f6, *El anillo de piedra*, con nombres provisionales. f5 es una cúpula de piedra volada como la cámara de E1, a la que se entra por la bóveda de adobe de E1 después de una trinchera de corten entre montones, como f3. f6 es un anillo de piedra amontonada que encierra un círculo a cielo abierto, con un paso de corten cubierto por una losa plana de ichu. Las medidas están en `chhaxwa/segunda_generacion.md`. Se modelaron con sus cortes y se probaron con renders rápidos, que no se suben. Como pidió el autor, no hay renders finales, láminas ni documento.

**Lo que decide el autor.** Los nombres, el techo plano de f6, si la trinchera de f5 lleva techo y si las dos entran entre las finales.

**Uso de IA.** Claude (Anthropic) modeló f5 y f6 a partir de las imágenes del autor, hizo las cuentas y redactó estos textos.

## 25. Al final del día: las cinco exploraciones, de los bocetos del autor

El autor decidió que el proyecto tendrá cinco exploraciones, E1 a E5, y mandó un boceto anotado de cada una. Mientras se modelaban mandó una foto de una cúpula de adobe sobre una base de piedra, dos imágenes de cómo esperaba E3 y varias correcciones. E6 y la segunda generación, f1 a f6, quedan fuera, como registro. Las referencias no se suben al repositorio. Se hicieron modelos y renders de prueba, sin renders finales, láminas ni documento, como había pedido.

- **E1.** El cono pasa a ser una montaña de mampostería de piedras de todos los tamaños, juntas y asentadas en barro, con piedra chica en las juntas, y un poco redondeada. La bóveda de adobe usa adobes enteros de 40 × 20 × 10 cm y asoma 60 cm del pie, la medida que dio el autor después de ver una versión muy metida.
- **E2.** Del boceto salió una versión cuadrada, con esquinas de pirca doble y centro de tierra, palos con travesaños y techo de paja en pirámide. El autor prefirió quedarse con el corral redondo y su techo de cono.
- **E3.** La pirca redonda vuelve a 0,6 m. Encima va una cúpula de adobe por aproximación de hiladas, redondeada por fuera como media esfera con barro, con un labio alrededor del óculo y un sombrero de ichu chico sobre tres palos. La pirámide de adobitos sale de E3.
- **E4.** Vuelve la chullpa con la pirámide de adobitos de antes del techo de 2B, sin la cornisa de ichu.
- **E5.** Del boceto salió una versión con los muros largos en talud fuerte y una cubierta de lajas. El autor prefirió la de antes.

Las medidas, la respuesta a sus preguntas sobre el tamaño del adobe y el eucalipto y lo que queda abierto están en `chhaxwa/exploraciones.md`, «Las cinco exploraciones». Los diagramas en código de E1, E3 y E4 y la serie de las cinco están al día; sus imágenes en `renders/` no se rehicieron.

**Lo que decide el autor.** Si confirma las cinco tal como están en los renders de prueba, para pasar a los renders finales, los diagramas, las láminas L1, L3 y L4, los pilotos y el documento. Si E2 lleva queñua o eucalipto.

**Uso de IA.** Claude (Anthropic) interpretó los bocetos, modeló las versiones de prueba y las correcciones y redactó estos textos.

## 26. 30 de noviembre: la confirmación, los finales y una propuesta de nombres desde Churata

El autor confirmó las cinco exploraciones, con un cambio en E4: la pirámide de adobes no lleva ningún vano, y la cámara queda cerrada. Se rehicieron los renders, los diagramas, las láminas (ahora cinco) y los pilotos de E3 y del conjunto (`chhaxwa/exploraciones.md`, «La confirmación y los finales»).

Pidió además rehacer el documento final, y antes usar *El pez de oro* de Gamaliel Churata para definir el título, los nombres de las exploraciones y la redacción; después, revisar los otros textos de Churata y releer *Altiplano*. El libro que mandó es el mismo Word que se usó el 2 de noviembre (`analisis/32`). Se buscó en él, en el Word de *Textos esenciales* y en *Altiplano*. *Resurrección de los muertos* no está a mano.

**Las páginas.** El Word de *El pez de oro* no guarda la paginación del PDF: el pasaje de Wirakhocha que el PDF tiene en la p. 134 cae en la sección 167 del Word. Las citas nuevas de ese libro quedan con la página por cotejar; solo valen sin cotejo las pp. 20 y 134, cotejadas antes. En *Textos esenciales*, las secciones del Word coinciden con el índice del libro entre las pp. 90 y 123; antes y después se corren una o dos páginas.

**Lo que se encontró.**

- En *Altiplano*, Vicente Villca reza al irse de Jatun-Kolla en la sequía «con la vista clavada en el cerro, el Achachila de Jatun-Kolla» (p. 72). En la propuesta al autor se le atribuyó el rezo a Paulo Huanca, por error. El segundo capítulo se llama «El signo escalonado», y el vocabulario lo define como «Signo sagrado de Tiwanaco» (p. 163); los Villca, Huanca y Condori son «las generaciones del Signo Escalonado» (p. 38).
- En *El pez de oro* (páginas por cotejar): el retablo «Pueblo de Piedra», que empieza «Wirakocha hizo a los hombres de piedra» y termina «Y las montañas fueron pueblos»; el *Achachila* como «Jefe arcaico, o viejo»; los *chullpares*, «no meras necrópolis, u osarios: altares necrolátricos, donde adquiere el hombre conciencia de estancia y de raíz», cuya profanación es «el mayor de los delitos»; «Hay que estar en soledad de paja, de roca, de viento, para sentir la primogenitura de la tierra»; y las manos que se hacen «molde para adobar la tierra».
- En *Textos esenciales*: los *chullpares* donde la muerte «no es sino una devolución de la vida» (p. 122), y la frase de que el arte americano de su tiempo era «un arte arqueológico, un arte de desenterradores, un prurito de chullpas y de pirámides» (p. 66). En la propuesta al autor se la llamó una advertencia, y no lo es: en su contexto Churata describe ese arte y sigue con elogio hacia «la aventura de lo primitivo». No entra en el documento.

**La propuesta, que decide el autor.** Como título, «Chhaxwa. Pueblos de piedra», «Chhaxwa. Cinco retablos de piedra» o el de ahora. Como nombres: E1, *Achachila*; E2, «Soledad de paja»; E3, *Muruqu uta* (Yampara Blanco, 2019: 13); E4, «El signo escalonado»; E5, «Abecedario mural» (Churata, 2007 [1957]: 20). Los de ahora quedan como segunda opción.

**Uso de IA.** Claude (Anthropic) buscó los pasajes, hizo la propuesta, rehízo los finales y redactó estos textos.

## 27. 30 de noviembre: el título, los nombres y el documento

El autor eligió *Pueblo de piedra* como título y estos nombres: *Achachilita* (E1), «Soledad de paja» (E2), *Muruqu uta* (E3), *Aplluch* (E4) y «Abcdario mural» (E5). *Aplluch* no aparece en ninguna de las fuentes reunidas: es *chullpa* al revés, leída con la *ch* y la *ll* como una sola letra, según explicó el autor después; «Abcdario mural» se escribió tal como lo dio el autor. El documento se rehízo alrededor de las cinco, en cuarenta páginas: sale E6, sale la segunda generación, cambian los textos de E1, E3 y E4, las láminas y el piloto de E3, y entra Churata como segunda voz junto a la novela.

**Dos correcciones a la propuesta.** El rezo al *Achachila* de la p. 72 de *Altiplano* es de Vicente Villca y no de Paulo Huanca, como decía la propuesta. Y la frase de Churata sobre el «prurito de chullpas y de pirámides» no es una advertencia; no entra en el documento (§26).

**Las citas de *El pez de oro*.** Van con su retablo y, cuando lo tiene, su párrafo (§ CXXXVI), porque la versión digital no conserva la paginación; la de la p. 20 está cotejada. Quedan por cotejar con el PDF.

**Uso de IA.** Claude (Anthropic) rehízo el documento con los nombres del autor y redactó estos textos.

Más tarde, el mismo día, el autor corrigió el nombre de E4: es *Aplluhc*, *chullpa* escrita al revés letra por letra, y no *Aplluch*. Se cambió en el documento, en `chhaxwa/exploraciones.md` y en `chhaxwa/LEEME.md`.

El autor confirmó la grafía «Abcdario mural» para E5 y pidió generar el documento final, que es el de `chhaxwa/documento/chhaxwa.pdf`.

## 28. 8 de diciembre: cuatro caminos desde Proto Vernacular

El autor trajo la lámina de *Proto Vernacular*, de Pezo von Ellrichshausen (Maas Lawrence, 2026; ensayos de Hans Ibelings), y preguntó cuáles de sus veinte edificios convenía explorar. Se comprobó en las fichas de las librerías que el libro existe, con esos datos; su contenido solo se conoce por las capturas que mandó. Se propusieron cuatro caminos y el autor pidió explorarlos todos antes de decidir: V1, la casa entre peñas; V2, *Muruqu uta* con nervios; V3, Abcdario mural con la pared rayada, y V4, la casa de techo de lajas. Están en `chhaxwa/blender/caminos.py`, con renders de prueba fuera del repositorio. Lo que quedó y lo que falta está en `chhaxwa/exploraciones.md`, «Cuatro caminos desde Proto Vernacular».

La sesión empezó en un entorno nuevo, y se reinstaló Blender (bpy 5.0.1) para modelarlos.

**Uso de IA.** Claude (Anthropic) leyó la lámina, propuso los caminos, los modeló y redactó estos textos.

## 29. El mismo día: los tipos ya cubiertos, con la lógica de Pezo

El autor pidió explorar también los tipos de la lámina que las cinco ya cubrían, siguiendo la lógica de sus dibujos: la casa enterrada y la torre, el sombrero sobre la caja y la casa redonda con alero, la colmena, el iglú y las cúpulas de barro, y la plataforma escalonada. Se modelaron nueve, W1 a W9, en `chhaxwa/blender/caminos.py`, y se armó una lámina de prueba en estantes, a la manera de *Proto Vernacular*, con ellos, las cinco, V1 y V4. El detalle está en `chhaxwa/exploraciones.md`, «Los tipos ya cubiertos, con la lógica de Pezo». Nada de esto toca todavía las cinco ni el documento.

**Uso de IA.** Claude (Anthropic) leyó los dibujos, los tradujo a modelos, armó la lámina de prueba y redactó estos textos.

## 30. 16 de diciembre: las cinco, y *Chhaxwa* en su propio repositorio

El autor mandó las cinco elevaciones de E1 a E5 y dijo que se queda con ellas, las de antes de la lámina de Pezo von Ellrichshausen. V1 a V4 y W1 a W9 quedan como registro.

Pidió también que Codex, con GPT 6.3 Astra, analice el proyecto y proponga mejoras para una versión final; él hará además su versión a mano. Para eso propuso separar el proyecto del artículo. Creó en GitHub el repositorio público [Pueblodepiedra](https://github.com/JoaquinMaxCuevasVentura/Pueblodepiedra), y se le pasó la carpeta `chhaxwa/` con su historia (`git subtree split`), con la carpeta en la raíz, las rutas corregidas, un `AGENTS.md` propio para Codex y una copia de este registro, que desde ahora sigue allá. La carpeta `chhaxwa/` de este repositorio queda como estaba, y lo que se haga con ella lo decide el autor. Lo que se decidió está también en `chhaxwa/exploraciones.md`, «Las cinco y un repositorio propio».

**Uso de IA.** Claude (Anthropic) separó el repositorio, escribió su `AGENTS.md` y redactó estos textos.
