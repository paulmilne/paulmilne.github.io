"""Figures for 'Killing Your Grandfather: What Physics Says About Time-Travel Paradoxes'."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from billiards import Wormhole, first_hit

YOUNG, OLD, MOUTH, GREY = '#1f5fa8', '#d9622b', '#555555', '#999999'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})


# ---------------------------------------------------------------------------------------------
# 1. A wormhole time machine in spacetime (Morris, Thorne and Yurtsever 1988)
# ---------------------------------------------------------------------------------------------
def fig_timemachine(path='fig_timemachine.png'):
    v, X, d = 0.8, 3.0, 1.0          # speed of the trip, distance out, final separation
    g = 1 / np.sqrt(1 - v**2)
    T = 2 * X / v                    # coordinate duration of the trip
    lag = T * (1 - 1 / g)            # mouth B's clock falls behind by this much
    t = np.linspace(0, 12, 1201)
    xB = np.where(t < T / 2, d + v * t, np.where(t < T, d + X - v * (t - T / 2), d))
    tauB = np.where(t < T, t / g, T / g + (t - T))

    fig, ax = plt.subplots(figsize=(6.4, 5.6))
    ax.plot(np.zeros_like(t), t, color=MOUTH, lw=2.2)
    ax.plot(xB, t, color=MOUTH, lw=2.2)
    ax.text(-0.15, 11.6, 'mouth A\n(stays home)', ha='right', va='top', fontsize=9)
    ax.text(d + X + 0.1, T / 2, 'mouth B\n(round trip\nat 0.8c)', ha='left', va='center', fontsize=9)
    # identified events: equal proper time on the two mouths (short throat)
    for tb in np.arange(0.5, 12, 1.0):
        i = np.argmin(abs(t - tb))
        ta = tauB[i]
        if ta > 12:
            continue
        col = OLD if (tb - ta) > xB[i] else GREY
        ax.plot([0, xB[i]], [ta, tb], color=col, lw=1.0, ls='--')
    # a closed timelike curve after the trip: leave A, travel to B slower than light, jump back
    t0 = 8.0
    t_arr = t0 + d / 0.6
    t_back = t_arr - lag
    ax.annotate('', xy=(d, t_arr), xytext=(0, t0), arrowprops=dict(arrowstyle='->', color=YOUNG, lw=1.8))
    ax.annotate('', xy=(0, t_back), xytext=(d, t_arr),
                arrowprops=dict(arrowstyle='->', color=YOUNG, lw=1.8, ls=':'))
    ax.plot([0], [t0], 'o', color=YOUNG, ms=5)
    ax.text(-0.15, t0, 'leave A', ha='right', va='center', color=YOUNG, fontsize=9)
    ax.text(-0.15, t_back, 'arrive back\n%.1f earlier' % (t0 - t_back), ha='right', va='center', color=YOUNG, fontsize=9)
    # light cone for scale
    ax.plot([2.6, 3.6], [9.5, 10.5], color='k', lw=0.8)
    ax.plot([2.6, 1.6], [9.5, 10.5], color='k', lw=0.8)
    ax.text(2.6, 10.7, 'light cone', ha='center', fontsize=8)
    ax.set_xlim(-2.6, 5.4)
    ax.set_ylim(0, 12)
    ax.set_xlabel('space (light-years)')
    ax.set_ylabel('time (years)')
    ax.set_title('Turning a wormhole into a time machine', fontsize=11)
    fig.text(0.5, 0.005, 'Dashed lines join events that are the same place through the throat. Grey: the jump goes '
             'back less than the light-travel\ntime, so no causality loop. Orange: after the trip, the jump goes back '
             'more than that, and closed timelike curves exist.', ha='center', fontsize=8, color='#444')
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return lag


# ---------------------------------------------------------------------------------------------
# 2. Billiard balls: the dangerous history and the two consistent ones
# ---------------------------------------------------------------------------------------------
def draw_world(ax, w):
    for c, lab in ((w.R, 'R\nin'), (w.L, 'L\nout')):
        ax.add_patch(Circle(c, w.D, fc='#eeeeee', ec=MOUTH, lw=1.5))
        ax.text(*c, lab, ha='center', va='center', fontsize=8, color=MOUTH)
    ax.plot(*w.P0, 'o', color=YOUNG, ms=4)
    ax.annotate('', xy=w.P0 + 1.6 * w.V0, xytext=w.P0, arrowprops=dict(arrowstyle='->', color=YOUNG))
    ax.set_aspect('equal')
    ax.set_xlim(-6.8, 14.5)
    ax.set_ylim(-4.4, 7.6)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def balls(ax, h):
    ax.add_patch(Circle(h['pcy'], 0.5, fc=YOUNG, ec='white', alpha=0.85, zorder=5))
    ax.add_patch(Circle(h['pco'], 0.5, fc=OLD, ec='white', alpha=0.85, zorder=5))


def fig_billiards(w, sols, path='fig_billiards.png'):
    d = w.dangerous()
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.9))
    # (a) the dangerous history
    ax = axs[0]
    draw_world(ax, w)
    ax.plot(*np.c_[w.P0, d['pcy']], color=YOUNG, lw=2)
    ax.plot(*np.c_[d['pcy'], d['pcy'] + d['V1'] * 2.8], color=YOUNG, lw=2)
    ax.plot(*np.c_[d['pcy'], d['pin'] if 'pin' in d else w.P0 + w.V0 * w.t_undisturbed], color=YOUNG, lw=1.2, ls=':')
    ax.plot(*np.c_[d['E'], d['pco']], color=OLD, lw=2)
    ax.plot(*np.c_[d['pco'], d['pco'] + d['U1'] * 3], color=OLD, lw=2)
    balls(ax, d)
    ax.set_title('(a) The dangerous history: inconsistent', fontsize=10)
    ax.text(8.0, -4.0, 'knocked away: never enters R,\nso the older ball cannot exist', ha='center', fontsize=8, color=YOUNG)
    # (b), (c) the two consistent histories
    for ax, (h, _), lab in zip(axs[1:], sols, ('(b)', '(c)')):
        draw_world(ax, w)
        ax.plot(*np.c_[w.P0, h['pcy']], color=YOUNG, lw=2)
        ax.plot(*np.c_[h['pcy'], h['pin']], color=YOUNG, lw=2)
        ax.plot(*np.c_[h['E'], h['pco']], color=OLD, lw=2)
        ax.plot(*np.c_[h['pco'], h['pco'] + h['U1'] * 1.4], color=OLD, lw=2)
        balls(ax, h)
        turn = np.degrees(np.arctan2(h['V1'][1], h['V1'][0]))
        side = 'in front of' if (h['pco'] - h['pcy']) @ w.V0 > 0 else 'behind'
        ax.set_title(f'{lab} Consistent: older ball passes {side} the younger', fontsize=10)
        ax.text(3.9, -4.0, 'glancing blow turns the younger ball %+.1f°;\nit still enters R, '
                'emerges, and delivers the blow' % turn, ha='center', fontsize=8, color='#333')
    axs[0].text(-6.5, 7.2, 'younger ball', color=YOUNG, fontsize=9)
    axs[0].text(-6.5, 6.4, 'older ball (out of L, %.1f earlier)' % w.TAU, color=OLD, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

    # thumbnail: panel (b) alone
    h = sols[0][0]
    fig, ax = plt.subplots(figsize=(5, 3.4))
    draw_world(ax, w)
    ax.plot(*np.c_[w.P0, h['pcy']], color=YOUNG, lw=2.4)
    ax.plot(*np.c_[h['pcy'], h['pin']], color=YOUNG, lw=2.4)
    ax.plot(*np.c_[h['E'], h['pco']], color=OLD, lw=2.4)
    ax.plot(*np.c_[h['pco'], h['pco'] + h['U1'] * 5], color=OLD, lw=2.4)
    balls(ax, h)
    fig.tight_layout()
    fig.savefig('thumbnail.png', dpi=160)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------
# 3. The grandfather loop as a probability problem: Deutsch versus post-selection
# ---------------------------------------------------------------------------------------------
def fig_grandfather(path='fig_grandfather.png'):
    s = np.linspace(0, 1, 401)
    deutsch = 1 / (1 + s)
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.plot(s, deutsch, color=YOUNG, lw=2, label="Deutsch (fixed point of the loop)")
    ax.plot(s[:-1], np.ones_like(s[:-1]), color=OLD, lw=2, label='Post-selection (Lloyd and others)')
    ax.plot([1], [1], 'o', mfc='white', mec=OLD, ms=7)
    ax.plot([1], [0.5], 'o', color=YOUNG, ms=6)
    ax.annotate('a sure shot: 50/50 mixture', xy=(1, 0.5), xytext=(0.52, 0.43), fontsize=8.5, color=YOUNG,
                arrowprops=dict(arrowstyle='->', color=YOUNG, lw=0.8))
    ax.annotate('a sure shot: no consistent\nhistory at all', xy=(1, 1), xytext=(0.50, 0.88), fontsize=8.5, color=OLD,
                arrowprops=dict(arrowstyle='->', color=OLD, lw=0.8))
    ax.set_xlabel('probability that the shot kills, $s$')
    ax.set_ylabel('probability grandfather survives')
    ax.set_ylim(0.4, 1.06)
    ax.set_xlim(0, 1.03)
    ax.legend(loc='lower left', frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    lag = fig_timemachine()
    print('clock lag after the trip: %.2f years' % lag)
    w = Wormhole()
    good = [(h, p) for h, p in w.solve() if not p]
    print(len(good), 'consistent single-loop histories')
    fig_billiards(w, good)
    fig_grandfather()
