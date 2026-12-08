#!/bin/bash
# Build driver: run stages in order, record progress in logs/stage. Usage: runall.sh [first-stage]
cd /workspace/wondaos/scripts
L=/workspace/wondaos/logs
run(){ n=$1; shift; echo "run$n $(date +%H:%M)" > $L/stage; "$@" > $L/$n.log 2>&1 || { echo FAIL$n > $L/stage; exit 1; }; echo "${n}ok $(date +%H:%M)" > $L/stage; }
st=${1:-00}
[[ "00" < "$st" ]] || run 00-host bash 00-host.sh
[[ "01" < "$st" ]] || run 01-packages sudo bash 01-packages.sh
[[ "01b" < "$st" ]] || run 01b-wine sudo bash 01b-wine.sh
[ -n "$STOP_AFTER_01B" ] && exit 0
[[ "02" < "$st" ]] || run 02-assets sudo bash 02-assets.sh
[[ "03" < "$st" ]] || run 03-customize sudo bash 03-customize.sh
[[ "03c" < "$st" ]] || run 03c-win11 sudo bash 03c-win11.sh
[[ "03e" < "$st" ]] || run 03e-everest sudo bash 03e-everest.sh
[[ "03g" < "$st" ]] || run 03g-guesttools sudo bash 03g-guesttools.sh
[[ "03h" < "$st" ]] || run 03h-polish sudo bash 03h-polish.sh
[[ "04" < "$st" ]] || run 04-iso sudo bash 04-iso.sh
echo ALLDONE $(date +%H:%M) > $L/stage
