"""Schematic spacetime diagram of the two causal loops in Interstellar, for 'Killing Your Grandfather'."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

YOUNG, OLD, MOUTH, GREY, GOLD = '#1f5fa8', '#d9622b', '#555555', '#999999', '#c9a227'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})


def fig_interstellar(path='fig_interstellar.png'):
    fig, ax = plt.subplots(figsize=(6.6, 6.2))
    # Murph's bedroom on Earth
    ax.plot([0, 0], [-8, 92], color=MOUTH, lw=2.2)
    ax.text(-0.15, 90, "Murph's\nbedroom", ha='right', va='top', fontsize=9)
    # Cooper's worldline (Earth time on the vertical axis; schematic)
    path_x = [0, 0.4, 3.0]
    path_t = [0, 0.6, 2.5]
    ax.plot(path_x, path_t, color=OLD, lw=2.4)
    ax.plot([3.0, 6.0], [2.5, 2.6], color=OLD, lw=1.2, ls=':')                     # through the wormhole
    ax.text(4.5, 4.2, 'wormhole\nnear Saturn', ha='center', fontsize=8, color='#444')
    ax.plot([6.0, 6.3, 6.3, 6.6, 6.9], [2.6, 3.0, 26, 27, 30], color=OLD, lw=2.4)   # Miller's planet: hours for him, years on Earth
    ax.text(6.42, 14, "Miller's planet:\n3 hours for Cooper,\n23 years on Earth", ha='left', va='center', fontsize=8, color='#444')
    # tesseract
    ax.add_patch(Rectangle((6.6, 29), 1.1, 5, facecolor='#e9c46a55', edgecolor=GOLD, lw=1.5))
    ax.text(7.85, 31.5, 'tesseract\n(in Gargantua)', ha='left', va='center', fontsize=8.5, color='#7a5d00')
    # Cooper found near Saturn decades later
    ax.plot([7.7, 3.2], [33.5, 80], color=OLD, lw=1.2, ls=':')
    ax.plot([3.2], [80], 'o', color=OLD, ms=5)
    ax.text(3.35, 80, 'found near Saturn;\nMurph is old', ha='left', va='center', fontsize=8, color='#444')
    # gravity links from the tesseract to the bedroom
    def link(t_to, col, label, dy=0.0, style='-|>'):
        a = FancyArrowPatch((6.6, 31.5), (0.05, t_to), connectionstyle='arc3,rad=0.12', arrowstyle=style,
                            mutation_scale=12, color=col, lw=1.6, ls=(0, (4, 3)))
        ax.add_patch(a)
        ax.text(-0.15, t_to + dy, label, ha='right', va='center', fontsize=8.5, color=col)
    link(-1.8, OLD, 'dust: NASA\ncoordinates', dy=-2.5)
    link(1.6, GREY, 'books: "STAY"\n(received, not heeded)', dy=3.2)
    link(24, YOUNG, "watch: quantum data\n(adult Murph)")
    ax.plot([0], [0], 'o', color=OLD, ms=5)
    ax.text(0.15, -3.8, 'Cooper\nleaves', ha='left', va='top', fontsize=8.5, color=OLD)
    # the second loop: future humanity builds the tesseract
    ax.add_patch(FancyArrowPatch((0.25, 27), (1.6, 86), connectionstyle='arc3,rad=0.18', arrowstyle='-|>',
                                 mutation_scale=12, color=YOUNG, lw=1.3))
    ax.text(1.75, 89.5, 'humanity survives:\nits descendants...', ha='left', va='center', fontsize=8.5, color=YOUNG)
    ax.add_patch(FancyArrowPatch((4.6, 88), (7.15, 34.4), connectionstyle='arc3,rad=-0.25', arrowstyle='-|>',
                                 mutation_scale=12, color=YOUNG, lw=1.3))
    ax.text(5.0, 72, '...build the\ntesseract', ha='left', va='center', fontsize=8.5, color=YOUNG)
    ax.set_xlim(-3.4, 9.8)
    ax.set_ylim(-12, 95)
    ax.set_xticks([])
    ax.set_yticks([0, 20, 40, 60, 80])
    ax.set_xlabel('distance from Earth (schematic, not to scale)')
    ax.set_ylabel('years on Earth after Cooper leaves (schematic)')
    ax.set_title("Interstellar's two loops", fontsize=11)
    fig.text(0.5, 0.005, "Orange: Cooper's worldline, closed by the dust message he sends from the tesseract. Grey: the STAY "
             "message, which history\nabsorbs. Blue: the data sent through the watch, and the loop by which humanity's "
             "descendants build the tesseract.", ha='center', fontsize=8, color='#444')
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    fig_interstellar()
