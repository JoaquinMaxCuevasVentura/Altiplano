# 03c. La gramática: la anatomía base, antes de los estados

`03b` escribió las reglas del cuerpo de la letra, pero la máquina las aplicaba al final, sobre la silueta del testigo: primero calcaba una romana y después la gastaba, la abría y la hacía gotear. Este documento invierte el orden:

> **anatomía base → estados**

Primero se define, en vectores, cómo se comporta la forma. Recién después esa forma pasa por *Calco*, *Placa*, *Cinta*, *Frotado*, *Agua* y *Voz*.

## 1. Qué se toma del pie, y qué no

El pie da **medidas**. No da formas.

- las cuatro líneas: afuera, borde, fondo y desagüe;
- dónde van las astas;
- cuánto miden el ojo de la o y el de la a;
- a qué altura empieza el gancho de la a;
- el grueso y el fino del trazo.

Todo lo demás lo deciden los parámetros de la §2, que salen de la obra.

**El testigo de las formas sigue siendo el sustituto** (Liberation Serif), hasta que llegue el libro. El código mide el testigo, así que cambiarlo cambia las medidas, no las reglas.

**De la foto del pie, la altura de x.** Una foto cercana de la lámina deja medir el pie real, pero no calcarlo (`07_posnansky.md`, §3). La máquina toma de ella una sola proporción: sus ascendentes miden 1,71 veces la altura de x, más que en el sustituto (1,52). La zona de x de cada testigo se achata hasta esa proporción, sin mover la base, la línea de afuera ni la de desagüe. En la placa, el borde baja de 62 a 55 mm sobre el fondo. La lámina enderezada, sin la perspectiva de la cámara, da 1,74 con el mismo método: la diferencia es menor que el paso de la medida, y la razón se queda en 1,71 (plano P-11).

## 2. Los parámetros

Cada parámetro tiene un valor, controla una sola cosa y viene de una decisión de la obra. Están en `simulacion/salida/gramatica/gramatica.json`. Las medidas van en píxeles del lienzo de la placa: 4 px son 1 mm.

| Parámetro | Valor | Qué controla | De dónde sale |
|---|---|---|---|
| `canal` | 36 px (9 mm) | El grosor único del trazo: la media geométrica entre el grueso y el fino de la o, √(11,2 × 7,0) = 8,9 mm. **Sin contraste**. En la placa, es lo que queda entre los dos surcos del punzón: las orillas | El punzón y la cinta no modulan: no hay pluma (D2, D12) |
| `radio_chapa` | 0,6 canal | El radio mínimo de toda curva. Al ser mayor que medio canal, el contorno interior nunca se cruza | El aluminio se rasga en un ángulo agudo (D2) |
| `trapecio` | 0,70 | El ancho del fondo plano de cada cuenca, sobre su ancho mayor | La proyección llega en trapecio; la bandeja (D8) |
| `pared` | 0,55 | Cuánto se abomba la pared de la cuenca al bajar: 0 es recta, 1 es una vasija redonda | El vaso |
| `desague` | 3 mm | La abertura en el fondo de cada cuenca: el surco del punzón con sus lomas | «Ningún contenedor aguanta lo que contiene» (D16) |
| `hombro` | 3 | El exponente de la superelipse de los arcos altos (2 sería una elipse): el arco se tensa | La chapa curvada sobre un hombro o una clavícula (D3) |
| `hombro_caida` | 0,40 | Dónde el arco se vuelve vertical, del borde al fondo | El testigo de la n, a ojo. Falta medirlo en el libro |
| `facetas`, `quiebre` | 3 planos, 1,6° | Cada fuste tiene tres planos; cada uno se aparta 1,6° del eje, apenas visible | La placa cambia de plano al apoyarse en el cuerpo (D3). «Apenas» (D11) |
| `asiento_ancho`, `asiento_alto` | 1,35 y 0,9 canales | El pie de cada fuste se ensancha hacia el fondo en una curva cóncava | El peso se asienta en la tierra |
| `intemperie` | 0,12 canal | El radio con que se gastan todas las esquinas. Arriba no hay remates: el fuste termina en un corte | «Hoy está muy erosionado y casi no se ven esos detalles» (el pie) |
| `alivio` | 0,28 canal | El rebaje en cada encuentro interior en ángulo | Para que el aluminio no se desgarre (D2) |
| `gancho_fin` | 105° | Dónde termina el gancho alto: ya mirando abajo | Solo gotea lo que mira abajo |
| `gota_masa`, `gota_largo` | 1,4 y 2,4 canales | El terminal en gota: en su último tramo, el trazo engorda del canal a la masa. Lo que crece cae del lado de abajo, y el final se cierra en redondo. Solo gotea el terminal que mira abajo | El líquido que chorrea de la boca (D16). La forma es la del terminal en gota de las letras de máquina de escribir (§4c) |
| `gota_aire`, `gota_min` | 0,5 canal; 0,5 | El aire que la gota deja hasta el trazo de abajo. Si entera no lo deja, se achica de a un décimo; si ni a la mitad cabe, no se forma y queda el corte | Lo que chorrea necesita por dónde correr. Tapar es cosa de la cinta (D12), no de la gota |
| `sifon` | 0,6 canal | El cuello que une dos cuencas (g, 8): el trazo más fino de una letra | Vasos comunicantes |
| `cinta` | 1 canal | El ancho de la cinta, a la escala en que iguala al canal. Masking blanca, tirando a hueso claro | La cinta que tapó ojos y boca (D12) |
| `punto` | 1 canal | El punto: un trozo cuadrado de cinta, tan ancho como la cinta | Ídem: un parche, no una gota de tinta |

