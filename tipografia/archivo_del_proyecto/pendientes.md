# Pendientes, ausencias y dudas

Lo que falta en el archivo y por qué, lo que se registra sin copiarlo y lo que solo tú puedes confirmar. Cada fila tiene su número en `inventario.csv`. [Volver al índice](README.md).

## Lo que no se archiva por decisión o por las reglas del proyecto

| Id | Qué | Por qué no está aquí |
|---|---|---|
| `N-001` | 09_las_manos_no_tienen_lengua.md | Resumía un texto inédito de Mauricio Cárcamo, que no se cita ni se resume en público sin su permiso. El resumen salió del documento el 22.12.2026. El historial de git todavía lo guarda, en el commit 22cf306. |
| `N-002` | La foto del pie de la lámina | De ella salen los testigos de simulacion/testigos/. «La foto no se sube al repositorio: solo letras sueltas» (extraer_testigos.py; 07_posnansky.md, §3). |
| `N-005` | video_ui/ | No se suben, como el video. La conversación vio 8 de estas imágenes; tampoco se copian. |
| `N-006` | 83b7a8a6-Check_out_the_full_projects_on_my_page..mp4 | No se sube: «se cita, no se sube». Se tomó el método, no la interfaz. |
| `N-007` | contenida_taxonomia.pdf | Incluye la lámina R-09 con la imagen de Scott (CC BY-ND). El historial de git todavía lo guarda, en el commit 976fbf0. |
| `N-008` | R-09_atlas.png | Llevaba, recortada y reducida, una imagen con licencia CC BY-ND (el fonautograma de Scott), que no admite obras derivadas. Salió de la lámina el 22.12.2026: queda el enlace. El historial de git todavía lo guarda, en el commit 976fbf0. |
| `N-009` | R-09_atlas.svg | Llevaba, recortada y reducida, una imagen con licencia CC BY-ND (el fonautograma de Scott), que no admite obras derivadas. Salió de la lámina el 22.12.2026: queda el enlace. El historial de git todavía lo guarda, en el commit 976fbf0. |
| `N-010` | contenida_taxonomia.pdf | Incluye la lámina R-09 con la imagen de Scott (CC BY-ND). El historial de git todavía lo guarda, en el commit 4f6c7c6. |
| `N-011` | Las imágenes del atlas | Veintitrés imágenes de dominio público. Eran veinticuatro: la tira de Scott, con licencia CC BY-ND, salió el 22.12.2026 y queda enlazada. «imagenes/ sigue fuera del repositorio (06, §6.4)». Se vuelven a bajar con taxonomia/descargar_imagenes.py. |
| `N-013` | El reel del repujado y su video | La referencia para la simulación del repujado. No está en este contenedor y no se sube: «se cita, no se sube». |
| `N-016` | Cinco imágenes de referencia editorial (primera tanda) | El guion, un cuadernillo de HEAD Genève, las páginas de los noventa, el catálogo de cine y el libro coreano, según el encargo editorial. No están en este contenedor y no se suben (06, §6.4). |
| `N-017` | Cinco imágenes de referencia editorial (segunda tanda) | El libro con forma de guion, «PAST (in)tense / future (im)PERFECT», el catálogo de un festival de cine, un libro coreano sobre la vida en Japón y una doble página de «EUROPE ©2020» de Dora Lazarevic. No se suben (06, §6.4: las referencias se citan). La conversación las vio el 19.10 y guarda copias reducidas; tampoco se copian. |
| `N-021` | «Contenedor»: posible antecedente, de otra conversación | Se presenta como «Tipografía · prototipo 0.100 · 144 caracteres · 5 ejes» a partir de Contener una ruina. Es anterior a esta conversación, que empieza el 29.09: no se archiva hasta que confirmes si es parte del proyecto. |
| `N-022` | «Vasijas»: posible antecedente, de otra conversación | Se presenta como «Contener una ruina · tipografía · segundo intento» (seis páginas: agua, cadena, espalda, placa, ruina). Anterior a esta conversación: no se archiva hasta que lo confirmes. |

## Lo que no está o no se pudo recuperar

