# 05. La migración digital: si cierra

## 5.1. ¿Es coherente migrar?

**La obra ya migra, y no termina en lo digital.** Su orden es repujado (analógico) → video (digital) → agua (luz) → pared (azulejo). El video es un estado intermedio: se proyecta a través del agua y vuelve a ser materia sobre una pared.

**Por eso la migración de *Contenida* es coherente solo si repite ese lugar.** Lo digital tiene que ser un estado más de la cadena, no el final limpio. Tiene que volver a pasar por el agua y volver a ser placa.

**Lista para decidir** (Acción 12). Si algún punto falla, no se migra: la caja ya es la tipografía completa.

1. **La caja está completa:** 56 celdas, 119 placas, 119 fichas.
2. **Rebeca está de acuerdo** con la versión digital y con su licencia.
3. **La procedencia viaja con la fuente:** las fichas y el colofón van dentro del archivo y a su lado (§5.3).
4. **Lo reconstruido sigue punteado** en todos los estilos digitales.
5. **No hay un estilo limpio ni un Regular:** cada estilo digital sale de un registro físico.
6. **La salida vuelve a lo analógico:** se proyecta a través del agua y se imprime como esténcil para placas nuevas (§5.5).

## 5.2. Qué se digitaliza y cómo

**Herramientas libres.** FontForge, fontTools y potrace son gratuitas, como pide Tshuma para el acceso y Mahendran para las tecnologías abiertas.

| Estilo | Registro de origen | Captura |
|---|---|---|
| Calco | Los 56 calcos | Escáner, 600 ppp, en grises |
| Placa y Cinta | Las placas, por las dos caras, y la cinta sobre el plástico | Foto con la luz rasante fija de las Acciones 4 y 6, con regla en cuadro. Probar también el escáner plano, que ilumina desde un solo lado |
| Frotado 01 … *n* | Los frotados numerados | Escáner, 600 ppp. Cada frotado es de una placa: se escanea en orden, del primero al último que se lee |
| Agua, Voz | Las fotos de las Acciones 9 y 10 | Sin corregir la perspectiva: el trapecio se queda |

**Vectorización.**

- Umbral a blanco y negro, y después potrace, con parámetros que conserven las irregularidades (por ejemplo, `--turdsize 2 --alphamax 1.0`).
- Los parámetros de cada estilo se anotan en un archivo junto a la fuente.
- A mano solo se corrigen errores técnicos, como contornos abiertos o cruzados. Ni un nodo por estética.

## 5.3. La fuente

| Parámetro | Valor | Por qué |
|---|---|---|
| Unidades por eme | 1000: el eme es el alto de la celda (136,7 mm en la placa de 150 mm) | La unidad es la celda de la cabeza del ídolo, ya no el azulejo (`03`, §3.6) |
| Avance | 900: el ancho de la celda, 0,90 de su alto | Monoespaciada: una letra, una celda. Entre palabras, una celda vacía |
| Alto de línea | 1000: ascendente 734 y descendente −266, sin interlínea | Las celdas se apilan como las filas de la retícula |
| Métricas verticales | Las cuatro líneas de la gramática: afuera 688, borde 401, fondo 0 y desagüe −221 | Las decide el pie, no una norma. Se recalculan si cambia la gramática (`simulacion/salida/gramatica/gramatica.json`) |
| Glifos | Los 56 de la caja, más `.notdef` | El juego cabe en la retícula |
| Mapa de caracteres | Las mayúsculas se escriben con los glifos de caja baja. «¡ !», el guion, las comillas inglesas y el apóstrofo quedan sin glifo | Lo que no cabe se ve como celda vacía |
| `.notdef` | La celda de la lámina, calcada a mano y escaneada | El único préstamo directo del monolito es un marco vacío |
| `¶` | El signo final de la celda 56 | Se escribe con la tecla o el atajo del calderón |
| Variantes | Cada placa de la póliza que pasó por ese estado es una variante: `a.01` … `a.09`, `e.01` … `e.08` | Cada «a» es una placa distinta |
| Alternancia | `calt`, escrito por `digital/poliza.py`: a cada signo le toca la primera placa que no aparezca antes en el verso. La regla mira 43 signos atrás, lo que mide el verso más largo del poema. Probada con HarfBuzz en los 42 versos: ninguna placa se repite. Ocupa unos 180 KB de la fuente | Es exacta para cualquier verso de hasta 44 signos. En líneas más largas, una placa puede volver más allá de esa distancia, y se dice. Si un texto pide más placas de las que hay, las que sobran toman la última: la caja se acabó. El antecedente es *Beowolf* (LettError, 1990), que cambiaba sus contornos en cada impresión |
| Estilos | Un archivo por estado: Calco, Placa, Cinta, Frotado 01 … *n*, Agua, Voz | No hay pesos interpolados: si falta el frotado 17, no hay estilo 17 |
| Superposición | Todos los estilos miden la misma celda: al cambiar de estado el texto no se mueve, y dos estados se pueden superponer (el *Calco* sobre el *Frotado*) | Es lo que hace *History*, de Typotheque, con sus capas (`11`, §11.3). Aquí sale sola de la regla de una letra por celda |
| Nodos por signo | Se fija un tope antes de dibujar, y se prueba con una sola placa escaneada | Una placa tiene miles de irregularidades. *Trixie*, hecha desde una máquina de escribir, tuvo ese problema (`11`, §11.3) |
| Nombres | Familia tipográfica *Contenida* y subfamilia con el nombre del estado (campos 16 y 17 de la tabla `name`). El campo 2 de *Calcada* dice *Regular*, porque los sistemas piden uno para agrupar la familia (`08`, §8.4) | Es el único lugar donde aparece esa palabra: un campo técnico. En los menús se lee «Calcada» |
| Descripción | El colofón de manos completo (campo 10) | La procedencia viaja dentro del archivo |
| Diseño | Todas las manos de la cadena (campo 9) | — |
| Fichas | `contenida_fichas.json`, junto a la fuente, y una nota de procedencia en cada glifo | — |
| Licencia | A acordar con Rebeca (§5.7) | — |

