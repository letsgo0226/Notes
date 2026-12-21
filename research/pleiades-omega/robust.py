from st04 import STATES,operator,trajectory,higher
import itertools,json
counts={}; cycles=0; idem=0
for w in itertools.product((-1,0,1),repeat=8):
 t=operator(w); ends={tuple(trajectory(t,x)[1]) for x in STATES}
 cycles+=any(len(e)>1 for e in ends);idem+=higher(t)==t
 key=str(len(ends));counts[key]=counts.get(key,0)+1
print(json.dumps({'weights':6561,'terminal_counts':counts,'cyclic_operators':cycles,'idempotent':idem},sort_keys=True))
