#!/bin/bash
# E018 and E014 scoring queue; resumable. Waits for the E013 queue, then uses two lanes.
cd "$(dirname "$0")/../.."; L=research/ext/logs; P=.venv/bin/python
while pgrep -f run_e013.sh > /dev/null; do sleep 30; done
A() { $P research/ext/score.py mace_medium ocsp --desc && $P research/ext/iso.py mace_medium ocsp_iso --worker 0 2 && $P research/ext/score.py mace_large ocsp --worker 0 2 && $P research/ext/iso.py mace_medium alex_e018 --worker 0 2; }
B() { .venv-chgnet/bin/python research/ext/score.py chgnet ocsp --desc && $P research/ext/score.py mace_small ocsp --desc && $P research/ext/iso.py mace_medium ocsp_iso --worker 1 2 && $P research/ext/score.py mace_large ocsp --worker 1 2 && $P research/ext/iso.py mace_medium alex_e018 --worker 1 2; }
A > $L/E014_A.log 2>&1 & a=$!; B > $L/E014_B.log 2>&1 & b=$!
wait $a; ra=$?; wait $b; rb=$?; echo "E014/E018 scoring finished: lane A exit $ra, lane B exit $rb"; tail -2 $L/E014_A.log $L/E014_B.log; [ $ra = 0 ] && [ $rb = 0 ]
