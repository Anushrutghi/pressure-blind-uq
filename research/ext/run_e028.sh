#!/bin/bash
# Amendment 3: three MACE models and CHGNet on E028; resumable.
cd "$(dirname "$0")/../.."; L=research/ext/logs; S=research/ext/score.py; P=.venv/bin/python
lane() { $P $S mace_medium e28 --desc --worker $1 2 && $P $S mace_small e28 --worker $1 2 && $P $S mace_large e28 --worker $1 2 && .venv-chgnet/bin/python $S chgnet e28 --worker $1 2; }
lane 0 >> $L/E028_0.log 2>&1 & a=$!; lane 1 >> $L/E028_1.log 2>&1 & b=$!; wait $a; ra=$?; wait $b; rb=$?; echo "E028 scoring finished: $ra $rb"; [ $ra = 0 ] && [ $rb = 0 ]
