# carry a block's keys into the next block: shift every time by S (end of previous block)
import json, sys
PAIRS={'people_out','count','day_on','beacon_spin','ink96','ring','ink925','grow','islabs','drips','paidmove'}
SCAL={'clip_start','pswap','stamp_hit','lbl_budget','ped_on','lbl_col','lbl_lt3','rim_on'}
KEEP={'cam','dof','start','end','us_xy','term_x','uptake_i'}
def shift(K,S):
    N={}
    for k,v in K.items():
        if k in KEEP or (isinstance(v,int) and k.startswith('b')): N[k]=v; continue
        if k in PAIRS: N[k]=[None if x is None else x+S for x in v]
        elif k in SCAL: N[k]=v+S
        elif isinstance(v,list) and v and isinstance(v[0],list): N[k]=[[x[0]+S]+x[1:] for x in v]
        else: print('UNSHIFTED',k,v); N[k]=v
    return N
