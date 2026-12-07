import math,struct,wave,json,hashlib,base64,pathlib,subprocess,sys
from st04 import STATES,operator,trajectory,metrics
NAMES=('core.sh','music.py','verify.py','README.md','modules.py','ST02.md','evolution.py','score.py','test_st03.py','ST03.md','st04.py','test_st04.py','snapshot-v1.json','ST04.md','st05.py','test_st05.py')
def histories():
 t=operator((1,0,0,0,0,0,0,1))
 return [trajectory(t,x) for x in STATES]
def audio(path,history):
 if not 1<=len(history)<=19 or any(x not in STATES for x in history): raise ValueError('history')
 rate=16000; data=bytearray()
 for x in history:
  notes=[130.8128*2**((12*(j//3)+(0,2,4,7,9)[min(k,4)])/12) for j,k in enumerate(metrics(x))]
  for i in range(rate):
   env=min(1,i/320,(rate-1-i)/320)
   y=sum(math.sin(2*math.pi*f*i/rate)+.2*math.sin(4*math.pi*f*i/rate) for f in notes)
   data.extend(struct.pack('<h',round(2000*env*y)))
 with wave.open(str(path),'wb') as w:
  w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(data)
def pack(root):
 root=pathlib.Path(root)
 d={n:base64.b64encode((root/n).read_bytes()).decode() for n in NAMES}
 p=json.dumps({'version':1,'files':d,'histories':histories()},sort_keys=True,separators=(',',':'))
 return json.dumps({'payload':p,'sha256':hashlib.sha256(p.encode()).hexdigest()},sort_keys=True)
def unpack(raw,target):
 if len(raw)>1000000: raise ValueError('size')
 d=json.loads(raw);p=d['payload']
 if hashlib.sha256(p.encode()).hexdigest()!=d['sha256']: raise ValueError('digest')
 v=json.loads(p)
 if v['version']!=1 or set(v['files'])!=set(NAMES): raise ValueError('manifest')
 data={n:base64.b64decode(v['files'][n],validate=True) for n in NAMES}
 target=pathlib.Path(target);target.mkdir(exist_ok=False)
 for n,b in data.items(): (target/n).write_bytes(b)
 return v['histories']
if __name__=='__main__':
 root=pathlib.Path(__file__).resolve().parent
 if sys.argv[1:] == ['pack']: print(pack(root))
 elif len(sys.argv)==3 and sys.argv[1]=='restore': unpack(sys.stdin.read(),sys.argv[2])
 elif len(sys.argv)==3 and sys.argv[1]=='audio': audio(sys.argv[2],histories()[0][0])
 else: raise SystemExit('pack | restore DIR | audio WAV')
