#!/bin/bash
# The Veritas - compile the Lux Arena for FTEQW with q3map2.
#   compile_map.sh [bsp|light|all]     (default: bsp)
# bsp:   geometry, collision (clip brushes from the solid models), surfaces. This is all the
#        map needs: the generator bakes the night lighting into the models itself.
# light: optional q3map2 lighting on top of a compiled map (very slow on this map).
# all:   bsp, then light.
# Q3MAP2 is the q3map2 program (default: q3map2 on your PATH). GAMEBASE is the folder that
# holds veritas/ (default: the fteqw folder this script sits in).
set -e
Q=${Q3MAP2:-q3map2}
BASE=${GAMEBASE:-$(cd "$(dirname "$0")/.." && pwd)}
MAP=veritas/maps/luxarena.map
cd "$BASE"
stage=${1:-bsp}
case "$stage" in
	bsp|light|all) ;;
	*) echo "usage: compile_map.sh [bsp|light|all]" >&2; exit 1 ;;
esac
if [ "$stage" = bsp ] || [ "$stage" = all ]; then
	"$Q" -game quake3 -fs_basepath "$BASE" -fs_game veritas -meta "$MAP"
fi
if [ "$stage" = light ] || [ "$stage" = all ]; then
	"$Q" -game quake3 -fs_basepath "$BASE" -fs_game veritas -light -faster -bounce 0 -samples 1 -lightmapsize 1024 -threads 2 "$MAP"
fi
