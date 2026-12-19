#!/bin/bash
# E019/E020 scoring; resumable. Two lanes.
cd "$(dirname "$0")/../.."; L=research/ext/logs; P=.venv/bin/python; S=research/ext/score.py
A() { $P $S mace_medium mptrj_enrich --ref && $P $S mace_medium ocsp2 --desc --ref --worker 0 2 && $P $S mace_large ocsp2 --worker 0 2; }
B() { $P $S mace_small ocsp2 && $P $S mace_medium ocsp2 --desc --ref --worker 1 2 && $P $S mace_large ocsp2 --worker 1 2; }
A > $L/E019_A.log 2>&1 & a=$!; B > $L/E019_B.log 2>&1 & b=$!; wait $a; ra=$?; wait $b; rb=$?
echo "E019 scoring finished: $ra $rb"; tail -2 $L/E019_A.log $L/E019_B.log; [ $ra = 0 ] && [ $rb = 0 ]