## 5.4. El espécimen digital

Una página web: la versión digital de la bandeja, no un catálogo.

- **Oscura.** El texto es luz verde, que en este proyecto solo existe como luz. Debajo, apenas visible, está el frotado de la pared: la retícula real, con sus grietas.
- **El texto es el poema en bucle**, línea por línea, en filas de celdas. Si va sobre la foto de la piscina, las juntas de los azulejos cortan la letra. Se usa el ciclo exacto de la póliza: dentro de un verso ninguna letra se repite igual.
- **El bloque de texto llega en trapecio**, más ancho arriba, como la proyección.
- **Tocar deforma.** Al tocar o pasar el puntero, entran ondas concéntricas desde ese punto (un filtro de desplazamiento) y se apagan en unos segundos.
  - Cuando el texto se recompone, el ciclo de variantes avanzó: vuelve, pero no igual.
  - Opcional: los puntos (el de la i, el punto final) no se deforman, como el punto de luz fijo de los videos (`01`, §1.4).
- **Sin sonido.**
- **Sin estado por defecto fijo.** La página abre en el estado siguiente al de la última visita, guardado solo en el navegador de quien mira.

Es la misma página que se proyecta en la presentación a través de la bandeja (§5.5).

## 5.5. Cómo cierra: termina y empieza

**La presentación.** Si el edificio lo permite, en la misma piscina:

- el espécimen digital, proyectado a través de una bandeja con un dedo de agua sobre la misma pared donde se proyectó el video de Rebeca;
- el pliego de agua (esquema C), colgado sobre otra bandeja;
- los frotados, repartidos al público en orden de llegada. Quien llega primero recibe el *Frotado 01*; quien llega último, casi nada. El peso de cada frotado depende de cuándo llegó quien lo recibe.

**La vuelta.** La fuente se imprime en la máquina de esténcil térmico del estudio y el esténcil sirve de calco para repujar placas nuevas. Esas placas llenan una segunda caja, cuyas fichas dicen «generación 2».

Lo digital no termina la cadena: le da la vuelta, como la mesa serif de Tshuma, que va del objeto al signo y del signo al objeto. «Termina y empieza, / termina y empieza.»

## 5.6. Herramientas y pruebas que se suman

Se recibió una propuesta de otra IA para el ecosistema digital. Esto es lo que se toma, para cuando lo digital cierre:

- **Un editor libre para revisar los contornos:** [Fontra](https://github.com/fontra/fontra), en el navegador, abre UFO. Sirve para mirar los contornos vectorizados de los calcos, no para dibujar letras.
- **Formato abierto y compiladores libres.** Además de FontForge:
  - las fuentes de trabajo en UFO, con `ufoLib2`;
  - la compilación con `fontmake`;
  - las reglas con `fontTools.feaLib`;
  - las pruebas con `uharfbuzz`, como la de la póliza.
- **La procedencia dentro del archivo.** Ya estaba prevista en la tabla `name` (campos 9 y 10). Se escribe con un script, desde el colofón de `03` (§3.11), en caja baja y sin agregarle nada.
- **Un laboratorio de discrepancias**, con placas reales, no simuladas. Cuando haya placas escaneadas, se mide:
  - **dónde se rompe el aluminio**, frente a lo que supone la gramática (`radio_chapa`, `alivio`);
  - **el quiebre de los fustes a lo largo de las sesiones**, frente al 1,6° fijo de la gramática: la mano que se cansa;
  - **cuántas frotadas resiste el ¶ hecho con los dedos.** La simulación dice 0, porque supone las presiones de un pulgar genérico: «la máquina no tiene dedos».

  Lo que se mida va a `simulacion/informe.md`, como confrontación. No corrige ninguna placa.

**Lo que no se toma de esa propuesta:**

- **Ejes variables.** No se usan ni los de frotado, agua o cinta (inventarían estados intermedios que ninguna mano hizo) ni uno «mano ↔ máquina», que metería formas de la máquina en la fuente.
- **Variantes fabricadas** («temblor», «desgaste leve»): cada variante es una placa.
- **Cuatro variantes por letra.** La póliza pide hasta 9.
- **Una «licencia comunitaria»** sin definir: la licencia se acuerda con Rebeca.
- **Una simulación de aguas someras** para la voz: la máquina ya tiene su versión de las ondas de Faraday, y se decidió quedarse con seis simuladores.
- **Reordenar el repositorio.**

## 5.7. Lo que no se hace

- **No se publica un máster limpio:** ninguna versión redibujada «bien» de las letras.
- **No se interpolan pesos.** Los frotados intermedios no se inventan.
- **No se generan letras** con inteligencia artificial ni por procedimiento. Las variantes son placas.
- **No se agregan** mayúsculas, exclamaciones ni signos fuera de la caja.
- **No se usa** el nombre del ídolo ni signos tiwanacotas.
- **No se vende sin acuerdo.** Hay dos caminos, a decidir con Rebeca:
  - **Licencia libre (SIL Open Font License):** permite usar, modificar y redistribuir, incluso en trabajos comerciales, pero no vender la fuente sola. Es coherente con el acceso que piden las dos tesis.
  - **Licencia de uso no comercial,** redactada entre ustedes. Protege más la obra y circula menos.
