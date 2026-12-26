#!/bin/bash
# makes the 8 invented people of the town (MetaHuman base people with new skin, hair, body), builds them and writes their bodies for the clothes. args: <log> [ids]
cd "$(dirname "$0")"; L=$1; shift; r(){ local t=$(date +%s); local o=$(timeout 330 python mrun.py "$@" anylevel 2>&1 | tail -c 420); echo "== $(date +%H:%M:%S) $1 $2 $(( $(date +%s)-t ))s: $o"; }
e(){ cat > /tmp/empty.py <<'Q'
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mangalore/Maps/Empty')
Q
timeout 200 bash mrestart.sh nolevel | tail -1; python mrun.py /tmp/empty.py 60 anylevel; }
declare -A P
P[P1]="base=Jorge u=.70 v=.80 h=166 waist=104 hair=Hair_S_SideSweptFringe must=Mustache_M_Stubble brow=Eyebrows_M_Thick grey=.12"
P[P2]="base=Victor u=.72 v=.84 h=170 hair=Hair_S_Casual must=Mustache_S_Full brow=Eyebrows_M_Natural"
P[P3]="base=Walter u=.70 v=.84 h=164 hair=Hair_S_HairLoss must=Mustache_L_Stubble brow=Eyebrows_L_Scraggly grey=.92"
P[P4]="base=Lorenzo u=.70 v=.80 h=171 hair=Hair_S_SweptUp beard=Beard_S_Stubble brow=Eyebrows_M_Full"
P[P5]="base=Sunita u=.68 v=.83 h=158 hair=Hair_S_LowPonytail brow=Eyebrows_M_Natural"
P[P6]="base=Vivian u=.66 v=.76 h=161 hair=Hair_S_LowPonytail brow=Eyebrows_M_SlightArch"
P[P7]="base=Lani u=.68 v=.80 h=153 hair=Hair_S_Updo brow=Eyebrows_M_Thin grey=.72"
P[P8]="base=Etta u=.72 v=.80 h=160 hair=Hair_S_UpdoBuns brow=Eyebrows_M_Natural"
{ n=0; for i in ${@:-P1 P2 P3 P4 P5 P6 P7 P8}; do r u53_person.py 160 id=$i ${P[$i]}; r u43_build_person.py 320 name=$i q=MEDIUM; r u46_export_man.py 90 name=$i; n=$((n+1)); [ $((n%3)) == 0 ] && e; done; echo PEOPLEDONE; } > "$L" 2>&1
