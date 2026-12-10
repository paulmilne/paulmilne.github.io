* Wire-break probe receiver: probe tip to detector
.include models.lib
.param AWIRE={AWIRE} CP={CP} KPOT={KPOT}
VR vr 0 DC 5
* --- wire under test and capacitive pickup ---
{WIRESRC}
CP   wire tip {CP}
* --- probe pen: protection, gate leak, JFET source follower ---
RSER tip g 10k
RG   g 0 10Meg
DCL1 g 0 D1N4148
DCL2 0 g D1N4148
CSTR g 0 2p
J1   vr g s J113
RS   s 0 1k
* --- 1 m screened lead to the main board ---
CLEAD s 0 100p
* --- stage 1: BC549C, tuned collector ---
CC1  s b1 10n
RB1a vr b1 33k
RB1b b1 0 10k
Q1   c1 b1 e1 BC549C
RE1a e1 e1b 47
RE1b e1b 0 1k
CE1  e1b 0 100n
L1   vr l1 220u
RL1  l1 c1 25
CS1  vr c1 20p
CT1  vr c1 470p
RD1  vr c1 1.8k
* --- sensitivity pot (10k), wiper fraction KPOT ---
CC2  c1 pt 10n
RPTa pt wp {10k*(1-KPOT)+1}
RPTb wp 0 {10k*KPOT+1}
CC3  wp b2 10n
* --- stage 2 ---
RB2a vr b2 33k
RB2b b2 0 10k
Q2   c2 b2 e2 BC549C
RE2a e2 e2b 47
RE2b e2b 0 1k
CE2  e2b 0 100n
L2   vr l2 220u
RL2  l2 c2 25
CS2  vr c2 20p
CT2  vr c2 470p
RD2  vr c2 1.8k
* --- Schottky voltage-doubler detector ---
CD1  c2 da 10n
DD1  0 da BAT85
DD2  da det BAT85
CD2  det 0 10n
RDET det 0 1Meg
.end
