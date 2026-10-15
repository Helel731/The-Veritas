#!/bin/bash
# The Veritas - compile the Lux Arena for FTEQW with q3map2.
#   compile_map.sh [bsp|light|all]     (default: all)
# bsp:   geometry, collision (178k clip brushes from the solid models), surfaces
# light: baked lighting - 62 gas lamps, ~600 torches and windows, faint starlight
set -e
Q=${Q3MAP2:-/home/claude/quake/netradiant-custom/install/q3map2}
BASE=${GAMEBASE:-/home/claude/quake/game}
MAP=veritas/maps/luxarena.map
cd "$BASE"
stage=${1:-all}
if [ "$stage" = bsp ] || [ "$stage" = all ]; then
	"$Q" -game quake3 -fs_basepath "$BASE" -fs_game veritas -meta "$MAP"
fi
if [ "$stage" = light ]; then   # optional: q3map2 lighting (very slow on this map); the generator bakes vertex light itself
	"$Q" -game quake3 -fs_basepath "$BASE" -fs_game veritas -light -faster -bounce 0 -samples 1 -lightmapsize 1024 -threads 2 "$MAP"
fi
