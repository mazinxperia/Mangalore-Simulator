#!/bin/bash
# the vehicles of the first version again, with real surfaces. The numbers are those of the colour maps (a58_car_ids.py). args: <picture folder> [names]
cd "$(dirname "$0")"; export CARPIC="$1"; shift; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; L="/c/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/assets/lib"; declare -A M LEN
LEN[swift]=3.86; M[swift]="0:rubber,2:alloy,5:red,7:red,8:black,9:drop,10:grey,12:lamp,13:lamp,14:lamp,17:red,18:lamp,19:black,20:lamp,21:lamp,22:lamp,24:grey,25:orange,27:orange,28:lamp,29:lamp,30:lamp,31:black,32:red,33:red,34:black,35:plate"
LEN[alto]=3.43; M[alto]="0:rubber,1:rubber,2:black,3:alloy,4:paint,5:alloy,6:black,7:lamp,8:black,9:glass,10:lamp,11:orange,12:alloy,13:chrome,14:black,15:black,16:red,17:grey,18:alloy,19:orange,20:red,21:glass,22:chrome,23:chrome,24:chrome,25:grey"
LEN[honda_city]=4.44; M[honda_city]="0:black,1:chrome,2:paint,3:lamp,4:glass,5:orange,6:alloy,7:alloy,8:alloy,9:alloy,10:alloy,11:alloy,12:alloy,13:alloy,14:alloy,15:alloy,16:chrome,17:red,18:red,39:black,40:black,41:black,42:black,43:black,44:black,45:black,46:black,47:black,48:black,49:black,50:black,51:black,rest:rubber"
LEN[duster]=4.32; M[duster]="0:alloy,1:black,2:paint,3:rubber,4:drop,5:glass,6:chrome,7:black,8:drop,9:red,10:lamp,11:black,12:orange,13:lamp,14:black,15:orange,16:chrome,17:chrome"
LEN[nano]=3.1; M[nano]="0:paint,1:alloy,2:black,3:chrome,4:drop,5:drop,6:red,7:black,8:rubber,9:drop,10:black,11:drop,12:glass,13:drop,14:drop,15:orange,16:ends,17:red,18:drop,19:red,20:drop,21:drop,22:drop"
LEN[landcruiser]=4.95; M[landcruiser]="0:rubber,1:paint,2:drop,3:black,4:black,5:drop,6:alloy,7:chrome,8:black,9:black,10:rubber,11:chrome,12:chrome,13:lamp,14:ends,15:glass,16:ends,17:glass,18:drop,19:chrome,20:drop,21:red,22:black,23:lamp"
LEN[audi]=4.5; M[audi]="0:alloy,1:rubber,2:black,3:paint,4:black,5:black,6:lamp,7:lamp,8:alloy,9:black,10:glass,11:black,12:red,13:rubber,14:chrome,15:red,16:red,17:lamp,18:red,19:plate,20:lamp,21:red"
LEN[mini_truck]=4.3; M[mini_truck]="0:paint,2:grey,4:alloy,6:rubber,7:drop,8:paint,9:ends,10:glass,27:red,36:lamp,rest:black"
LEN[bus]=10.6; M[bus]="2:drop,3:black,4:paint,5:chrome,6:black,7:black,8:lamp,9:drop,10:chrome,11:grey,12:glass,13:paint,14:orange,15:chrome,16:red,17:black,18:grey,19:black"
LEN[vespa]=1.76; M[vespa]="0:paint,1:rubber,2:alloy,3:chrome,4:black,5:alloy,6:black,7:black,8:black,9:black,10:red,11:lamp,12:black,13:alloy,14:drop"
LEN[bike_red]=2.02; M[bike_red]="0:alloy,1:alloy,2:rubber,3:alloy,4:black,5:chrome,6:paint,7:black,8:alloy,9:black,10:black,11:alloy,12:black,13:alloy,14:alloy,15:black,16:lamp,17:black,18:red,19:black,20:grey,21:red,22:grey,27:red,29:drop,32:drop,33:drop,rest:alloy"
LEN[bike_rx]=2.02; M[bike_rx]="0:chrome,1:alloy,2:rubber,3:alloy,4:paint,5:chrome,6:black,7:alloy,8:black,9:alloy,10:black,13:black,14:black,15:black,16:grey,17:red,20:grey,21:grey,22:lamp,24:drop,26:drop,28:drop,29:black,rest:alloy"
LEN[auto]=2.65; M[auto]="0:pic"
N=${*:-auto swift alto honda_city duster nano landcruiser audi mini_truck bus vespa bike_red bike_rx}; i=0
for n in $N; do ( "$BL" -b --factory-startup -P a57_new_cars.py -- "$L/$n.blend" $n ${LEN[$n]} turn=90 "map=${M[$n]}" $([[ $n == vespa || $n == bus || $n == auto || $n == bike* ]] && echo nosplit) > "$CARPIC/$n.txt" 2>&1; grep "WRITTEN\|Error" "$CARPIC/$n.txt" | sed "s/^/$n /" | cut -c1-260 ) & i=$((i+1)); [ $((i%4)) == 0 ] && wait; done; wait; echo CARSDONE