| Id | Qué | Qué pasó |
|---|---|---|
| `N-003` | Las versiones 1 a 3 del artefacto «Gramática de Contenida» | No se pudieron leer: se archivan de la versión 4 (del registro de la conversación) a la 8 (la vigente). |
| `N-012` | La primera versión del artefacto «El repujado de Contenida» | El resumen de la conversación la nombra «v2»: la anterior no se pudo leer. |
| `N-014` | El armado intermedio del libro (.cache/) | libro.html, el texto del informe en JSON y las vistas de las páginas. Se rehace con armar.py: «Todo lo que se arma va a .cache/, que no entra en el repositorio» (README del libro). |
| `N-015` | Las dependencias de Node del libro (node_modules/) | Vivliostyle CLI 11.3.3 y lo que necesita. Se reinstalan con «npm ci» desde package-lock.json, que es vigente. |
| `N-018` | Los estados intermedios hechos con ediciones por guion | Muchos cambios se hicieron con guiones de Python o sed, no escribiendo el archivo entero: de esos queda el resultado (en git), no cada paso. Lo mismo con la edición de editorial/libro.py del 19.10 (su base es anterior a este registro). |
| `N-019` | El entorno de la sesión | Las herramientas con que se armó, se probó y se rehízo todo: no son material del proyecto. |
| `N-020` | Archivos generados e ignorados | Los ignora .gitignore; se rehacen con sus generadores (informe/armar.py, digital/poliza.py). |
| `N-026` | El registro de la conversación del 29.09 al 18.10 | No está en este contenedor. Quedan los commits, los documentos y el resumen con que sigue la conversación (19.10.2026), del que salen los pedidos sin fecha de la línea de tiempo. |
| `N-038` | El registro de la conversación del 19.10 al 12.11 | Con él se armó este archivo en noviembre y se comprobó cada pieza. Desde diciembre no está en el contenedor: esas piezas se toman del archivo de noviembre (commit 1aeb21e), byte a byte. |
| `N-040` | Los zips de entregables de noviembre y diciembre | Reúnen archivos que ya están en el repositorio, vigentes ese día: no se copian. |
| `N-041` | Los dos zips de entregables (documentos e imágenes) | Se armaron con armar_entregables.sh y se enviaron en la conversación (uno de 32 MB). No están en este contenedor; su contenido sale del repositorio de entonces (commit sin confirmar). |
| `N-042` | Herramientas de trabajo de contenedores anteriores | Se perdieron con sus contenedores. Del encargo queda la página publicada (en versiones/editorial/). |

## Lo que se registra sin copiarlo

- **Los archivos de la raíz del repositorio** (`README.md` y `.gitignore`) cambiaron 15 veces con commits de *Contenida*, pero mezclan los dos proyectos: no se copian. Cada fila dice cómo recuperarlos con `git show`.
- **11 duplicados exactos** de materiales que ya están archivados o vigentes: se anotan con el número del original. `C-025` (captura vista en la conversación: hoja1.png), `C-031` (captura vista en la conversación: hoja3.png), `C-037` (captura vista en la conversación: hoja4.png), `C-048` (captura vista en la conversación: hoja_movil.png), `C-065` (captura vista en la conversación: det_gota.png), `C-069` (Captura de prueba: figura_informe.png)….
- **La caché de Python que se subió por error** el 30.09 y se borró en `deb0435`: se anota, no se copia.
- **La lámina enderezada y el pie aparte** (8.11.2026), las dos imágenes en que se volvieron a medir las proporciones: no se suben, como la foto del pie (07, §3). Quedan sus medidas (`esquemas/celda_medida.json` y `razon_medida.json`) y P-11A, la lámina con capturas, que se arma desde ellas con `planos/proporciones_sobre_la_lamina.py` y queda en `planos/privado/`, fuera del repositorio.
- **Lo que se dejó de copiar el 22.12.2026** está en la primera tabla, con su motivo: `N-001`, `N-007`, `N-008`, `N-009`, `N-010`. Git lo guarda en sus commits: sacarlo de ahí obliga a reescribir la historia de la rama, y eso no se hizo. Los libros anteriores (`H-1046`, `H-1047`, `H-1066`, `H-1067`, `H-1070`, `H-1071`, `H-1086`, `H-1087`) reproducen en pequeño la lámina R-09 con esa imagen; se copian porque son versiones del libro, y conviene no difundirlos.

## Dudas que solo puedes resolver tú

1. **«Contenedor» y «Vasijas».** Son dos artefactos de claude.ai del 27 y el 28 de septiembre, anteriores a esta conversación. Por su texto parecen el primer y el segundo intento de esta tipografía. ¿Son parte del proyecto? Si lo son, entran como antecedentes.
2. **¿Hay algún entregable aprobado?** Ningún registro lo dice, así que nada figura como «entregable aprobado». Lo vigente es el estado actual de la rama.
3. **¿Se usó el encargo para GPT Astra 6?** Figura como «alternativa» porque no consta.
4. **¿Se borra el duplicado del artefacto del repujado** (`Y3FyvuU5q3hZjo9TW8qKor`)? Sigue publicado, con la celda de 0,84.
5. **¿Cuándo se escribieron los textos de partida** (el poema, el pie de la lámina)? El archivo solo tiene la fecha del commit en que entraron.
6. **¿Autoriza Mauricio Cárcamo que se cite su texto inédito?** Mientras no conste, no se resume ni se copia.
7. **¿Mide 0,90 la retícula de la cabeza en el impreso?** La celda sale de la lámina enderezada (8.11.2026); falta medirla con regla.

## Lo que el archivo deduce y conviene revisar

- **El `app.js` de la versión 4 en línea** se toma del commit `1eaf342` porque mide lo mismo (21 438 bytes); no se comparó su contenido.
- **Las fechas de las versiones en línea** salen de su identificador de versión, que es una marca de tiempo: con la versión 5 coincide con la publicación registrada (03:20 UTC del 30.10.2026).
- **Los generadores marcados «deducido»** en el inventario no los nombra el propio generador ni su README.
- **Lo que se retiró en `3f66520`** figura como «estado sin confirmar»: el commit dice que piel, copia y azulejo «quedan en pausa», no que se descarten.
- **Los pedidos sin fecha** de la línea de tiempo se unen a un commit por su tema y su orden.
