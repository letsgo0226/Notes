import wave,math,struct,hashlib,sys,pathlib
P=bytes([2,3,5,7,11,13,17,19]); SYNC=[b>>k&1 for b in P for k in range(7,-1,-1)]
def decode(path,scale=1):
 with wave.open(str(path),'rb') as w:
  if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,8000) or w.getnframes()>40000000:raise ValueError('format')
  a=struct.unpack('<%dh'%w.getnframes(),w.readframes(w.getnframes()))
 n=32/scale
 def bit(i,off):
  j=round(off+i*n); z=a[j:round(off+(i+1)*n)]
  return int(sum(sum(v*f(2*math.pi*1500*scale*k/8000) for k,v in enumerate(z))**2 for f in (math.sin,math.cos))>sum(sum(v*f(2*math.pi*1000*scale*k/8000) for k,v in enumerate(z))**2 for f in (math.sin,math.cos)))
 off=next((o for o in range(65) if [bit(i,o) for i in range(64)]==SYNC and abs((len(a)-o)/n-round((len(a)-o)/n))<.04 and (round((len(a)-o)/n)-64)%24==0),None)
 if off is None:raise ValueError('sync')
 out=bytearray();b=0
 for i in range((round((len(a)-off)/n)-64)//3):
  b=b*2+(sum(bit(64+3*i+j,off) for j in range(3))>=2)
  if i%8==7:out.append(b);b=0
  if len(out)>=36 and len(out)==36+int.from_bytes(out[:4],'big'):break
 d=bytes(out[36:])
 if len(out)<36 or len(d)!=int.from_bytes(out[:4],'big') or hashlib.sha256(d).digest()!=out[4:36]:raise ValueError('digest')
 return d
if __name__=='__main__':
 p=pathlib.Path(sys.argv[2]);p.open('xb').write(decode(sys.argv[1],float(sys.argv[3]) if len(sys.argv)>3 else 1))
