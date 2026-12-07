import wave,array,sys,math,hashlib,zlib,struct

def decode(path):
 with wave.open(str(path),'rb') as w:
  if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,8000) or w.getnframes()>30000000:raise ValueError('format')
  a=array.array('h',w.readframes(w.getnframes()))
 if sys.byteorder!='little':a.byteswap()
 if len(a)<4096:raise ValueError('short')
 # Count rising zero crossings in pilot; infer integral frame size.
 f=sum(a[i]<=0<a[i+1] for i in range(2047))*8000/2047
 b=round((len(a)*f/1000-4096)/196608)
 total=4096+b*196608;s=total/len(a)
 if not 1<=b<=100 or not .95<=s<=1.05:raise ValueError('scale')
 c=[[complex(math.cos(k*f),math.sin(k*f)) for k in range(16)] for f in (math.pi/4,math.pi/2)]
 def bit(j):
  x=[]
  for k in range(16):
   t=(4096+16*j+k)/s;i=int(t);v=t-i
   x.append(a[i]*(1-v)+a[min(i+1,len(a)-1)]*v)
  return abs(sum(v*u for v,u in zip(x,c[1])))>abs(sum(v*u for v,u in zip(x,c[0])))
 out=bytearray()
 for block in range(b):
  j=block*12288
  for k in range(0,4096,8):
   v=0
   for i in range(k,k+8):v=2*v+(sum(bit(j+i+r*4096) for r in range(3))>=2)
   out.append(v)
 n,m=struct.unpack('>II',out[:8])
 if n>len(out)-40 or m>2000000:raise ValueError('length')
 d=zlib.decompressobj();p=d.decompress(out[40:40+n],m+1)
 if len(p)!=m or not d.eof or d.unused_data or hashlib.sha256(p).digest()!=out[8:40]:raise ValueError('digest')
 return p
if __name__=='__main__':
 p=decode(sys.argv[1]);open(sys.argv[2],'xb').write(p)
