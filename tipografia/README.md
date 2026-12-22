# *Contenida*: acciones para componer una voz

Proyecto tipográfico en homenaje a *Contener una ruina: acciones para desenterrar una voz*, de Rebeca Paz Prada con CreaciónxAcuerpamiento (Artefacto Tatuajes, Sopocachi, La Paz, 22 de agosto de 2026).

**Referencias de método:**

- Vaishnavi Mahendran, *EthnoGraphemes: Scripts as Vessels for Culture* (RISD, 2020);
- Osmond Tshuma, *Afrography: Scripting Futures Anchored in Culture & Community* (RISD, 2025).

**El orden:** primero analógico. Después, digital, solo si cierra.

## La idea en siete líneas

1. **Las letras salen del pie de la lámina que Rebeca usó.** Ella tomó lo que la lámina muestra; la tipografía toma lo que la lámina dice.
2. **Lo hallado y lo reconstruido se distinguen siempre**, en línea continua y en punteado. De 55 signos, el pie da 30 y hay que reconstruir 25: entre ellos, las diez cifras, porque el pie no trae ningún número, y la z de «voz».
3. **La caja tiene 56 celdas**, las de la retícula de la cabeza en la lámina. Lo que no cabe se ve como celda vacía: la celda de la lámina, calcada a mano.
4. **Una letra, una celda.** La de la cabeza del ídolo, 0,90 de ancho por alto, medida en la lámina enderezada (`planos/`, P-11). Monoespaciada, solo caja baja: la letra de la mano, no la del monumento. La piscina no mide la letra: la recibe, y sus juntas la cortan.
5. **Las letras son placas de papel de aluminio repujado**, el material de Rebeca. Sueltas, como tipos móviles: 119 placas, 94 de ellas para componer el poema verso a verso sin repetir placa.
6. **No hay Regular.** Los estilos son estados de la letra: *Calco*, *Placa*, *Cinta*, *Frotado* (el peso se mide en frotadas), *Agua* y *Voz*. *Piel*, *Copia* y *Azulejo* quedan en pausa.
7. **Lo digital es un estado más.** Vuelve a pasar por el agua y vuelve a ser placa: «termina y empieza».

![La caja de 8 × 7](esquemas/caja_8x7.png)

## Archivos

