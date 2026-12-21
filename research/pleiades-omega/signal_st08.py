import hashlib,struct,wave,math,array,sys,pathlib,random
RATE=16000
# Stereo: original melody on left; triplicated signed PCM symbols on right.
def encode(data,path):
 if len(data)>2000000: raise ValueError('size')
 frame=b'PL08'+struct.pack('>I',len(data))+hashlib.sha256(data).digest()+data
 a=array.array('h'); notes=(261.63,329.63,392,440,392,329.63)
 for b in frame:
  for k in range(7,-1,-1):
   for _ in range(3):
    i=len(a)//2; f=notes[(i//8000)%len(notes)]; t=i/RATE
    a.extend((int(3500*math.sin(2*math.pi*f*t)+1000*math.sin(4*math.pi*f*t)),12000 if b>>k&1 else -12000))
 if sys.byteorder!='little':a.byteswap()
 with wave.open(str(path),'wb') as w:w.setparams((2,2,RATE,0,'NONE',''));w.writeframes(a.tobytes())
def decode(path,noise=0,gain=1,flip=False):
 with wave.open(str(path),'rb') as w:
  if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(2,2,RATE) or w.getnframes()>48001000:raise ValueError('format')
  a=array.array('h',w.readframes(w.getnframes()))
 if sys.byteorder!='little':a.byteswap()
 r=random.Random(8); out=bytearray(); b=0
 for i in range(0,len(a)//2-2,3):
  votes=sum((gain*a[2*(i+j)+1]+r.uniform(-noise,noise))*( -1 if flip and j==0 else 1)>0 for j in range(3))
  b=(b<<1)|(votes>=2)
  if i//3%8==7:out.append(b);b=0
 if out[:4]!=b'PL08' or len(out)<40:raise ValueError('header')
 n=struct.unpack('>I',out[4:8])[0];data=bytes(out[40:])
 if len(data)!=n or hashlib.sha256(data).digest()!=out[8:40]:raise ValueError('digest')
 return data
if __name__=='__main__':
 mode,src,dst=sys.argv[1:];p=pathlib.Path(dst)
 if p.exists():raise FileExistsError(p)
 if mode=='encode':encode(pathlib.Path(src).read_bytes(),p)
 elif mode=='decode':p.write_bytes(decode(src))
 else:raise ValueError('mode')
