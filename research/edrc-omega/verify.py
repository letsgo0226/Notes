import itertools,json,subprocess,pathlib
p=pathlib.Path(__file__).with_name("core.sh")
def run(*a):
    return subprocess.check_output(["sh",str(p),*map(str,a)],timeout=5)
assert len(p.read_bytes())<=2048
assert run()==p.read_bytes()
for e,t,k,r,h in itertools.product(range(3),range(3),range(3),range(2),range(2)):
    d=json.loads(run(e,t,k,r,h))
    g=len(range(e,t))
    rem=len(range(e+k,t))
    assert d==dict(gap=g,remaining=rem,apparent_resolved=rem==0 and r==0,real_conflict=bool(r),harm=bool(h),fixed_point=rem==0)
print("108 finite cases and exact quine verified")
