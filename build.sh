#!/bin/sh
# Package the theme into dist/walnut3.xpi
cd "$(dirname "$0")/theme" && mkdir -p ../dist && rm -f ../dist/walnut3.xpi && zip -qr ../dist/walnut3.xpi .