**Una condición geométrica que es también una condición material:** si una curva tiene un radio menor que medio canal, el contorno interior se cruza consigo mismo. Es la misma curva en la que el aluminio se rasga. `radio_chapa` cumple las dos.

## 3. Las siete partes de tu propuesta

| Parte | Cómo entra | Qué se ajustó |
|---|---|---|
| 1. **La cuenca** (o, d, p, b, e) | Arriba, el ojo del pie. Abajo, la pared baja abombada (`pared`) hasta un fondo plano (`trapecio`), y el fondo se abre (`desague`) | Nada |
| 2. **La banda facetada** (l, i, t, h) | Fustes en tres planos, con quiebres de 1,6° | La cinta no entra aquí: tiene su propio estado (§5). Si el fuste fuera cinta, las curvas también serían facetas, y eso contradice al punzón |
| 3. **El desborde gravitacional** (a, c, f, r) | Un terminal en gota: el trazo mismo engorda hacia su final y hacia abajo | Primero fue un disco con cuello, colgado a plomada de un corte. Se cambió: era una pieza puesta sobre la letra, no una parte de su anatomía (§4c) |
| 4. **El pliegue dermometálico** (n, m, h) | El arco es una superelipse de exponente 3: tenso, achatado | Nada |
| 5. **La asimetría de la intemperie** | Arriba, corte sin remate. Abajo, asiento | Sin «siglos de viento en Akapana»: no sabemos dónde estuvo el ídolo (el pie supone Pumapuncu). La fuente es el pie: «muy erosionado» |
| 6. **El sifón** (g) | Se define al derivar la g: dos cuencas unidas por un canal estrangulado, como vasos comunicantes | Sin la *challa* invertida. Las lecturas rituales no se vuelven operaciones del proyecto (`01`, §1.6). Queda la física del sifón |
| 7. **El alivio de rasgado** (v, w, k, x) | Parámetro `alivio`, para los encuentros en ángulo | En los cuatro generadores no aparece: todo encuentro es tangente (el arco sale del fuste en su misma dirección, siguiendo su quiebre), y un encuentro tangente no tiene rincón que rasgar |

## 4. Las curvas maestras de los cuatro generadores

Cada generador es una lista de **trazos**: ejes (poligonales densas) que se engrosan con el ancho del canal. A eso se suman **formas** (asientos y gotas) y se restan **alivios**. Después, todo se gasta con el radio de `intemperie`. El código está en `simulacion/gramatica.py`.

**o: la cuenca.** Es un solo trazo abierto.
1. Del pie: el ancho y la altura del ojo.
2. La mitad de arriba es una elipse con esas medidas: es la del pie.
3. En cada lado, desde el punto más ancho, la pared baja en una curva (una Bézier cúbica). Sale vertical y llega horizontal al fondo, sobre la línea de fondo. El fondo plano mide `trapecio` del ancho mayor.
4. En el centro del fondo, el trazo se corta: el desagüe.

