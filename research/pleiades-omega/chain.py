import json,hashlib,base64,pathlib,sys
H=lambda b:hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def build(items):
 out=[]; prev='0'*64
 for name,b in items:
  p={'name':name,'previous':prev,'data':base64.b64encode(b).decode()};prev=H(canonical(p));out.append({'payload':p,'sha256':prev})
 return canonical(out)
def decode(raw):
 if len(raw)>2000000:raise ValueError('size')
 rows=json.loads(raw);prev='0'*64;out={}
 if not 1<=len(rows)<=64:raise ValueError('count')
 for row in rows:
  p=row['payload'];n=p['name']
  if n in out or not n or pathlib.Path(n).name!=n or n in ('.','..') or p['previous']!=prev or H(canonical(p))!=row['sha256']:raise ValueError('chain')
  out[n]=base64.b64decode(p['data'],validate=True);prev=row['sha256']
 return out
if __name__=='__main__':
 raw=pathlib.Path(sys.argv[1]).read_bytes();files=decode(raw);dest=pathlib.Path(sys.argv[2]);dest.mkdir()
 for n,b in files.items():(dest/n).write_bytes(b)
