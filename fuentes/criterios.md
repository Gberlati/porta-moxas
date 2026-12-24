# Taller del dragón
Todas las medidas son milímetros. Frente hacia −Y y Z hacia arriba. Conservar el cajón y tirador del diseño original y el dibujo de la tapa. Un piso nuevo reemplaza el techo fijo. Su rebaje recibe la tabla reversible y dos medias cañas gemelas de 206 × 66 permiten preformar en frío puros nominales de 18 y 30 mm. Dos botes con corredera diferenciados por relieve contienen arena limpia y material de armado por separado. La altura y los vaciados dejan acceso a los dedos. No exponer los plásticos a calor, fuego, ceniza ni arena usada. El accesorio opcional para ceramista se guarda y usa separado.
Validar en FreeCAD las 4 posiciones de las correderas, los encastres, el par de moldes cerrado, la extracción vertical, los diámetros, la carrera del cajón y los STEP reabiertos. Medir mallas FDM y generar imágenes desde sus geometrías.

Para reproducir la presentación con Blender 5.2, Pillow, Three.js 0.180 y esbuild instalados localmente, ejecutar desde la raíz después de generar ambos modelos. La tarjeta usa fontTools, Lato y Liberation Serif.

```sh
blender -b -P fuentes/vistas.py -- Taller Cofre Abierto Detalle Interior Guardado Molde Frascos Ceramica
node_modules/.bin/esbuild fuentes/visor.js --bundle --minify --outfile=/tmp/moxa-fc/visor.js
python fuentes/visor.py
python fuentes/tarjeta.py
```

## Versión de medio litro
Se conserva la base y se sube la tabla 31,2 mm. Dos botes extraíbles de 96 × 139,6 × 55 con patines elevados. Las dos mitades del molde descansan abiertas sobre los patines. Probar apertura y extracción de cada bote por separado, verificar el contacto de cada mitad con los dos botes y medir el espacio hasta el rebaje de la tapa. La versión de impresión usa PLA marrón y amarillo. El visor permite explorar otras combinaciones.

## Proyectos de impresión
La carpeta fuentes/flash contiene la generación de las placas. Requiere los perfiles instalados de Flash Studio 1.7.6 para Linux, FreeCAD, trimesh, Pillow y NumPy. Para regenerar las placas en una copia de trabajo, definir FLASH como ruta absoluta al ejecutable de la línea de comandos y ejecutar desde la raíz del proyecto.

```sh
python fuentes/flash/profiles.py
python fuentes/flash/split.py
cp modelos/Imprimir/03_Loto.stl fuentes/flash/
(cd fuentes/flash && "$FLASH" --load-settings "c5.json;proceso.json" --load-filaments "pla1.json" --export-3mf start.3mf --export-settings start.json 03_Loto.stl)
mkdir -p FlashStudio
python fuentes/flash/make.py 1 2 3 4 5 6 7 8
```

El archivo start.3mf es una plantilla interna de un solo filamento. Para imprimir se usan los proyectos en FlashStudio. Validar otra vez tras cualquier regeneración. El informe control/FlashStudio.json y la vista de placas corresponden a los archivos 3MF entregados, identificados por SHA-256.