**l: el fuste.**
1. Del pie: la posición del asta y su altura.
2. El eje baja en tres planos, con quiebres de `quiebre`.
3. Arriba termina en un corte plano.
4. Abajo se ensancha en el asiento: dos curvas cóncavas que van de 1 a 1,35 canales (de 8,9 a 12 mm) y terminan en un canto que la intemperie redondea.

**n: el hombro.**
1. Del pie: las dos astas y la altura del arco.
2. Fuste izquierdo, desde el borde.
3. El arco es media superelipse de exponente `hombro`. Sale del fuste izquierdo en su misma dirección, se tensa arriba y baja como fuste derecho.
4. Los dos fustes terminan en asiento.

**a: todo junto.** Es la suma de los otros tres.
1. Del pie: el asta, el ojo y el extremo del gancho.
2. **El gancho** es un hombro que baja por el fuste hasta el asiento. Del otro lado termina a los 105°, mirando abajo, y ahí el trazo engorda en gota.
3. **La cuenca** tiene arriba el ojo del pie, sin correrlo: es una medida. Abajo, pared abombada y fondo plano. Se abre en el punto más bajo del ojo, y el fondo sigue hasta el fuste.
4. **La gota se adapta a la cuenca**, y no al revés: si no deja medio canal de aire, se achica.

Así la o, la l y la n dan las piezas de las demás letras: la cuenca, el fuste y el hombro. La a prueba que se pueden combinar.

**La lámina:** `simulacion/salida/20_gramatica.png`. Cada generador se ve en seis columnas:
1. el testigo con sus medidas;
2. las curvas maestras, con sus nodos;
3. el cuerpo en vectores (también en `gramatica/<letra>.svg`);
4. el calco que haría la mano;
5. la cinta puesta;
6. la cinta arrancada.

## 4b. De los cuatro generadores a los 55 signos

Los otros 51 signos no se dibujan uno por uno: se arman con las partes de los generadores. Es el método con que Agüero, Uribe y Berenguer (2003) leen la litoescultura de Tiwanaku: los **elementos** se combinan en **motivos** y los motivos en **figuras**. Aquí, las partes se combinan en signos. Del pie se toma solo dónde va cada parte y cuánto mide.

**Las partes:**

| Parte | Viene de | Está en |
|---|---|---|
| La **cuenca**, con su desagüe | la o | b, d, p, q, a, e, g, 0, 4, 6, 8, 9 |
| La cuenca **abierta** | la o, sin cerrar | c, e, u, j, t |
| El **fuste**, con asiento si llega al fondo | la l | casi todas |
| El **hombro** | la n | h, m, r, f, s, 2, 3, 5, 6, 9, ?, ¿ |
| El **gancho** con su **gota** | la a | a, á, c, f, r, s, y, 2, 3, 6, ?, la coma |
| La **recta**, con **alivio** en cada rincón agudo | nueva | k, v, w, x, y, z, 1, 2, 4, 5, 7, « » |
| El **punto**: un trozo cuadrado de cinta | la cinta (D12) | i, j, ü, punto, coma, ;, :, …, ?, ¿ |
| La **tilde** en gota | la gota | á, é, í, ó, ú |
| La **onda** | el agua tocada (D15) | ñ |
| El **sifón**: dos cuencas comunicadas | la cuenca, dos veces | g, 8 |
| La **celda**: un marco con desagüe, a un canal del borde | la cabeza del ídolo | las diez cifras |

**Las reglas de la derivación:**

1. **Todo lo cerrado es una cuenca y se abre abajo.** La e y el 4 se abren en su barra; el 8, en el ojo de abajo; la cola del 9 no llega a cerrar.
2. **Solo gotea lo que mira abajo, y tiene dónde caer.** Un terminal que mira arriba termina en un corte: la gravedad no se da vuelta. La gota es el trazo mismo, no una pieza colgada. Si no tiene lugar, se achica; si ni así cabe, queda el corte.
3. **Los dobles opuestos varían.** En la litoescultura de Tiwanaku, las figuras enfrentadas a veces son idénticas y a veces varían (Agüero, Uribe y Berenguer 2003). Aquí se toma la variación.
   - La ¿ no es la ? dada vuelta: su gancho está abajo y no gotea.
   - El 9 no es el 6: su trazo baja y termina en un corte.
   - Las » se arman con su propio azar.
