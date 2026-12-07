from chain import *
import subprocess,tempfile,ast
root=pathlib.Path('/mnt/data'); here=pathlib.Path(__file__).parent
names=['PLEIADES-Historical-v1.json','PLEIADES-Autonomous-ST06.py'];items=[(n,(root/n).read_bytes()) for n in names]+[(n,(here/n).read_bytes()) for n in ['chain.py','robust.py','build.py']]
raw=build(items); (root/'PLEIADES-ST07-chain.json').write_bytes(raw)
S=(here/'chain.py').read_text().split("if __name__==")[0]+'''\nsource='P='+repr(P)+';S='+repr(S)+';exec(S)\\n'\nif len(sys.argv)==1:sys.stdout.write(source)\nelse:\n files=decode(P.encode());dest=pathlib.Path(sys.argv[1]);dest.mkdir()\n for n,b in files.items():(dest/n).write_bytes(b)\n (dest/'ST07-chain.json').write_bytes(P.encode())\n (dest/'ST07.py').write_text(source)\n'''
q=root/'PLEIADES-ST07.py';q.write_text('P='+repr(raw.decode())+';S='+repr(S)+';exec(S)\n')
with tempfile.TemporaryDirectory() as td:
 t=pathlib.Path(td);a=t/'q.py';a.write_bytes(q.read_bytes());assert subprocess.check_output([sys.executable,'-I',str(a)])==q.read_bytes();d=t/'out';subprocess.run([sys.executable,'-I',str(a),str(d)],check=True);assert all((d/n).read_bytes()==b for n,b in items);assert (d/'ST07.py').read_bytes()==q.read_bytes();assert decode(raw)==dict(items)
 for i in range(len(items)):
  rows=json.loads(raw);rows[i]['payload']['data']='AAAA'
  try:decode(canonical(rows))
  except ValueError:pass
  else:raise AssertionError('tamper')
 r=t/'research';subprocess.run([sys.executable,'-I',str(d/names[1]),str(r)],check=True);assert len((r/'core.sh').read_bytes())==961
 for n in ['verify.py','test_st03.py','test_st04.py','test_st05.py']:subprocess.run([sys.executable,str(r/n)],cwd=r,check=True,timeout=30)
 (r/'robust.py').write_bytes((d/'robust.py').read_bytes());subprocess.run([sys.executable,str(r/'robust.py')],check=True,timeout=60)
for p in [q,root/'PLEIADES-ST07-chain.json']:print(p.name,p.stat().st_size,H(p.read_bytes()))
