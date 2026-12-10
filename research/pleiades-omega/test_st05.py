import pathlib,tempfile,subprocess,sys,json,wave
from st05 import *
root=pathlib.Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
 dest=pathlib.Path(tmp)/'restored'
 raw=pack(root)
 assert unpack(raw,dest)==json.loads(json.dumps(histories()))
 assert all((root/n).read_bytes()==(dest/n).read_bytes() for n in NAMES)
 assert pack(dest)==raw
 for name in ('verify.py','test_st03.py','test_st04.py'):
  subprocess.run([sys.executable,str(dest/name)],check=True,timeout=30)
 p=pathlib.Path(tmp)/'music.wav'; h=histories()[0][0];audio(p,h)
 with wave.open(str(p),'rb') as w:
  assert w.getnframes()==16000*len(h) and w.getsampwidth()==2
 d=json.loads(raw);d['sha256']='0'*64
 try: unpack(json.dumps(d),pathlib.Path(tmp)/'bad')
 except ValueError: pass
 else: raise AssertionError('digest')
print('PASS ST05')
