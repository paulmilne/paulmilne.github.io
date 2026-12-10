#!/usr/bin/env python3
"""Program the Si5351 and run one ffmpeg feed per USB audio adapter.

    pip3 install adafruit-circuitpython-si5351   (plus Blinka, for board/busio)
    sudo apt install ffmpeg
    python3 modulator.py channels.toml

Each adapter carries two programmes, one per stereo side. Every programme goes
through the same chain: mono, 80 Hz high-pass, 4.5 kHz low-pass (twice, for
24 dB/octave), compression and a hard limit at -1 dBFS. The modulation-depth
trimmer on each channel is set so that -1 dBFS gives m = 0.75.
"""
import subprocess
import sys
import time
import tomllib
from fractions import Fraction

XTAL_HZ = 25_000_000
PLL_MULT = 32                       # 800 MHz
PLL_HZ = XTAL_HZ * PLL_MULT

CHAIN = (
    "aresample=48000,aformat=channel_layouts=stereo,"
    "pan=mono|c0=0.5*c0+0.5*c1,"
    "highpass=f=80,lowpass=f=4500,lowpass=f=4500,"
    "acompressor=threshold=0.125:ratio=4:attack=10:release=300:makeup=2,"
    "alimiter=limit=0.891:level=0"
)
SILENCE = "anullsrc=channel_layout=stereo:sample_rate=48000"


def divider_plan(f_hz):
    """MultiSynth a + b/c and R-divider exponent for an output of f_hz."""
    r = 0
    while Fraction(PLL_HZ, f_hz * 2 ** r) > 2048:
        r += 1
    ratio = Fraction(PLL_HZ, f_hz * 2 ** r)
    a = ratio.numerator // ratio.denominator
    rest = ratio - a
    return a, rest.numerator, rest.denominator, r


def program_si5351(channels):
    import board
    import busio
    import adafruit_si5351

    si = adafruit_si5351.SI5351(busio.I2C(board.SCL, board.SDA))
    si.pll_a.configure_integer(PLL_MULT)
    clocks = [si.clock_0, si.clock_1, si.clock_2]
    for ch in channels:
        f = int(round(2 * ch["carrier_khz"] * 1000))     # flip-flop halves it
        a, b, c, r = divider_plan(f)
        clk = clocks[ch["clock"]]
        if b == 0:
            clk.configure_integer(si.pll_a, a)
        else:
            clk.configure_fractional(si.pll_a, a, b, c)
        clk.r_divider = r                                 # R_DIV_1 = 0 ... R_DIV_128 = 7
        print(f"CLK{ch['clock']}: {f} Hz = 800 MHz / ({a} + {b}/{c}) / {2**r}"
              f" -> carrier {f/2/1000:.3f} kHz  {ch['name']}")
    si.outputs_enabled = True


def ffmpeg_cmd(card, left, right):
    cmd = ["ffmpeg", "-nostdin", "-loglevel", "warning"]
    labels = []
    for i, ch in enumerate((left, right)):
        if ch and ch["url"]:
            cmd += ["-reconnect", "1", "-reconnect_streamed", "1",
                    "-reconnect_delay_max", "30", "-i", ch["url"]]
        else:
            cmd += ["-f", "lavfi", "-i", SILENCE]
        labels.append(f"[{i}:a]{CHAIN}[s{i}]")
    graph = ";".join(labels) + ";[s0][s1]amerge=inputs=2[out]"
    return cmd + ["-filter_complex", graph, "-map", "[out]", "-ac", "2",
                  "-f", "alsa", f"plughw:CARD={card},DEV=0"]


def main(path):
    with open(path, "rb") as fh:
        channels = tomllib.load(fh)["channel"]
    program_si5351(channels)
    cards = {}
    for ch in channels:
        cards.setdefault(ch["card"], {})[ch["side"]] = ch
    procs = {}
    while True:                                   # restart any feed that drops
        for card, sides in cards.items():
            p = procs.get(card)
            if p is None or p.poll() is not None:
                procs[card] = subprocess.Popen(ffmpeg_cmd(card, sides.get("left"), sides.get("right")))
        time.sleep(5)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "channels.toml")
