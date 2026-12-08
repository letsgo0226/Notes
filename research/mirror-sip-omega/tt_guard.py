"""Offline guard; preserve historical TT core."""
def validate(request):
    if type(request) is not list or len(request)!=2 or type(request[0]) is not list:
        return False
    pending=[(f,0) for f in request[0]+[request[1]]]
    count=0
    while pending:
        f,d=pending.pop()
        count+=1
        if count>128 or d>24:
            return False
        if type(f) is str:
            if not f or len(f)>64:
                return False
        elif type(f) is list and f and type(f[0]) is str:
            arity={"!":1,"&":2,"|":2}.get(f[0])
            if arity is None or len(f)!=arity+1:
                return False
            pending.extend((x,d+1) for x in f[1:])
        else:
            return False
    return True
