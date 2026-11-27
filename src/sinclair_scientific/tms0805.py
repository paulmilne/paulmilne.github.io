"""An instruction-level emulator of the TMS0805 (Sinclair Scientific), written to
check the register-level model in sinclair.js against the original program.

The ROM words are read as data from the transcription published with Ken
Shirriff's simulator. The instruction semantics follow US patent 3,934,233 and
Shirriff's simulator (https://github.com/shirriff/TICalculatorJSSimulator).

Usage:  python3 tms0805.py "1 ^ +" "2 ^ *" "1 7 E 1 + 3 /"
Keys: digits, E, + - * /, ^ (up arrow), v (down arrow), C."""
import re, sys

import os

# The ROM transcription is not included here. Clone Ken Shirriff's simulator
#   git clone https://github.com/shirriff/TICalculatorJSSimulator
# and point SINCLAIR_ROM at its sourceCode_sinclair.js (GPL v2).
SRC = os.environ.get('SINCLAIR_ROM', 'TICalculatorJSSimulator/sourceCode_sinclair.js')
txt = open(SRC).read()
ROM = [int(x) for x in re.findall(r'\d+', txt.split('var objectCode = [')[1].split(']')[0])]
assert len(ROM) == 320
MASKS = ["00000000000", "5          ", "  00       ", "    1      ", "    0000000", "          1",
         "  01       ", " 5         ", "000000     ", "0001       ", "    0000001", "     1     ",
         "    00005  ", "    00001  ", "    4      ", "    0      "]
KEYS = [['1', '2', '3', '4', '5', '6', '7', '8', '9', ''],
        ['C', 'v', '+', '-', '/', '*', '^', 'E', '0', ''], [''] * 10]
K_OPS = {1, 2, 5, 6, 9, 11, 13, 15, 16, 17, 18, 26, 28, 29}


