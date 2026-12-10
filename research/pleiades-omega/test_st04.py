from st04 import *
import tempfile,pathlib
assert len(STATES)==19
base=operator((1,0,0,0,0,0,0,1))
ends={tuple(trajectory(base,x)[1]) for x in STATES}
assert ends=={((2,2,2),)}
assert restore(snapshot(base))==base
assert snapshot(restore(snapshot(base)))==snapshot(base)
for i in range(8):
 t=operator(tuple(int(j==i) for j in range(8)))
 assert all(len(trajectory(t,x)[1])==1 for x in STATES)
 assert higher(t)==tuple(t[STATES.index(y)] for y in t)
cycle=list(STATES);cycle[0],cycle[1]=cycle[1],cycle[0]
assert len(trajectory(cycle,STATES[0])[1])==2
assert higher(cycle)==STATES
assert trajectory(operator((0,0,1,0,0,0,0,0)),(2,2,2))[1]!=[(2,2,2)]
d=json.loads(snapshot(base));d['sha256']='0'*64
try: restore(json.dumps(d))
except ValueError: pass
else: raise AssertionError('corruption')
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/'a.wav';audio(p,trajectory(base,STATES[0])[0]);
 with wave.open(str(p),'rb') as w: assert w.getframerate()==16000 and w.getnframes()==len(trajectory(base,STATES[0])[0])*32000
print('PASS',len(STATES),ends)