| Archivo | Contenido |
|---|---|
| `01_la_obra_decision_por_decision.md` | Las 16 decisiones de la obra, con su procedencia. Lo que muestran los videos y las fotos. Lo que se deja afuera |
| `02_lo_que_se_toma_de_dos_tesis.md` | Qué se toma de *EthnoGraphemes* y de *Afrography*, con citas cotejadas, qué no y dónde el proyecto se aparta de las dos |
| `03_sistema_contenida.md` | **El sistema.** Nombre, nueve reglas, el cuadro de correspondencias (cada decisión de la obra y su traducción), el pie, la caja, la pauta, la familia, la póliza, el color, el signo final y el colofón |
| `03b_anatomia.md` | **La primera anatomía** (histórico: no se calca con ella). Del pie, el esqueleto; de la obra, el cuerpo: canal, desagüe, bandeja, lluvia, gotas, puntos-tesela, tildes-gota, onda, asta en la retícula, líneas con nombres de la piscina y cifras en celdas |
| `03c_gramatica.md` | **La gramática.** Anatomía base → estados. Parámetros que salen de la obra (canal, cuenca, hombro, facetas, asiento, intemperie, alivio, gota, sifón, punto de cinta), los cuatro generadores (o, l, n, a), cómo se arman con ellos los 55 signos, un estado nuevo, *Cinta*, y cómo lo hace la mano. Reemplaza a `03b` |
| `04_taller_analogico.md` | **El taller.** Trece acciones en tres cuadernos (*Desenterrar*, *Contener*, *Devolver*), con materiales, pasos, registro y seguridad; y tres en pausa |
| `05_migracion_digital.md` | Cuándo es coherente migrar, cómo digitalizar, la especificación de la fuente, el espécimen web y cómo cierra el ciclo |
| `06_etica_fuentes_y_pendientes.md` | Consentimiento, créditos, lo verificado y lo que falta verificar, y los pendientes en orden |
| `textos/pie_de_lamina.txt`, `textos/poema.txt` | Los dos textos fuente |
| `textos/inventario.md` | Hallados, reconstruidos, la caja, la póliza y los versos (generado) |
| `inventario.py` | Recalcula el inventario desde los textos |
| `esquemas/` | La caja, la pauta de calco 1:1, la ficha de hallazgo, la cadena de estados y los montajes con agua (SVG y PNG), y `plantillas_imprimibles.pdf` |
| `esquemas/generar_esquemas.py` | Regenera los esquemas con las medidas reales de la piscina |
| `simulacion/informe.md` | **La propuesta de la máquina:** el pie, la gramática y seis estados simulados con código (calco, placa, cinta, frotado, agua y voz), con sus láminas, sus 119 fichas y hasta dónde llega cada supuesto. Para confrontarla con la tuya |
| `simulacion/comprobar.py` | Mide las reglas de la letra sobre el cuerpo dibujado: que nada quede cerrado, que lo que se apoya toque el fondo, que el asiento mida lo que dice |
| `simulacion/simular.py` | Corre la simulación (`comun.py`, `desenterrar.py`, `gramatica.py`, `contener.py`, `devolver.py`) |
| `simulacion/pulso.py` | **El pulso:** las manos y la voz de la simulación son de una persona, no de una máquina. Levantan, retoman, dudan, cambian de velocidad, tienen direcciones cómodas y se cansan con la sesión. Es sutil: se ve de cerca. Son supuestos de la motricidad, para confrontar |
| `simulacion/extraer_testigos.py`, `simulacion/testigos/` | El pie en la foto de la lámina: 336 letras recortadas y enderezadas, y lo que la foto deja medir (sin la foto) |
| `07_posnansky.md` | Lo que se rescata del libro de Posnansky (tomo I, 1945), el testigo (lo que se probó y lo que quedó) y otros registros de la ruina, de dominio público |
| `08_nombres.md` | **Propuesta** de nombres: por qué seguir con *Contenida*, qué otras candidatas hay y los estilos como participios (*Calcada*, *Repujada*, *Tapada*, *Frotada 01*…) |
| `09_las_manos_no_tienen_lengua.md` | Lo que se toma de Cárcamo (el *manuaje*: las manos no tienen lengua) y de Johnson (la segunda vida de los árboles), y lo que cambia en el taller |
| `10_imagenes_de_dominio_publico.md` | Imágenes y libros de dominio público, con su ficha y su enlace: el primer libro en relieve para ciegos (Haüy, 1786), el fonógrafo y el fonautógrafo (la voz que repuja y la voz escrita), las manos de Bulwer y Bonet, las gotas de Worthington, alfabetos vecinos y dónde seguir buscando. Para mirar, no para calcar |
| `11_proyectos_afines.md` | Trabajos parecidos (Trajan, las convenciones de Leiden, Beowolf, las letras de máquina de escribir, Tinkuy) y qué se trae de cada uno |
| `12_auditoria_de_decisiones.md` | La revisión de todas las decisiones, con la obra de Rebeca como primer criterio: qué se sostiene, qué se mejoró y qué se cambió, en noviembre (la gota) y en diciembre (la letra medida) |
| `digital/poliza.py` | La póliza en OpenType: reparte las placas para que ninguna se repita dentro de un verso; la prueba con HarfBuzz |
| `laminas/` | **Las láminas de exposición:** diecisiete láminas 4:3 (PNG y PDF), al modo de las dos tesis: la obra, el sistema, el taller simulado y lo que queda |
| `informe/` | **El informe de decisiones** (.docx y PDF), con seis mapas dibujados a mano (con código) que conectan conceptos, teoría, retórica y poética en cada etapa |
| `planos/` | **Los planos de la anatomía base:** doce láminas A3, como un plano de arquitectura (cotas, ejes, niveles, cortes, detalles, cajetín), con el porqué de cada decisión de anatomía tipográfica: concepto, retórica y poética. En SVG, PDF y DXF. Es la concepción formal: la mano calca desde el pie |
| `taxonomia/` | **Las referencias, por su mecanismo:** diez láminas A3 que ordenan las imágenes de dominio público de `10` con un método tomado con cuidado de un reel de Jason Murray (operación, dominio, técnica, referencia y dónde cae en el taller). Cada técnica se dibuja como un mecanismo, nunca como la imagen; cada ficha va a puntos hasta que la mires. En SVG, PNG y PDF con enlaces |
| `aplicacion/` | **Las decisiones de la letra:** una mesa con el plano del signo, siete planos de detalle donde cada decisión de anatomía se mueve con el gesto de su dibujo, y la caja. Exporta `parametros.json` para `gramatica.py --parametros` |
| `editorial/` | **El libro:** un solo documento editorial con todo el proyecto, 225 × 250 mm (la proporción de la celda) sobre una retícula que es la caja de 8 × 7. El texto del informe, los mapas, los planos, la taxonomía y las láminas, y entre capítulos el pie letra por letra, la caja, la ficha, las 119 placas, la placa de cerca y el poema en la caja. Lo que falta hacer a mano o espera un permiso queda punteado. PDF para pantalla y para la imprenta, con su cubierta; se arma con Vivliostyle |
| `especimen/` | **El espécimen:** dieciséis páginas de 180 × 200 mm (la proporción de la celda), compuestas en Typst, como los especímenes de una familia. Como la letra todavía no existe, no compone texto con ella: muestra la caja, las letras halladas, la celda a 1:1, los estados en lugar de los pesos, las decisiones, la póliza y, rotulado, lo que propuso la máquina |
| `repujado/` | **El repujado, ensayado:** una mesa en el navegador donde la mano dibuja con el puntero y la máquina pone el aluminio: el reverso en espejo, el punzón y la base blanda, el calco, el desagüe, la rotura y la luz del registro. La manera viene de un reel de Krftoools (*Vooolume*) y la imagen, de la primera simulación. No entra en la caja |

