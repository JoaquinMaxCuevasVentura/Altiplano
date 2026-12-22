# Verificación del archivo

Se corrió el 2026-12-22 21:43 UTC sobre el commit `0dce2b8` (con lo que hubiera sin commit), con `herramientas/verificar_archivo.py`.

**Resultado: todo correcto, salvo lo que no se comprobó.**

| Comprobación | Resultado | Detalle |
|---|---|---|
| Números únicos en el inventario | correcto | 2377 filas |
| Las copias están y tienen el contenido del inventario | correcto | 1672 archivos: SHA-256, tamaño y hash de git |
| Cada copia de git es la de su ruta en su commit | correcto | 2185 archivos: git cat-file <commit>:<ruta> da el mismo blob |
| Lo vigente está en su lugar, sin cambios | correcto | 652 archivos iguales a 0dce2b8 |
| Lo que está en línea es lo que sirvió claude.ai | correcto | 3 de 4 con el SHA-256 informado al descargarlas; la página v4 sale del registro de la conversación (L-001); de las últimas publicaciones se guarda la fuente que se publicó, sin el envoltorio de la plataforma (L-003, L-004, L-005, L-008, L-009, L-010) |
| Lo de la conversación y lo que estaba en línea siguen siendo lo del archivo de noviembre | correcto | 148 piezas con el SHA-256 que tenían en 1aeb21e, comprobado entonces contra el registro; publicadas después: L-005, L-010 |
| Lo de la conversación es lo que quedó en su registro | no se comprobó | hace falta el registro de octubre y noviembre (--conversacion); 85 copias |
| Los originales siguen intactos | correcto | fuera de tipografia/archivo_del_proyecto/, nada difiere de 0dce2b8 |
| Todo lo del archivo está en el inventario | correcto | 1672 copias registradas |
| Los enlaces internos funcionan | correcto | 1267 enlaces de los documentos del archivo y 292 imágenes que muestran los Markdown archivados. Además, 19 enlaces comunes de documentos archivados apuntan al proyecto de entonces, fuera de su carpeta: se abren con git (ver README). |
| Lo que no se copia por permiso o licencia no está | correcto | 5 archivos registrados sin copiar |
| Lo ausente y las dudas están en pendientes.md | correcto | 42 registros N- |
| Las relaciones nombran filas que existen | correcto |  |
| Sin direcciones de correo ni colas de commit en lo que escribe el archivo | correcto | 168 documentos del archivo y 61 copias de la conversación y en línea |

[Volver al índice](README.md).