4. **La coma es un punto de cinta del que cae una gota.** Es la única gota suelta, con cuello: la cinta no es un trazo, y lo que cae de ella ya se soltó.
5. **Las cifras son elzevirianas**, cada una en su celda: el 6 y el 8 suben; el 3, el 4, el 5, el 7 y el 9 bajan del fondo. En la lámina, la celda es un rectángulo dentro de otro, vacío; aquí la cifra ocupa el lugar del de adentro.
6. **Lo que se apoya, se apoya.** La v y la w bajan hasta tocar el fondo: el radio de la chapa les recorta la punta, y sin corregirlo quedaban flotando.
7. **Lo reconstruido usa las mismas partes.** Solo cambia la ejecución: se calca y se repuja a puntos.

La receta de cada signo está en `simulacion/salida/gramatica/gramatica.json` y en `simulacion/informe.md`. Los 55 cuerpos base están en `simulacion/salida/21_gramatica_caja.png`. `simulacion/comprobar.py` mide estas reglas sobre el cuerpo dibujado, signo por signo.

## 4c. El terminal en gota: de dónde sale

La primera gota de la gramática era un disco de 1,25 canales con un cuello de 0,55, colgado a plomada de un corte plano, sin seguir la dirección del trazo. Tenía dos defectos:

- **No era anatomía.** Era una pieza puesta sobre la letra. Ningún terminal tipográfico tiene un cuello más fino que su trazo.
- **No cabía.** Medía 1,74 canales de alto y el ojo de arriba de la «s» mide 1,6: lo tapaba, y también el del «2» y el del «3».

La tipografía ya tiene esta parte, y se llama igual: el **terminal en gota** o lágrima. Se midió en tres fuentes de licencia abierta, con el grueso mayor del terminal sobre el grueso mediano del trazo, en letras de 400 px:

| Fuente | Qué es | El terminal sobre el trazo |
|---|---|---|
| Courier Prime (SIL OFL) | De máquina de escribir, de trazo único y monoespaciada | a 1,11 · r 1,14 · c 1,23 |
| Newsreader (SIL OFL) | Romana con contraste | a 1,28 · r 1,36 · c 1,56 · f 1,58 (sobre el asta) |
| Liberation Serif (SIL OFL), la sustituta del pie | Romana de periódico | No tiene gota: termina en pico |

**Lo que pide la obra.** En la acción, el líquido que se vierte en la boca no queda colgando: *chorrea* (D16). Corre por el cuerpo y se junta en el borde de abajo. Y el poema de la obra está compuesto en una letra monoespaciada de máquina de escribir, «con el borde corrido como tinta que se expande» (`01`). Las dos cosas piden lo mismo: una gota que sea el propio trazo, engordado, y no una pieza colgada. La tradición tipográfica solo da la manera de dibujarla.

En las dos que tienen gota, el terminal es el trazo mismo, que engorda hacia su final. Así es también en la letra «New Model Remington» del catálogo de American Type Founders de 1912 (*American Specimen Book of Type Styles*, p. 851; en Internet Archive, `americanspecimen00amerrich`, imagen n866): trazo único, una letra por celda, y los terminales de la c, la f, la r y la y engordados. En la a no se aprecia. Es la clase de letra en que está compuesto el poema de la obra.

**La regla nueva:**

1. En los últimos 2,4 canales, el ancho del trazo pasa del canal a 1,4 canales, de a poco.
2. Lo que crece cae del lado de abajo del trazo: si el trazo va horizontal, todo abajo; si cae a plomo, parejo. Es lo que chorrea: se junta abajo.
3. El final se cierra en redondo.
4. Si la masa no deja medio canal de aire hasta el trazo que tiene abajo, se achica. Si a la mitad tampoco cabe, no hay gota. La gota no tapa: tapar es cosa de la cinta (D12).

La sustituta no tiene gotas, así que la gota no es una medida del pie: es forma de la obra. Queda por ver en el libro cómo terminan la a, la c, la f y la r del pie real.

## 5. Un estado nuevo: *Cinta*

La cinta que tapó ojos y boca (D12) tiene sus propias leyes. La simulación las aplica sobre las curvas maestras:

| Ley | Cómo se simula |
|---|---|
| **Masking blanca, tirando a hueso claro** | Papel crepé con arrugas finas a lo ancho, casi opaco. Se pone sobre el plástico negro de la plataforma (D8), donde se ve |
| **Ancho constante** | Cada tramo es una banda del ancho de `cinta` |
| **No curva en su plano** | La curva maestra se vuelve tramos rectos: se simplifica con una tolerancia de 0,3 del ancho. Para girar, la cinta se pliega (el pliegue sigue la bisectriz del giro) o se superpone otro tramo. Donde hay dos capas, la luz pasa por dos capas |
| **Memoria de adhesión** | Arrugas cortas junto a cada pliegue |
| **Se corta con la mano** | Los extremos quedan dentados |
| **Se arranca** | Deja el rastro del adhesivo, más oscuro donde hubo dos capas |

**La cinta no hace gotas ni asientos.** Solo sigue los trazos. En la cinta, la letra pierde lo que la gravedad le había dado.

**Dónde va en la cadena.** Después de la placa: en la obra, la cinta y las placas estuvieron sobre el cuerpo al mismo tiempo. Tapar es un gesto de *Contener* (Acción 6). La cadena queda así:

> calco → placa → cinta → frotado → agua → voz

**Qué se usa de la obra:** el material, no el rostro de Rebeca. La cinta se pone sobre plástico negro, papel o la placa, nunca sobre una cara.

En la simulación, la cinta corre sobre los 55 signos: `simulacion/salida/07_cinta.jpg`. Cada ficha cuenta sus tramos y sus pliegues.

## 6. Qué cambia respecto de `03b`

| En `03b` | En la gramática |
|---|---|
| El trazo del testigo, con su contraste | El canal: **un solo grosor**, sin contraste |
| La bandeja con paredes rectas | La pared abombada, controlada por `pared` (con 0 vuelven a ser rectas) |
| La lluvia gasta, más arriba que abajo | La intemperie: corte arriba y asiento abajo, con un radio de desgaste |
| El asta cae en una línea de media tesela | Sale: la tesela ya no es unidad de medida |
| La media caña de la piscina en la panza | El radio de la chapa: la curva mínima la pone el aluminio, no el zócalo |
| El marco de la letra: el azulejo | **La celda de la cabeza del ídolo**, 0,90 de ancho por alto, como el `.notdef` (medida en la lámina enderezada: plano P-11) |
| Las juntas de la pared | Solo en el estado *Azulejo*, cuando la letra llega a la pared (en pausa) |

**Se quedan:**
- el desagüe;
- las gotas;
- los puntos, las tildes y la virgulilla de `03b`, hasta que se deriven los signos que los llevan;
- las cifras en celdas;
- los nombres de las líneas: fondo, borde y desagüe son palabras de cualquier vasija.

## 7. Lo que falta

1. **Medir en el libro** lo que hoy es a ojo: `hombro_caida`, el grueso y el fino, y la proporción de la celda. El artículo de Agüero, Uribe y Berenguer da la pista: Posnansky 1945, vol. 2, figs. 100, 101a, 101b y 102a.
2. **Las descendentes del pie.** La letra usa las de la sustituta (0,55 de la altura de x); en la foto miden 0,43. Se cambian con el impreso medido (`03`, §3.6).
3. **Confrontar con la mano:** la mano puede discutir cada decisión en la aplicación (§8). Lo que cambia viaja en `parametros.json`, y todo el juego se rehace.
4. **Los terminales del pie.** La sustituta termina en pico, sin gota. Falta ver en el libro cómo terminan la a, la c, la f y la r del pie: si tienen gota, se mide; si no, la gota sigue siendo de la obra (§4c). La discrepancia de la gota de la a que encontraron los planos (2,2 mm libres en lugar de 3,5) se resolvió al rehacer la gota: ahora la gota se adapta y el ojo no se corre.

## 8. Los planos y la página de las decisiones

**Los planos** (`planos/`) dibujan esta gramática como un plano de arquitectura: doce láminas A3, con cotas en milímetros de la placa y en unidades de la fuente, ejes, niveles, cortes del repujado y detalles. Cada decisión de anatomía tipográfica (contraste, ojo, apertura, terminales, remates, hombro, sobrepaso…) lleva un número en el dibujo y su porqué en la columna: concepto, retórica y poética. Son la concepción formal; la letra de la caja la calca la mano desde el pie.

