from pathlib import Path
from base64 import b85encode
from zlib import compress
from shlex import quote
data=b85encode(compress(Path("putm_compact_src.py").read_bytes(),9))
src="import base64,zlib,shlex\nSOURCE_QUINE='exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+"+repr(' "$@"\n')+"\nexec(zlib.decompress(base64.b85decode("+repr(data)+")))"
out=("exec python3 -I -c "+quote('s='+repr(src)+';exec(s)')+' "$@"\n').encode()
assert len(out)<=2048,len(out)
Path("PUTM_ST_Omega_compact.sh").write_bytes(out)
print(len(out))
