"""Figures for the explainer 'Encoding: Turning Surprise into Bits'."""
import heapq, itertools
import numpy as np
import matplotlib.pyplot as plt
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN

# Approximate English letter frequencies (per cent), a standard table used for illustration.
ENG = dict(zip("ETAOINSHRDLCUMWFGYPBVKJXQZ",
               [12.7, 9.1, 8.2, 7.5, 7.0, 6.7, 6.3, 6.1, 6.0, 4.3, 4.0, 2.8, 2.8, 2.4, 2.4, 2.2, 2.0, 2.0, 1.9, 1.5,
                0.98, 0.77, 0.15, 0.15, 0.10, 0.07]))


def huffman_lengths(p):
    """Return codeword lengths of a binary Huffman code for probabilities p."""
    cnt = itertools.count()
    heap = [(pi, next(cnt), [i]) for i, pi in enumerate(p)]
    heapq.heapify(heap)
    L = np.zeros(len(p), int)
    while len(heap) > 1:
        a, _, ia = heapq.heappop(heap); b, _, ib = heapq.heappop(heap)
        for i in ia + ib: L[i] += 1
        heapq.heappush(heap, (a + b, next(cnt), ia + ib))
    return L


def H(p):
    p = np.asarray(p); p = p[p > 0]; return -(p * np.log2(p)).sum()


if __name__ == "__main__":
    letters = list(ENG); p = np.array(list(ENG.values())); p = p / p.sum()
    L = huffman_lengths(p)
    print("English letters: H = %.3f bits, Huffman = %.3f bits, uniform = %.3f" % (H(p), (p * L).sum(), np.log2(26)))

    fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.3))
    x = np.arange(26)
    ax[0].bar(x, L, color=BLUE, alpha=.75, label="Huffman codeword length")
    ax[0].plot(x, -np.log2(p), "o", ms=3.5, color=ORANGE, label=r"surprise $-\log_2 p$")
    ax[0].set_xticks(x); ax[0].set_xticklabels(letters, fontsize=6.5); ax[0].set_ylabel("bits")
    ax[0].set_title("English letters: length tracks surprise"); ax[0].legend(loc="upper left")

    # block coding of a skewed binary source
    q = 0.1; Hq = H([q, 1 - q]); ks = range(1, 11); per = []
    for k in ks:
        probs = []
        for n1 in range(k + 1):
            from math import comb
            probs += [q ** n1 * (1 - q) ** (k - n1)] * comb(k, n1)
        probs = np.array(probs); Lk = huffman_lengths(probs)
        per.append((probs * Lk).sum() / k)
    ks = np.array(list(ks))
    ax[1].plot(ks, per, "o-", color=BLUE, label="Huffman on blocks of k bits")
    ax[1].plot(ks, Hq + 1 / ks, ":", color=GREY, label="upper bound H + 1/k")
    ax[1].axhline(Hq, color=ORANGE, label=f"entropy H = {Hq:.3f}")
    ax[1].set_xlabel("block length k"); ax[1].set_ylabel("bits per source symbol")
    ax[1].set_title("Source with P(1) = 0.1: blocks approach H"); ax[1].legend(); ax[1].set_ylim(0.4, 1.1)

    # cost of the wrong code
    qs = np.linspace(0.01, 0.6, 300); ptrue = 0.1
    Hp = H([ptrue, 1 - ptrue])
    D = ptrue * np.log2(ptrue / qs) + (1 - ptrue) * np.log2((1 - ptrue) / (1 - qs))
    ax[2].plot(qs, Hp + D, color=PURPLE, label=r"cross-entropy $H(p) + D(p\,\|\,q)$")
    ax[2].axhline(Hp, color=ORANGE, label="H(p): the best possible")
    ax[2].axvline(ptrue, color=GREY, ls=":", lw=1)
    ax[2].set_xlabel("probability q assumed by the code"); ax[2].set_ylabel("bits per symbol")
    ax[2].set_title("A code built for the wrong source (true p = 0.1)"); ax[2].legend()
    save(fig, "explainers", "encoding", "fig_encoding_lengths.png")

    # arithmetic coding intervals for the message "AABA" with P(A)=0.7, P(B)=0.3
    fig, ax = plt.subplots(figsize=(9, 3.0))
    P = {"A": 0.7, "B": 0.3}; lo, hi = 0.0, 1.0; msg = "AABA"
    for row, ch in enumerate(msg):
        w = hi - lo; cut = lo + w * P["A"]
        y = len(msg) - row
        ax.add_patch(plt.Rectangle((lo, y - .35), cut - lo, .7, color=BLUE, alpha=.55 if ch == "A" else .15))
        ax.add_patch(plt.Rectangle((cut, y - .35), hi - cut, .7, color=ORANGE, alpha=.55 if ch == "B" else .15))
        ax.text(lo + (cut - lo) / 2, y, "A", ha="center", va="center", fontsize=8)
        ax.text(cut + (hi - cut) / 2, y, "B", ha="center", va="center", fontsize=8)
        ax.text(-0.01, y, f"after '{msg[:row]}'  width {w:.4f}", ha="right", va="center", fontsize=8)
        lo, hi = (lo, cut) if ch == "A" else (cut, hi)
    ax.text(-0.01, 0, f"final interval [{lo:.4f}, {hi:.4f})", ha="right", va="center", fontsize=8, color=PURPLE)
    ax.add_patch(plt.Rectangle((lo, -.35), hi - lo, .7, color=PURPLE, alpha=.7))
    bits = -np.log2(hi - lo)
    ax.set_xlim(0, 1); ax.set_ylim(-.7, len(msg) + .6); ax.set_yticks([]); ax.grid(False)
    ax.set_xlabel("position in [0, 1)")
    ax.set_title(f"Arithmetic coding of 'AABA' with P(A)=0.7: final width {hi-lo:.4f}, so about −log₂(width) = {bits:.2f} bits")
    ax.spines["left"].set_visible(False)
    save(fig, "explainers", "encoding", "fig_arithmetic.png")
