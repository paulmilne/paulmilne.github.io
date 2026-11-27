#!/bin/sh
# Run the ngspice simulations for the note-generator post and write CSVs into the post folder.
#   1. DC operating point with the printed values
#   2. switch-on transient with the printed values (it latches)
#   3. waveforms with R2 = 4.7k, VR1 = 47k
#   4. frequency sweeps: VR1 at R2 = 4.7k, and R2 at VR1 = 47k
# Needs ngspice (brew install ngspice) and python3 (standard library only).
set -e
cd "$(dirname "$0")"
mkdir -p out
POST=../../../electronics/prof-note-generator

tran() { # name R2 R3 RV tstop tstep
  sed -e "s/^.param .*/.param pR2=$2 pR3=$3 pRV=$4/" -e '/^\.end$/d' note_gen.cir > out/$1.cir
  cat >> out/$1.cir <<EOF
.control
set wr_singlescale
set wr_vecnames
tran $6 $5 uic
wrdata out/$1.dat v(b1) v(c1) v(c2) v(e2) v(out)
.endc
.end
EOF
  ngspice -b out/$1.cir > out/$1.log 2>&1
}

# 1. operating point
sed -e '/^\.end$/d' note_gen.cir > out/op.cir
printf '.control\nop\nprint v(b1) v(c1) v(c2) v(e2) @q1[ic] @q2[ic] @q2[ib]\n.endc\n.end\n' >> out/op.cir
ngspice -b out/op.cir 2>&1 | grep -E '^(v\(|@q)' > out/op.txt
cat out/op.txt

# 2, 3: single runs
tran latch 47k 2.2k 47k 0.15 5u
tran wave  4.7k 2.2k 47k 0.6 5u

# 4: sweeps
: > out/sweep_list.txt
for rv in 2.2k 3.3k 4.7k 6.8k 10k 15k 22k 33k 47k 68k 100k 150k 220k 330k 470k 680k 1Meg; do
  tran rv_$rv 4.7k 2.2k $rv 1.6 5u; echo "rv rv_$rv 4.7k 2.2k $rv" >> out/sweep_list.txt
done
for r2 in 4.7k 6.8k 10k 12k 15k 18k 22k 27k 33k 39k 47k; do
  tran r2_$r2 $r2 2.2k 47k 0.9 5u; echo "r2 r2_$r2 $r2 2.2k 47k" >> out/sweep_list.txt
done

python3 analyse.py "$POST"
