#!/bin/bash
set -eu
montage -font /usr/share/fonts/truetype/lato/Lato-Semibold.ttf -pointsize 27 -background '#f9f4eb' -fill '#492d20' \
 -label '1   Marrón y beige' vistas/1.png -label '2   Negro y plateado' vistas/2.png \
 -label '3   Celeste y negro' vistas/3.png -label '4   Negro y amarillo' vistas/4.png \
 -depth 8 -tile 2x2 -geometry 740x592+14+12 vistas/Colores.png
