from pathlib import Path
import ast,shlex,base64,zlib

parts=[]
for name in ("putm_st08b","putm_st08c","putm_st09","putm_st10","putm_omega_cli"):
    text=Path(name+".py").read_text()
    # Keep the finite-tape evaluator and rename only the register evaluator.
    if name=="putm_st09":text=text.replace("def run(","def vmrun(")
    tree=ast.parse(text)
    tree.body=[n for n in tree.body if not (
        isinstance(n,ast.ImportFrom) and n.module.startswith("putm_")
        or isinstance(n,ast.If) and ast.unparse(n.test)=="__name__ == '__main__'"
        or isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str))]
    parts.append(ast.unparse(tree))
src="\n".join(parts)+"\ncli(sys.argv[1:])\n"
payload=base64.b85encode(zlib.compress(src.encode(),9))
boot='''import base64,zlib,shlex
SOURCE_QUINE="exec python3 -I -c "+shlex.quote("s="+repr(s)+";exec(s)")+' "$@"\n'
exec(zlib.decompress(base64.b85decode(PAYLOAD)))
'''.replace("' \"$@\"\n'","' \"$@\"\\n'").replace("PAYLOAD",repr(payload))
cmd="exec python3 -I -c "+shlex.quote("s="+repr(boot)+";exec(s)")+' "$@"\n'
Path("PUTM_ST_Omega.sh").write_bytes(cmd.encode())
print(len(cmd.encode()))
