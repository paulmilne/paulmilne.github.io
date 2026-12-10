#!/bin/sh
# Run every ngspice simulation for the Circuit Fundamentals series and write the CSV files
# used by the figures into the post folders. Needs ngspice and python3 with numpy.
set -e
cd "$(dirname "$0")"
mkdir -p out

run() { # name netlist param-line analysis-and-output
  sed -e "/^\.end$/d" "$2" > out/$1.cir
  [ -n "$3" ] && sed -i.bak -e "s/^\.param .*/$3/" out/$1.cir && rm -f out/$1.cir.bak
  printf '.control\nset wr_singlescale\nset wr_vecnames\noption numdgt=10\n%s\n.endc\n.end\n' "$4" >> out/$1.cir
  ngspice -b out/$1.cir > out/$1.log 2>&1
}

# Part 1: bridge, Rx swept 900..1100 ohm, with a 500 ohm detector and (almost) open circuit
run bridge_rg500  bridge.cir ".param pRg=500"  "dc Rx 900 1100 2
wrdata out/bridge_rg500.dat i(Vg) v(B) v(D)"
run bridge_open   bridge.cir ".param pRg=1e12" "dc Rx 900 1100 2
wrdata out/bridge_open.dat i(Vg) v(B) v(D)"

# Part 2: series RLC impedance, 50 kHz..5 MHz
run rlc_ac rlc_ac.cir "" "ac dec 400 50k 5Meg
wrdata out/rlc_ac.dat v(in) i(V1)"

# Part 2: AC bridges, detector voltage v(B)-v(D)
run maxwell_bal maxwell.cir ".param pR1=20k pC1=10n"   "ac dec 400 10 100k
wrdata out/maxwell_bal.dat v(B) v(D)"
run maxwell_r1  maxwell.cir ".param pR1=20.4k pC1=10n" "ac dec 400 10 100k
wrdata out/maxwell_r1.dat v(B) v(D)"
run maxwell_c1  maxwell.cir ".param pR1=20k pC1=10.2n" "ac dec 400 10 100k
wrdata out/maxwell_c1.dat v(B) v(D)"
run wien wien.cir "" "ac dec 400 10 100k
wrdata out/wien.dat v(B) v(D)"

# Part 3: step responses for zeta = 0.2, 1, 2
for z in 0.2:126.49 1:632.46 2:1264.9; do
  name=step_$(echo ${z%%:*} | tr . p)
  run $name rlc_step.cir ".param pR=${z#*:}" "tran 0.5u 1.2m 0 0.5u uic
wrdata out/$name.dat v(b)"
done

python3 analyse.py ../../../electronics/circuit-fundamentals
