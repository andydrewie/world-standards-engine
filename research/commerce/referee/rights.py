"""Private sensitivity to contractual scope in the 625-world model. Stdlib."""
import collections as c
from itertools import product

def view(h):
    return tuple(x if x in 'AB' else '.' for x in h), h[2:].lower()

worlds = [''.join(s) for s in product('AaBb-',repeat=4)]
groups = c.defaultdict(list)
for h in worlds:
    groups[view(h)].append(h)
assert len(groups)==225
def result(predicate):
    undecided=[]
    yes=no=0
    for g in groups.values():
        options={predicate(h) for h in g}
        if len(options)>1:
            undecided.extend(g)
        elif True in options:
            yes+=len(g)
        else:
            no+=len(g)
    result = yes,no,len(undecided),sum(map(predicate,undecided))
    print(predicate.__name__,result)
    return result,undecided

def all_a(h):
    return h.lower()=='aaaa'
def no_b_right(h):
    return 'b' not in h.lower()
def no_b_service(h):
    return 'B' not in h
print('predicate, yes, no, open, true among open')
a,unknown_a = result(all_a)
b,unknown_b = result(no_b_right)
u,_ = result(no_b_service)
assert a==(4,561,60,12) and b==(9,481,135,72) and u==(256,369,0,0)
terms = c.Counter('full A' if all_a(h) else 'unallocated only' if no_b_right(h) else 'B right' for h in unknown_a)
assert terms=={'full A':12, 'unallocated only':20, 'B right':28}
assert set(unknown_a)<=set(unknown_b)
assert all(no_b_service(h) for h in unknown_b)
print('Original 60 open',dict(terms))
print('Original opens without service to B',sum(map(no_b_service,unknown_a)))
print('Same observable facts in worlds',', '.join(['aAAA','-AAA','bAAA']))
assert len({view(h) for h in ('aAAA','-AAA','bAAA')})==1
