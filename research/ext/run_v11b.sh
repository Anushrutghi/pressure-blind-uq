#!/bin/bash
# Amendment 2: CHGNet on E025, E024, E019. Starts when run_v11.sh has ended; resumable.
cd "$(dirname "$0")/../.."; L=research/ext/logs; while pgrep -f run_v11.sh > /dev/null; do sleep 60; done
lane() { for s in e25 e24 ocsp2; do .venv-chgnet/bin/python research/ext/score.py chgnet $s --worker $1 2 || return 1; done; }
lane 0 > $L/V11b_0.log 2>&1 & a=$!; lane 1 > $L/V11b_1.log 2>&1 & b=$!; wait $a; ra=$?; wait $b; rb=$?; echo "CHGNet scoring finished: $ra $rb"; tail -qn2 $L/V11b_*.log; [ $ra = 0 ] && [ $rb = 0 ]
