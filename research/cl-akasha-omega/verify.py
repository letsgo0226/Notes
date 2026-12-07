import subprocess,json,pathlib
P=pathlib.Path(__file__).with_name("omega.sh")
def run(*a,data=b""):
 return subprocess.check_output(["bash",str(P),*map(str,a)],input=data,timeout=5)
def dec(b):return run("decode",data=b)
assert len(P.read_bytes())<=2048
assert run()==P.read_bytes()
assert dec(run("self"))==P.read_bytes()
assert dec(run("encode",data=bytes(range(256))))==bytes(range(256))
m=b"A 00\nA 0 A 1 1\nA _ H _ 0\n"
h=run(10,data=m)
assert json.loads(dec(run("solve",data=h)))==[["A","0","A","1",1],["A","_","H","_",0]]
assert run(10,data=m+b"Z 0 Z 0 0\n")==h
i=int(run("encode",data=m),16)
assert json.loads(dec(run("scan",i,10)))[2]==json.loads(dec(h))
print("PASS: size, quine, self recovery, bytes, inference, nonidentifiability, scan")
