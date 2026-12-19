import json,sys
def words(p):
    a=json.load(open(p)); a=a.get('alignment',a)
    ch=a['characters']; s=a['character_start_times_seconds']; e=a['character_end_times_seconds']
    out=[];cur='';cs=None
    for c,t0,t1 in zip(ch,s,e):
        if c==' ':
            if cur: out.append((cur,cs,pe)); cur=''
            continue
        if not cur: cs=t0
        cur+=c; pe=t1
    if cur: out.append((cur,cs,pe))
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        w=words(p); print(p.split('/')[-1], ' '.join(f'{x}[{a:.2f}-{b:.2f}]' for x,a,b in w))
