#!/bin/bash
# The Veritas - compile the space map (written by tools/make_space_map.py) for FTEQW with q3map2.
#   compile_map.sh [bsp|light|all]     (default: all)
# bsp:   geometry, collision and surfaces.
# light: lighting (the map is tiny, so this takes seconds).
# all:   bsp, then light.
# Q3MAP2 is the q3map2 program (default: q3map2 on your PATH). GAMEBASE is the folder that
# holds veritas/ (default: the fteqw folder this script sits in).
set -e
Q=${Q3MAP2:-q3map2}
BASE=${GAMEBASE:-$(cd "$(dirname "$0")/.." && pwd)}
MAP=veritas/maps/darkspace.map
cd "$BASE"
stage=${1:-all}
case "$stage" in
	bsp|light|all) ;;
	*) echo "usage: compile_map.sh [bsp|light|all]" >&2; exit 1 ;;
esac
if [ "$stage" = bsp ] || [ "$stage" = all ]; then
	"$Q" -game quake3 -fs_basepath "$BASE" -fs_game veritas -meta "$MAP"
fi
if [ "$stage" = light ] || [ "$stage" = all ]; then
	"$Q" -game quake3 -fs_basepath "$BASE" -fs_game veritas -light -fast -samples 2 -threads 2 "$MAP"
fi
