# Verificación del archivo

Hecha el 08.12.2026 con `herramientas/verificar_archivo.py`, sobre el commit `959ffeb` de la rama del artículo. Se rehace con la misma orden, desde la raíz del repositorio.

**Resultado: todas las comprobaciones pasan.**

| Qué se comprobó | Cuántos | Resultado |
|---|---|---|
| Los identificadores del inventario no se repiten | 1804 | bien |
| Cada estado es uno de los siete previstos, o está vacío | 1804 | bien |
| Cada archivo copiado existe y su SHA-256, su tamaño y su identificador de git son los del inventario | 1162 | bien |
| Cada registro sacado de git coincide con el contenido de su ruta en su commit | 1277 | bien |
| Cada archivo vigente de la rama (commit 959ffeb) tiene su registro y está en su lugar sin cambios | 371 | bien |
| Cada contenido que tuvo cada ruta en la historia de la rama está en el inventario | 1118 | bien |
| Cada duplicado que no se copia apunta a un archivo con el mismo contenido | 29 | bien |
| Cada archivo de versiones/ está en el inventario, o es una ficha o un índice | 1439 | bien |
| Cada carpeta de versión tiene su ficha | 264 | bien |
| Cada versión que nombra el inventario tiene su carpeta | 95 | bien |
| Los enlaces de la guía, los índices y las fichas llevan a un archivo que existe | 3658 | bien |
| Las imágenes que piden las páginas archivadas están a su lado (6 rutas ya no existían en su commit: pendientes.md) | 325 | bien |
| Fuera de archivo_del_proyecto/, la carpeta de trabajo no tiene cambios respecto de la rama | 1 | bien |
| Ningún texto del archivo trae el enlace de la carpeta privada del autor ni un correo suyo que no esté ya en el artículo | 1 | bien |

## El inventario, en números

| Prefijo | Registros | Copiados | Peso copiado |
|---|---|---|---|
| `V-` | 371 | 0 | 0,0 MB |
| `H-` | 747 | 732 | 340,6 MB |
| `D-` | 319 | 319 | 82,4 MB |
| `C-` | 123 | 111 | 32,2 MB |
| `R-` | 211 | 0 | 0,0 MB |
| `L-` | 11 | 0 | 0,0 MB |
| `N-` | 22 | 0 | 0,0 MB |

## Lo que esta verificación no cubre

- **Las piezas de la conversación** (`C-`) se comprueban contra `herramientas/conversacion.json`, que guarda su tamaño y su SHA-256 del día en que se copiaron. Su origen era la carpeta de trabajo de la sesión, que no se conserva.
- **Los canales de Are.na** (`L-`) y **la carpeta de fuentes del autor** no se abrieron: el archivo solo registra lo que dicen de ellos los documentos del proyecto.
- **Que cada Word o PDF anterior se abra bien** no se probó uno por uno: son copias exactas de lo que estaba en git.
- **Los enlaces dentro de los documentos archivados** que llevan a otros documentos (no a imágenes) apuntan a rutas del proyecto, y en una carpeta de versión pueden no resolverse. El documento vigente o la versión del mismo commit están en el inventario.