class Calc:
    def __init__(s):
        s.a = [0] * 11; s.b = [0] * 11; s.c = [0] * 11
        s.af = [0] * 11; s.bf = [0] * 11
        s.pc = 0; s.cc = 0; s.d = 1; s.key = None; s.steps = 0
        s.trace = None

    def strobe(s):
        if not s.key:
            return None
        for r in range(3):
            if KEYS[r][s.d - 1] == s.key:
                return ['KN', 'KO', 'KP'][r]
        return None

    def mask(s, ins):
        m = MASKS[ins & 15]; op = (ins >> 4) & 31
        return [(' ' if ch == ' ' else (int(ch) if op in K_OPS else '*')) for ch in m]

    def add(s, x, y, dst, mv):
        c = 0
        for i in range(10, -1, -1):
            if mv[i] == ' ':
                continue
            r = x[i] + y[i] + c; c = 1 if r >= 10 else 0; dst[i] = r - 10 * c
        if c:
            s.cc = 1

    def sub(s, x, y, dst, mv):
        b = 0
        for i in range(10, -1, -1):
            if mv[i] == ' ':
                continue
            r = x[i] - y[i] - b; b = 1 if r < 0 else 0; dst[i] = r + 10 * b
        if b:
            s.cc = 1

    def copy(s, x, dst, mv):
        for i in range(11):
            if mv[i] != ' ':
                dst[i] = x[i]

    def xch(s, x, y, mv):
        for i in range(11):
            if mv[i] != ' ':
                x[i], y[i] = y[i], x[i]

    def sll(s, x, mv):
        d = 0
        for i in range(10, -1, -1):
            if mv[i] == ' ':
                continue
            x[i], d = d, x[i]

    def srl(s, x, mv):
        d = 0
        for i in range(11):
            if mv[i] == ' ':
                continue
            x[i], d = d, x[i]

    def wf(s, f, mv, v):
        for i in range(11):
            if mv[i] != ' ':
                f[i] = (1 - f[i]) if v < 0 else v

    def step(s):
        ins = ROM[s.pc]; cls = ins >> 9; op = (ins >> 4) & 31; nxt = s.pc + 1; ks = s.strobe()
        if s.trace is not None:
            s.trace.append(s.pc)
        if cls == 3:
            mv = s.mask(ins); K = mv; A, B, C = s.a, s.b, s.c; Z = [0] * 11
            if op == 0: s.add(A, B, A, mv)
            elif op == 1: s.add(A, K, A, mv)
            elif op == 2: s.add(A, K, C, mv)
            elif op == 3: s.add(C, B, B, mv)
            elif op == 4: s.copy(B, C, mv)
            elif op == 5: s.add(C, K, A, mv)
            elif op == 6: s.add(C, K, B, mv)
            elif op == 7: s.sub(A, B, A, mv)
            elif op == 8: s.sub(A, B, C, mv)
            elif op == 9: s.sub(A, K, A, mv)
            elif op == 10: s.sub(C, B, C, mv)
            elif op == 11: s.sub(C, K, C, mv)
            elif op == 12: s.sub(A, B, Z, mv)
            elif op == 13: s.sub(A, K, Z, mv)
            elif op == 14: s.sub(C, B, Z, mv)
            elif op == 15: s.sub(C, K, Z, mv)
            elif op == 16: s.copy(K, A, mv)
            elif op == 17: s.copy(K, B, mv)
            elif op == 18: s.copy(K, C, mv)
            elif op == 19: s.xch(A, B, mv)
            elif op in (20, 21, 22): s.sll([A, B, C][op - 20], mv)
            elif op in (23, 24, 25): s.srl([A, B, C][op - 23], mv)
            elif op == 26:
                s.add(A, K, A, mv)
                if ks != 'KN' and s.d != 10:
                    nxt = s.pc
            elif op == 27: s.sub(C, B, A, mv)
            elif op == 28: s.sub(C, K, B, mv)
            elif op == 29: s.add(C, K, C, mv)
            elif op == 30: s.add(A, B, C, mv)
            elif op == 31: s.add(C, B, C, mv)
        elif (ins >> 8) == 5:
            mv = s.mask(ins)
            if op == 17:
                raise RuntimeError('WAITDK')
            elif op == 18:
                nxt = ins & 0x1ff if ks else s.pc
            elif op in (19, 20):
                s.wf(s.bf if op == 19 else s.af, mv, 1)
            elif op == 21:
                if s.d != 10:
                    nxt = s.pc
                s.cc = 0
            elif op == 22:
                if ks:
                    s.cc = 1
                else:
                    s.cc = 0
                    if s.d != 10:
                        nxt = s.pc
            elif op in (23, 24):
                s.wf(s.bf if op == 23 else s.af, mv, 0)
            elif op in (25, 26):
                f = s.bf if op == 25 else s.af
                if any(f[i] for i in range(11) if mv[i] != ' '):
                    s.cc = 1
            elif op in (27, 28):
                s.wf(s.bf if op == 27 else s.af, mv, -1)
            elif op == 29:
                if any(s.af[i] != s.bf[i] for i in range(11) if mv[i] != ' '):
                    s.cc = 1
            elif op == 31:
                s.xch(s.af, s.bf, mv)
        elif cls == 0:
            if s.cc == 0:
                nxt = ins & 0x1ff
            s.cc = 0
        elif cls == 1:
            if s.cc == 1:
                nxt = ins & 0x1ff
            s.cc = 0
        elif (ins >> 7) == 8:
            if ks == 'KO':
                nxt = ins & 0x1ff
            s.cc = 0
        elif (ins >> 7) == 9:
            if ks == 'KP':
                nxt = ins & 0x1ff
            s.cc = 0
        s.pc = nxt; s.d = s.d + 1 if s.d < 10 else 1; s.steps += 1

    def idle(s, maxsteps=10 ** 8):
        n = 0
        while n < maxsteps:
            if s.pc == 6:
                s.key = None
            if s.key == 'C':
                s.pc = 0; s.key = None
            ins = ROM[s.pc]
            if (ins >> 4) == 0x52 and not s.key:
                return n
            s.step(); n += 1
        return -1

    def press(s, k):
        s.key = k
        return s.idle()

    def display(s):
        a = s.a
        return ('-' if a[0] else ' ') + f"{a[4]}.{a[5]}{a[6]}{a[7]}{a[8]}" + \
            (' -' if a[1] else '  ') + f"{a[2]}{a[3]}"

    def value(s):
        a = s.a
        m = a[4] + (a[5] * 1000 + a[6] * 100 + a[7] * 10 + a[8]) / 1e4
        e = a[2] * 10 + a[3]
        return (-1 if a[0] else 1) * m * 10 ** ((-1 if a[1] else 1) * e)


def run(keys):
    c = Calc(); c.idle(); n = 0
    for k in keys.split():
        n = c.press(k)
    return c, n


if __name__ == '__main__':
    for q in sys.argv[1:]:
        c, n = run(q)
        print(f"{q:28s} {c.display()}  {c.value():.6g}  steps={n}")
