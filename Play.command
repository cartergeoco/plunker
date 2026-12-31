#!/bin/sh
# Double-click to play. The first start gets everything ready.
cd "$(dirname "$0")" || exit 1
[ -d .godot/imported ] || ./plunk setup || exit 1
./plunk play
