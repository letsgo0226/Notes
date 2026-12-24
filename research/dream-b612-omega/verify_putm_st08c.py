import itertools,random
from putm_st08c import rank,unrank,encode,decode
r=random.Random(803)
k=0
for l in range(3):
    for chars in itertools.product(range(256),repeat=l):
        data=bytes(chars)
        assert rank(data)==k and unrank(k)==data
        assert encode(data)==int("1"+"".join(f"{b:08b}" for b in data),2)
        assert decode(encode(data))==data
        k+=1
for size in [0,1,8,32,129,2048]:
    data=r.randbytes(size)
    assert unrank(rank(data))==data and decode(encode(data))==data
for fun,values in [(unrank,[-1,True,1.1]),(decode,[0,-1,True,2,255,512])]:
    for n in values:
        try:fun(n)
        except ValueError:pass
        else:raise AssertionError(n)
print(f"ST08-C: {k} exhaustive words + 6 extended round trips + 9 invalid cases PASS")
