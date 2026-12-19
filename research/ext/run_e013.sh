#!/bin/bash
# E013 scoring queue; resumable: rerun after any interruption.
cd "$(dirname "$0")/../.."; L=research/ext/logs
A() { .venv/bin/python research/ext/score.py mace_small mptrj_ref --ref && .venv/bin/python research/ext/score.py mace_small alex_test --desc && .venv/bin/python research/ext/score.py mace_large alex_test --worker 0 2; }
B() { .venv-chgnet/bin/python research/ext/score.py chgnet mptrj_ref --ref && .venv-chgnet/bin/python research/ext/score.py chgnet alex_test --desc && .venv/bin/python research/ext/score.py mace_large alex_test --worker 1 2; }
A > $L/E013_A.log 2>&1 & a=$!; B > $L/E013_B.log 2>&1 & b=$!
wait $a; ra=$?; wait $b; rb=$?; echo "E013 scoring finished: lane A exit $ra, lane B exit $rb"; tail -2 $L/E013_A.log $L/E013_B.log; [ $ra = 0 ] && [ $rb = 0 ]
