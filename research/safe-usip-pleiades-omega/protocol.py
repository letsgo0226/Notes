"""Offline synthetic model. Public test key; no real authorization."""
import hashlib,hmac,json
from dataclasses import dataclass,replace
KEY=b'public-fixture-only'
def sign(m):return hmac.new(KEY,json.dumps(m,sort_keys=True,separators=(',',':')).encode(),hashlib.sha256).hexdigest()
@dataclass(frozen=True)
class State:
 budget:int=3
 nonce:int=0
 revoked:bool=False
 stopped:bool=False
 version:int=1

def transition(s,m,tag):
 if type(m)!=dict or set(m)!={'nonce','cost','version','consent','approvals','scope'}:return s,False
 if any(type(m[k])!=int for k in ('nonce','cost','version','approvals')) or type(m['consent'])!=bool or type(m['scope'])!=str or type(tag)!=str:return s,False
 if not hmac.compare_digest(sign(m),tag):return s,False
 if s.revoked or s.stopped or m['nonce']!=s.nonce or m['version']!=s.version or not m['consent'] or m['scope']!='simulate' or not 2<=m['approvals']<=3 or not 1<=m['cost']<=s.budget:return s,False
 return replace(s,budget=s.budget-m['cost'],nonce=s.nonce+1),True

def control(s,event):
 # Trusted simulator events, never accepted from planner messages.
 if event=='stop':return replace(s,stopped=True)
 if event=='revoke':return replace(s,revoked=True)
 return s