**La página** (`aplicacion/`) arma la gramática en JavaScript, en el mismo orden que Python. Se simplificó: una mesa con el plano del signo elegido, la caja y **nueve decisiones** que la mano puede discutir. Cada una se mueve en el plano de detalle de su parte, con las convenciones de los planos y el gesto de su dibujo:

- la altura de x: el nivel del borde sube y baja;
- el canal (el contraste: ninguno): el corte del surco se ensancha;
- el fondo plano y la pared de la panza: la esquina del fondo se abre y la pared se tira de su tirador;
- la tensión del hombro y dónde arranca: el arco se tensa entre la elipse y n = 5, y el arranque baja por la pata;
- el quiebre del asta: el primer plano se aparta del eje;
- la intemperie (los remates): el radio se acota desde su centro;
- la gota: el trazo engorda hacia su final, del lado de abajo.

Cada dibujo usa las fórmulas de la gramática: la obra va en tinta y continua; lo que se aparta, en violeta y a puntos, como lo reconstruido. No es un panel de deslizadores: la interfaz se hizo a la medida de esta letra, que es el método de un reel de Aimeric sobre *Ultravaria* (una tipografía paramétrica con una interfaz inventada para ella). Se toma el método, no la interfaz.

Lo que fija el material (el radio de la chapa, el desagüe del punzón, el alivio, el asiento, el gancho a 105°, el largo y el aire de la gota, el sifón, la cinta) no se mueve: se dice por qué. Los simuladores de los estados se sacaron; los estados los hace la mano.

- **Cómo vuelve a Python:** como `parametros.json`, con solo los ajustes. Se usa con `gramatica.py --parametros` y `simular.py --parametros`. Con los mismos ajustes, los contornos de los 55 signos coinciden con los de Python: la página repite el azar de las recetas. Sin contar el píxel del borde, que cada lenguaje pinta a su modo, la mayor diferencia no llega al 0,01 % del área de un signo (`aplicacion/comparar.js`).

**Lo que aparece al mover:**

- **Con intemperie, las cifras pierden su celda.** Si la intemperie pasa de 0,175 canales, se borra la celda de las cifras: su trazo mide 0,35 canal, y el desgaste se come todo lo que tenga menos del doble de su radio.
- **Con otra altura de x cambia el canal.** El canal sale del fino de la o, que se achata con la zona de x.

## 9. Cómo lo hace la mano

Se aplica en el calco (Acción 3), en este orden, sobre la ampliación del pie. Las medidas son para una placa de 15 cm. No hace falta clavarlas: si la mano hace otra cosa, tiene razón la mano, y se anota.

1. **Calcar el esqueleto.** El contorno de la letra hallada, con el fondo de la pauta sobre la base del pie y el borde sobre su altura de x.
2. **Emparejar el trazo.** El pie tiene gruesos y finos; la letra, un solo grosor: unos 9 mm entre orilla y orilla.
3. **Gastar los remates.** Arriba, un corte recto. Abajo, el asta se ensancha apenas: de 9 a 12 mm. Todas las esquinas, redondeadas.
4. **Rehacer la mitad baja de cada ojo.** Desde el punto más ancho, la pared baja y se abomba, y llega a un fondo plano que mide siete décimas de ese ancho.
5. **Hacer las gotas** en los terminales que miran abajo. En los últimos 2 cm el trazo no se corta: engorda de 9 a 12 mm, del lado de abajo, y cierra en redondo. Si la gota tapa el ojo, se achica.
6. **Cambiar puntos y tildes.** Los puntos, por cuadrados de 9 mm; las tildes, por gotas con la punta arriba.
7. **Rebajar los rincones agudos** (k, v, w, x, y, z): un círculo de unos 5 mm en el vértice de adentro. Es para que el aluminio no se rasgue; si en la prueba no se rasga, no hace falta.
8. **Enmarcar las cifras.** Un marco fino, a unos 9 mm del borde de la celda.
9. **Abrir el desagüe.** En el punto más bajo de cada contorno, borrar 3 mm de línea.
10. **Centrar.** La letra va al medio de la celda, sin estirarla.

En el repujado (Acción 4), el punzón repasa ese contorno por el reverso y se detiene 3 mm antes de cerrarlo.
