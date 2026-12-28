import sys
def sub(p,L):
    s=open('/tmp/gb/eng/'+p).read()
    for a,b in L:
        if a not in s: print('MISSING',p,a[:80]); continue
        s=s.replace(a,b)
    open('/tmp/gb/eng/'+p,'w').write(s)
