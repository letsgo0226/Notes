"""Deterministic, standard-library-only offline packaging search."""
from pathlib import Path
from base64 import b85encode
from shlex import quote
import ast
import io
import itertools
import lzma
import random
import tokenize
import zlib
import sys

tape = "--tape" in sys.argv[1:]
source = Path("putm_tape_src.py" if tape else "putm_min_src.py").read_text("ascii")
tree = ast.parse(source)
entry = "exec python3 -Ic "
trail = ' "$@"\n'

def lexical(text):
    """Remove optional whitespace but retain all significant line/indent tokens."""
    output = []
    depth = 0
    new = True
    previous = ""
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        ty, x = t.type,t.string
        if ty == tokenize.INDENT: depth += 1
        elif ty == tokenize.DEDENT: depth -= 1
        elif ty == tokenize.NEWLINE:
            output.append("\n");new=True
        elif ty not in (tokenize.NL, tokenize.ENDMARKER, tokenize.COMMENT):
            if new: output.append(" "*depth);new=False;previous=""
            if previous and (previous[-1].isalnum() or previous[-1]=="_") and (x[0].isalnum() or x[0]=="_"):
                output.append(" ")
            output.append(x);previous=x
    return "".join(output)

variants = {"original": source, "normalized": ast.unparse(tree)+"\n"}
try:
    lex=lexical(source)
    if ast.dump(ast.parse(lex)) == ast.dump(tree):
        variants["tokens"]=lex
except SyntaxError:
    pass

# Definitions can be reordered within the original import/definition section.
# No name is invoked before the command dispatcher, and assignment order stays fixed.
defs=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
rng=random.Random(2031)
lines=source.splitlines(keepends=True)
for k in range(22):
    bodies=defs.copy()
    rng.shuffle(bodies)
    chunks=[]
    end=0
    for base,body in zip(defs,bodies):
        chunks+=lines[end:base.lineno-1]+lines[body.lineno-1:body.end_lineno]
        end=base.end_lineno
    text="".join(chunks+lines[end:])
    assert sorted(ast.dump(x) for x in ast.parse(text).body)==sorted(ast.dump(x) for x in tree.body)
    variants[f"order-{k:02}"]=text

def build(payload, decoder, tail=""):
    # Only this tiny loader sees the compressed source; program data never enters exec.
    boot=("from base64 import b85decode as d\nimport "+decoder.split(".")[0]+",shlex,sys\n"
          "B=("+repr(entry)+"+shlex.quote(f's={s!r};exec(s)')+"+repr(trail)+").encode()\n"
          "exec("+decoder+"(d("+repr(b85encode(payload))+")"+tail+"))")
    return (entry+quote(f"s={boot!r};exec(s)")+trail).encode("ascii")

best={}
def offer(kind,variant,payload,decoder,tail="",parameters=()):
    b=build(payload,decoder,tail)
    if kind not in best or (len(b),b)<(len(best[kind][0]),best[kind][0]):
        best[kind]=b,variant,parameters

for variant, text in variants.items():
    raw=text.encode("ascii")
    ast.parse(text)
    for w,mem,lvl,strategy in itertools.product(range(10,16),range(2,10),(6,8,9),(0,1)):
        for W in (w,-w):
            try:
                enc=zlib.compressobj(lvl,zlib.DEFLATED,W,mem,strategy)
                data=enc.compress(raw)+enc.flush()
            except ValueError:
                continue
            args=(W,mem,lvl,strategy)
            if W<0: offer("raw-deflate",variant,data,"zlib.decompress",",-15",args)
            else: offer("zlib",variant,data,"zlib.decompress","",args)
    for preset in (0,3,5,6,9):
        offer("lzma-alone",variant,lzma.compress(raw,format=lzma.FORMAT_ALONE,preset=preset),"lzma.decompress","",preset)
        offer("xz",variant,lzma.compress(raw,preset=preset),"lzma.decompress","",preset)

for k,(v,form,p) in best.items():
    print(k,len(v),form,p)
kind,(out,variant,parameters)=min(best.items(),key=lambda a:(len(a[1][0]),a[0]))
assert out.isascii() and out.count(b"\n")==1 and out.endswith(b"\n")
name="PUTM_ST_Omega_Pure_Minimal"+("_Tape" if tape else "")+".sh"
Path(name).write_bytes(out)
print("selected",name,kind,variant,len(out))
