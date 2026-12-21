import numpy as np, wave, hashlib, struct, zlib, pathlib, sys
N=16; R=8000; B=512; PILOT=4096
H=lambda b:hashlib.sha256(b).digest()
def encode(data,path,scale=1.,noise=0.,burst=False):
 p=zlib.compress(data,9); frame=struct.pack('>II',len(p),len(data))+H(data)+p
 frame+=bytes((-len(frame))%B)
 bits=np.unpackbits(np.frombuffer(frame,dtype=np.uint8)).reshape(-1,B*8)
 bits=np.tile(bits,(1,3)).ravel(); t=np.arange(N)/R
 tones=np.array([np.sin(2*np.pi*f*t) for f in (1000,2000)])
 a=np.concatenate((np.sin(2*np.pi*1000*np.arange(PILOT)/R),tones[bits].ravel()))*10000
 if burst:a[PILOT+N*100:PILOT+N*200]*=-1; a[PILOT+N*100:PILOT+N*200]=0
 if scale!=1:a=np.interp(np.arange(round(len(a)/scale))*scale,np.arange(len(a)),a)
 if noise:a+=np.random.default_rng(10).normal(0,noise,len(a))
 with wave.open(str(path),'wb') as w:w.setparams((1,2,R,0,'NONE',''));w.writeframes(np.clip(a,-32768,32767).astype('<i2').tobytes())
def decode(path):
 with wave.open(str(path),'rb') as w:
  if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,R) or w.getnframes()>30000000:raise ValueError('format')
  a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
 # infer scale from total length: frame has integral number of fixed-size blocks; pilot FFT resolves ambiguity
 f=np.argmax(abs(np.fft.rfft(a[:2048]*np.hanning(2048),n=32768)))*R/32768
 blocks=round((len(a)*f/1000-PILOT)/(B*24*N)); total=PILOT+blocks*B*24*N
 scale=total/len(a)
 if not 1<=blocks<=100 or not .95<=scale<=1.05:raise ValueError('scale')
 y=np.interp(np.arange(total)/scale,np.arange(len(a)),a)[PILOT:].reshape(-1,N)
 t=np.arange(N)/R; e=[abs(y@np.exp(2j*np.pi*f*t)) for f in (1000,2000)]
 bits=(e[1]>e[0]).reshape(-1,3,B*8).sum(axis=1)>=2
 raw=np.packbits(bits).tobytes(); n,m=struct.unpack('>II',raw[:8]);
 if n>len(raw)-40 or m>2000000:raise ValueError('length')
 d=zlib.decompressobj(); out=d.decompress(raw[40:40+n],m+1)
 if len(out)!=m or not d.eof or H(out)!=raw[8:40]:raise ValueError('digest')
 return out,scale
if __name__=='__main__':
 mode,src,dst=sys.argv[1:];p=pathlib.Path(dst)
 if p.exists():raise FileExistsError(p)
 if mode=='encode':encode(pathlib.Path(src).read_bytes(),p)
 elif mode=='decode':p.write_bytes(decode(src)[0])
 else:raise ValueError('mode')