## Estado

- **Hecho:**
  - el plan completo del proyecto y las plantillas para empezar el taller;
  - la propuesta de la máquina (`simulacion/`): el taller simulado, para confrontarla con la propuesta de la mano;
  - los planos de la anatomía base (`planos/`): la concepción formal, con el porqué de cada decisión;
  - la taxonomía de las referencias (`taxonomia/`): qué sirve de cada una y dónde cae en el taller;
  - la página de las decisiones (`aplicacion/`), para discutirlas;
  - el ensayo del repujado (`repujado/`), para probar la Acción 4 antes del aluminio;
  - el informe de decisiones, con sus mapas (`informe/`);
  - el libro, que junta todo en un solo documento (`editorial/`);
  - el espécimen, que muestra la letra mientras se hace (`especimen/`);
  - las láminas para exponerlo (`laminas/`);
  - la póliza en OpenType, probada con HarfBuzz (`digital/poliza.py`);
  - la búsqueda de proyectos afines (`11`) y dos revisiones de todas las decisiones (`12`).
- **Sin hacer:** las letras de la caja. Las hace la mano, desde la Acción 3.
- **Lo primero:** la Acción 0, hablar con Rebeca (`04`). **Lo segundo:** tres placas de prueba (Acción 4).

## Regenerar

```bash
pip install pillow numpy opencv-python-headless scikit-image scipy shapely
python3 tipografia/inventario.py                    # después de corregir textos/pie_de_lamina.txt
python3 tipografia/simulacion/extraer_testigos.py \
  RUTA/A/LA/FOTO_DEL_PIE                            # solo si cambia la foto (necesita tesseract, spa)
python3 tipografia/simulacion/gramatica.py          # la gramática: los 55 cuerpos base y la cinta
python3 tipografia/simulacion/comprobar.py          # las reglas de la letra, medidas sobre el dibujo
python3 tipografia/esquemas/generar_esquemas.py \
  --azulejo 150                                     # la placa, en mm; la pauta toma las líneas de la gramática
python3 tipografia/simulacion/simular.py            # la propuesta de la máquina (unos dos minutos);
                                                    #   con --parametros parametros.json, los ajustes de la aplicación
python3 tipografia/aplicacion/exportar.py           # los datos del pie para la aplicación
python3 tipografia/taxonomia/generar_taxonomia.py   # las láminas de la taxonomía (necesitan Chromium)
python3 tipografia/digital/poliza.py --probar       # la póliza en OpenType, probada verso por verso (uharfbuzz)
python3 tipografia/informe/mapas.py                 # los mapas del informe
python3 tipografia/informe/armar.py                 # el informe de decisiones (.docx y PDF; necesita node y docx)
python3 tipografia/planos/generar_planos.py         # los doce planos (necesitan Chromium: CHROME)
python3 tipografia/planos/revisar_encimados.py \
  tipografia/planos/svg/*.svg                       # revisa que ningún rótulo quede encimado
python3 tipografia/editorial/armar.py              # el libro (necesita `npm install` en editorial/ y Chromium)
python3 tipografia/especimen/armar.py              # el espécimen (Typst: pip install typst)
python3 tipografia/laminas/imagenes.py              # las láminas de exposición
python3 tipografia/laminas/generar_laminas.py       #   (los esquemas y las láminas necesitan Chromium: CHROME)
```
