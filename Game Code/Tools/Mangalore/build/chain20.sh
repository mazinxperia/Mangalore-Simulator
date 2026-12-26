#!/bin/bash
# 24 Dec: all surfaces again with wetness, dry places under roofs, lamp light by the number Pool, better windows and roads. args: <log>
cd "$(dirname "$0")"; L="$1"; r(){ echo "== $*" >> "$L"; python mrun.py "$@" 2>&1 | cut -c1-900 >> "$L"; }
r u101_rain.py 100 anylevel
r u5_mat_roads.py 300 anylevel; r u81_clean_roads.py 400 anylevel; r u6_mat_ground.py 300 anylevel M_MG_Ground
r u7_mat_houses.py 400 anylevel; r u80_blender_walls.py 400 anylevel
r u11_mat_props.py 400 anylevel; r u12_mat_signs.py 200 anylevel; r u13_mat_far.py 200 anylevel Far_Leaf Far_Land Rail_Steel; r u14_mat_trees.py 300 anylevel; r u39_helper_mats.py 200 anylevel
r u82_water.py 200 anylevel sea river stream; r u87_free_surfaces.py 300 anylevel parents __none__; r u70_car_mats.py 200 anylevel mats
r u103_vehicles.py 300 anylevel auto plain parts
grep -n "Failed to compile Material" ../../../Saved/Logs/NorthernSkyCity.log | tail -8 | cut -c1-260 >> "$L"; echo CHAINDONE >> "$L"
