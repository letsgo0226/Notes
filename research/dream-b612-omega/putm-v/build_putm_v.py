from pathlib import Path
import base64,shlex,zlib
import sys

raw=Path('putm_v_src.py').read_bytes()
def streams():
    for level in (9,8):
        for mem in range(2,10):
            for w in range(10,16):
                z=zlib.compressobj(level,zlib.DEFLATED,w,mem)
                yield z.compress(raw)+z.flush()
payload=min(streams(),key=len)
if len(sys.argv)>1 and sys.argv[1]=='binary':
    chars=bytes([0,10,13,39,126])
    e=payload
    for i in (4,0,1,2,3):e=e.replace(bytes([chars[i]]),b'~'+bytes([48+i]))
    boot='import os,sys,shlex,zlib\nb=os.fsencode(sys.argv.pop(1));q=bytes([39])\nB=("exec python3 -I -c "+shlex.quote(f"s={s!r};exec(s)")).encode()+b" "+q+b+q+b" \\"$@\\"\\n"\nfor i,v in enumerate(bytes([0,10,13,39,126])):b=b.replace(bytes([126,48+i]),bytes([v]))\nexec(zlib.decompress(b))'
    # Replacement strings for tilde are decoded last.
    out=("exec python3 -I -c "+shlex.quote("s="+repr(boot)+";exec(s)")+" '").encode()+e+b"' \"$@\"\n"
    name='PUTM_ST_Omega.sh'
else:
    boot="""import sys,shlex,zlib,base64
B=('exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+' \"$@\"\\n').encode()
exec(zlib.decompress(base64.b85decode(P)))""".replace('P)',repr(base64.b85encode(payload))+')')
    out=("exec python3 -I -c "+shlex.quote("s="+repr(boot)+";exec(s)")+' "$@"\n').encode()
    name='PUTM_ST_Omega_V_ascii.sh'
assert out.count(b'\n')==1 and b'\0' not in out and b'\r' not in out
Path(name).write_bytes(out)
print(name,len(out))
