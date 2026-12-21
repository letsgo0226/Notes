import itertools,math

def events(divisions=12,root=440,steps=(0,2,4,5,7,9,11),ticks=(1,2)):
    if not 1<=divisions<=96 or not math.isfinite(root) or not 20<=root<=2000: raise ValueError('tuning')
    if not 1<=len(steps)<=96 or any(type(k)!=int or not 0<=k<divisions for k in steps): raise ValueError('scale')
    if not 1<=len(ticks)<=16 or any(type(t)!=int or not 1<=t<=64 for t in ticks): raise ValueError('rhythm')
    return tuple((root*2**(k/divisions),t) for k,t in itertools.product(steps,ticks))

def page(alphabet,length,start=0,limit=128):
    if not 1<=len(alphabet)<=1536 or not 0<=length<=64 or not 0<=start or not 1<=limit<=1024: raise ValueError('bounds')
    n=len(alphabet)
    for i in range(start,min(start+limit,n**length)):
        digits=[]
        for _ in range(length): i,k=divmod(i,n);digits.append(alphabet[k])
        yield tuple(reversed(digits))
