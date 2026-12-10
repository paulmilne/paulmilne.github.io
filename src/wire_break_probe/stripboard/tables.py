"""Print the cut list, link list and placement table for the main board and the pen board as Markdown."""
from layout import main_board, pen_board
from collections import defaultdict
def tables(b, title):
    print(f"#### {title}: cuts\n")
    rows = defaultdict(list)
    for (c, r) in b.cuts: rows[r].append(c)
    print("| Strip | Cut at holes |\n|---|---|")
    for r in sorted(rows): print(f"| {r} | {', '.join(str(c) for c in sorted(rows[r]))} |")
    print(f"\n#### {title}: wire links\n")
    print("| From (hole, strip) | To (hole, strip) |\n|---|---|")
    for l in b.links: print(f"| {l['a'][0]}, {l['a'][1]} | {l['b'][0]}, {l['b'][1]} |")
    print(f"\n#### {title}: placement\n")
    print("| Part | Value | Pins (hole, strip) |\n|---|---|---|")
    for p in b.parts:
        pins = '; '.join(f"{c},{r}" for (c, r, n) in p['pins']) if p['kind'] != 'dip' else f"pin 1 at {p['col']},{p['row']}"
        print(f"| {p['name']} | {p['value']} | {pins} |")
    print()
tables(main_board(), 'Main board'); tables(pen_board(), 'Pen board')
