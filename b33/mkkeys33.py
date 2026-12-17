# keys33.json from keys32.json: shift by -41.04 s; Block 33 camera + events (voice timings)
import json,sys; sys.path.insert(0,'..'); from shiftkeys import shift
K0=json.load(open('../b32/keys32.json')); S=-41.04
SPEC=('tears','backflip','cnt_on','tag_on','mii_on','conv')
isd=lambda k: k.endswith('k') and k[1:-1].isdigit()
K=shift({k:v for k,v in K0.items() if k not in SPEC and not isd(k)},S)
K['tears']=[x+S for x in K0['tears']]; K['backflip']=[x+S for x in K0['backflip']]
for k in ('cnt_on','tag_on','mii_on'): K[k]=K0[k]+S
K['conv']=[K0['conv'][0]+S,K0['conv'][1]+S,K0['conv'][2]]
def shd(v):
    if isinstance(v,dict): return {a:shd(b) for a,b in v.items()}
    if isinstance(v,list): return [shd(x) for x in v]
    if isinstance(v,(int,float)) and not isinstance(v,bool): return v+S
    return v
for k,v in K0.items():
    if isd(k): K[k]=shd(v)
K['b32k'].pop('shut',None)
K['b33']=1
K['b33k']={'wall':[0.15,1.1],'boards_off':0.05,'cal':[5.6,6.3,7.0],'box':[11.4,11.95],'photo':12.3,'tag':14.95,
 'shut':[[0,0.25],[0.3,0.1],[2.3,0.1],[2.6,0.25]]}
K['cam']=[[0.0,-7.1,69.9,0.9,-7.2,80.5,-3.25,26],
 [0.5,-5.6,71.0,0.2,-1.0,80.0,-2.2,26],
 [1.4,0.2,75.2,-1.1,5.4,85.0,-2.2,26],
 [2.4,5.3,78.3,-1.65,5.3,85.0,-2.45,28],
 [4.6,5.6,78.5,-1.65,5.6,85.0,-2.45,28],
 [5.4,9.6,80.2,-1.72,9.6,82.9,-2.4,30],
 [11.0,9.6,80.3,-1.72,9.6,82.9,-2.4,30],
 [12.0,8.85,80.6,-1.85,8.85,83.2,-1.85,26],
 [15.9,8.85,80.7,-1.85,8.85,83.2,-1.85,26],
 [17.24,8.9,80.2,-1.8,8.9,83.3,-2.15,29]]
K['dof']=[11.0,[[0,9.5],[1.4,8.0],[2.4,7.5],[4.6,7.5],[5.4,2.7],[11.0,2.6],[12.0,2.6],[15.9,2.5],[17.24,3.4]]]
json.dump(K,open('keys33.json','w')); print(len(K))
