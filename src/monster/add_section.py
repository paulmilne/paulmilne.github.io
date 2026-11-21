# Adds the maths/ section (Group Theory) to _quarto.yml render list, the Maths navbar menu and the home-page listings.
import re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '.'
q = open(f'{root}/_quarto.yml').read()
if '"maths/**"' not in q:
    q = q.replace('    - "economics/**"\n', '    - "economics/**"\n    - "maths/**"\n', 1)
    q = q.replace('          - href: probability/index.qmd\n            text: Probability\n', '          - href: maths/index.qmd\n            text: Group Theory\n          - href: probability/index.qmd\n            text: Probability\n', 1)
    open(f'{root}/_quarto.yml', 'w').write(q)
i = open(f'{root}/index.qmd').read()
if '"maths/*/index.qmd"' not in i:
    i = i.replace('      - "economics/*/index.qmd"\n', '      - "economics/*/index.qmd"\n      - "maths/*/index.qmd"\n')
    open(f'{root}/index.qmd', 'w').write(i)
print(q.count('maths/'), i.count('maths/'))
