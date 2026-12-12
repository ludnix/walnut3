#!/bin/sh
# Rebuild walnut3.xpi (a zip of theme/) at the repo root.
cd "$(dirname "$0")/theme" && rm -f ../walnut3.xpi && zip -qr ../walnut3.xpi .
