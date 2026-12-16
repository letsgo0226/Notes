from putm_st09 import pack,unpack,wrapper,run
# Two-register transfer computes addition solely with zero-test, decrement,
# increment and branch (no arithmetic opcode for the function being tested).
p=pack([[3,1,3],[2,0],[4,0],[5,0]])
for a in range(24):
    q=wrapper(p,a)
    for b in range(24):
        direct=run(p,a,b)
        spec=run(q,b)
        assert direct[:2]==spec[:2]==("halted",a+b)
        assert direct[2]==3*b+2 and spec[2]==direct[2]+5
assert run(wrapper(3,0),1)[0]=="invalid"
assert run(pack([[4,0]]),fuel=90)==("limit",None,90)
assert unpack(p)==[[3,1,3],[2,0],[4,0],[5,0]]
print("ST09: 576 specialization cases + 3 invalid/bounded/encoding checks PASS")
