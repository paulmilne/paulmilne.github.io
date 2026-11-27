# Runs 4,200 calculations through the TMS0805 emulator and writes ref_cases.json
import json, random
from tms0805 import run
random.seed(1)
def digits(x, n=5):
    # entry keys for value x in [0,10) with n digits, first digit units
    s = f"{x:.{n-1}f}".replace('.','')[:n]
    return ' '.join(s)
cases=[]
def add(keys, kind, x=None):
    c,n=run(keys); cases.append(dict(keys=keys,kind=kind,x=x,a=c.a[:],disp=c.display(),steps=n))
for i in range(400):
    x=random.uniform(0,1.6); k=digits(x)
    for f,key in [('sin','^ +'),('cos','^ -'),('tan','^ /')]: add(f"{k} {key}",f,x)
for i in range(300):
    x=random.uniform(0,1); k=digits(x)
    for f,key in [('asin','v +'),('acos','v -'),('atan','v /')]: add(f"{k} {key}",f,x)
for i in range(300):
    x=random.uniform(1,10); k=digits(x); add(f"{k} ^ *",'log',x)
    e=random.randint(0,20); add(f"{k} E {e//10} {e%10} ^ *",'logE',x*10**e)
    y=random.uniform(0,2); add(f"{digits(y)} v *",'alog',y)
for i in range(300):
    x=random.uniform(1,10); y=random.uniform(1,10); e1=random.randint(0,5); e2=random.randint(0,5)
    for op in '+-*/':
        add(f"{digits(x)} E {e1} + {digits(y)} E - {e2} {op}",'arith'+op,None)
json.dump(cases,open('ref_cases.json','w'))
print(len(cases))
