import hashlib,json,subprocess,sys
from pathlib import Path
p=Path(__file__).with_name('core.py')
def run(*a,data=b'',ok=True):
 r=subprocess.run([sys.executable,'-I',str(p),*a],input=data,capture_output=True,timeout=5)
 assert (r.returncode==0)==ok
 return r.stdout
b=p.read_bytes();assert len(b)<=2048 and len(b.splitlines())==1
assert run()==b
assert run('self').strip().decode()==hashlib.sha256(b).hexdigest()
x=run('20');y=run('10',data=x);assert y==run('30')
d='0'*64
for i in range(1,31):d=hashlib.sha256(f'{i}:{d}'.encode()).hexdigest()
assert json.loads(y)==[30,d]
for a,data in [('1001',b''),('-1',b''),('1',b'[0,"bad"]'),('1',b' '*4097)]:run(a,data=data,ok=False)
print('PASS',len(b),'bytes; quine, digest, resume, reference, rejection')
