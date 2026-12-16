#!/bin/sh
set -eu
cd "$(dirname "$0")"
blender -b --python-exit-code 1 -P blender/build_and_render.py -- "$@"
python3 blender/finish.py
