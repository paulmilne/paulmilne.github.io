import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
def rx(awire=1.0, cp='0.3p', kpot=1.0, wiresrc=None, extra=''):
    t = open(os.path.join(HERE, 'rx.cir.tpl')).read()
    if wiresrc is None: wiresrc = "VW wire 0 DC 0 AC {AWIRE}"
    t = t.replace('{WIRESRC}', wiresrc).replace('{AWIRE}', str(awire)).replace('{CP}', str(cp)).replace('{KPOT}', str(kpot))
    return t.replace('.end\n', extra + '\n.end\n')
