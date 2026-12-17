# keys34.json from keys33.json: shift by -17.24 s; Block 34 camera + events (voice timings)
import json,sys; sys.path.insert(0,'..'); from shiftkeys import shift
K0=json.load(open('../b33/keys33.json')); S=-17.24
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
K['b33k'].pop('shut',None)
K['b34']=1
K['b34k']={'clip':0.0,'phoff':5.2,'tweet':4.85,'hl':[6.7,7.5],'age':[8.6,10.6],'monon':8.3,'mon':[8.6+0.26*i for i in range(7)],
 'boxlit':10.2,'pens':[13.6,14.9],'next':16.3,'after':17.1,'fade':[24.95,25.36],
 'shut':[[0,0.25],[4.5,0.25],[4.7,0.12],[5.6,0.12],[5.8,0.25],[23.1,0.25],[23.3,0.1],[24.4,0.1],[24.6,0.25]]}
K['cam']=[[0.0,8.9,80.2,-1.8,8.9,83.3,-2.15,29],
 [1.4,9.4,77.0,-0.75,9.6,90.0,-0.3,34],
 [3.0,9.6,75.8,-0.6,9.6,90.0,-0.6,34],
 [4.6,9.6,76.2,-0.65,9.6,90.0,-0.6,34],
 [5.6,9.6,81.31,-2.70,9.6,82.13,-2.70,26],
 [8.2,9.6,81.34,-2.70,9.6,82.13,-2.70,26],
 [9.2,9.65,80.35,-2.05,9.65,82.5,-2.55,28],
 [12.4,9.65,80.4,-2.05,9.65,82.5,-2.55,28],
 [13.3,9.6,80.1,-2.08,9.6,82.6,-2.34,26],
 [18.3,9.6,80.15,-2.08,9.6,82.6,-2.34,26],
 [20.0,9.6,74.6,-0.9,9.6,90.0,0.0,36],
 [23.0,9.6,74.8,-0.95,9.6,90.0,0.0,36],
 [24.4,9.957,82.15,-2.16,9.957,82.866,-2.218,40],
 [25.36,9.957,82.19,-2.165,9.957,82.866,-2.218,40]]
K['dof']=[11.0,[[0,3.4],[1.4,13.0],[4.6,14.0],[5.6,0.82],[8.2,0.79],[9.2,2.25],[12.4,2.2],[13.3,2.5],[18.3,2.45],[20.0,8.0],[23.0,8.0],[24.4,0.72],[25.36,0.68]]]
json.dump(K,open('keys34.json','w')); print(len(K))
