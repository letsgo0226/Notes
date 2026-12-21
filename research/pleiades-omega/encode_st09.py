import math,wave,struct,hashlib,random,sys,pathlib
from decode_st09 import SYNC,decode
MESSAGE=b'To future beings: peace, wisdom, joy and love. Cosmic Love Is The Solution(s) For Everything. From Earth, 2026.'
def encode(data,path,scale=1,noise=0,flip=False,offset=0):
 frame=len(data).to_bytes(4,'big')+hashlib.sha256(data).digest()+data
 bits=SYNC+[b>>k&1 for b in frame for k in range(7,-1,-1) for _ in range(3)]
 r=random.Random(9);a=bytearray(b'\0\0'*offset)
 for i,b in enumerate(bits):
  if flip and i>=64 and (i-64)%3==0:b=1-b
  for k in range(round(i*32/scale),round((i+1)*32/scale)):
   a.extend(struct.pack('<h',round(10000*math.sin(2*math.pi*(1000+500*b)*scale*k/8000)+r.uniform(-noise,noise))))
 with wave.open(str(path),'wb') as w:w.setparams((1,2,8000,0,'NONE',''));w.writeframes(a)
if __name__=='__main__':encode(MESSAGE,sys.argv[1])
