#!/bin/bash
# V11 scoring; resumable; two lanes.
cd "$(dirname "$0")/../.."; L=research/ext/logs; P=.venv/bin/python; S=research/ext/score.py; I=research/ext/iso.py
lane() { w=$1
 $P $S mace_medium e25 --desc --worker $w 2 && $P $S mace_small e25 --worker $w 2 && $P $S mace_large e25 --worker $w 2 && \
 $P $S mace_medium e24 --desc --worker $w 2 && $P $S mace_small e24 --worker $w 2 && $P $S mace_large e24 --worker $w 2 && \
 $P $S mace_medium e21m --desc --worker $w 2 && $P $S mace_small e21m --worker $w 2 && $P $S mace_large e21m --worker $w 2 && \
 $P $I mace_medium e21m --worker $w 2 && $P $I mace_medium e24_iso --worker $w 2 && $P $S mace_omat omat_ref --ref --worker $w 2; }
lane 0 > $L/V11_0.log 2>&1 & a=$!; lane 1 > $L/V11_1.log 2>&1 & b=$!; wait $a; ra=$?; wait $b; rb=$?
[ $ra = 0 ] && [ $rb = 0 ] || { echo "V11 failed: $ra $rb"; tail -3 $L/V11_0.log $L/V11_1.log; exit 1; }
$P $S mace_omat ocsp_ot --desc --worker 0 2 >> $L/V11_0.log 2>&1 & a=$!; $P $S mace_omat ocsp_ot --desc --worker 1 2 >> $L/V11_1.log 2>&1 & b=$!; wait $a; ra=$?; wait $b; rb=$?
echo "V11 scoring finished: $ra $rb"; [ $ra = 0 ] && [ $rb = 0 ]
