import bpy, math, sys, os, json, random
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'still'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; FPS=30; S.render.fps=FPS; S.frame_start=1
DUR=34.0; NF=round(DUR*FPS); S.frame_end=NF
T=lambda s:1+round(s*FPS)
def img(n): return bpy.data.images.load(os.path.join(D,n))
def mat(name,imgname,alpha=True,world_map=None,grow=None,rough=0.9,spec=0.15):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    bs=N['Principled BSDF']; bs.inputs['Roughness'].default_value=rough
    bs.inputs['Specular IOR Level'].default_value=spec
    tx=N.new('ShaderNodeTexImage'); tx.image=img(imgname); tx.interpolation='Cubic'
    if world_map:
        geo=N.new('ShaderNodeNewGeometry'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
        x0,w,y0,h=world_map
        mx=N.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=1/w; mx.inputs[2].default_value=-x0/w; L.new(sep.outputs[0],mx.inputs[0])
        my=N.new('ShaderNodeMath'); my.operation='MULTIPLY_ADD'; my.inputs[1].default_value=1/h; my.inputs[2].default_value=-y0/h; L.new(sep.outputs[1],my.inputs[0])
        cmb=N.new('ShaderNodeCombineXYZ'); L.new(mx.outputs[0],cmb.inputs[0]); L.new(my.outputs[0],cmb.inputs[1]); L.new(cmb.outputs[0],tx.inputs[0])
    L.new(tx.outputs['Color'],bs.inputs['Base Color'])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.0; nz.inputs['Detail'].default_value=4
    gpos=N.new('ShaderNodeNewGeometry'); L.new(gpos.outputs['Position'],nz.inputs['Vector'])
    nz2=N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value=60; nz2.inputs['Detail'].default_value=2; L.new(gpos.outputs['Position'],nz2.inputs['Vector'])
    mx_=N.new('ShaderNodeMath'); mx_.operation='MULTIPLY_ADD'; mx_.inputs[1].default_value=0.12; L.new(nz2.outputs['Fac'],mx_.inputs[0]); L.new(nz.outputs['Fac'],mx_.inputs[2])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.35; bp.inputs['Distance'].default_value=0.004
    L.new(mx_.outputs[0],bp.inputs['Height']); L.new(bp.outputs['Normal'],bs.inputs['Normal'])
    a_out=tx.outputs['Alpha']
    if grow is not None:   # reveal where world coord (0=x,1=y) < value (or > value if grow=='-y')
        geo=N.new('ShaderNodeNewGeometry'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
        v=N.new('ShaderNodeValue'); v.name='grow'; v.outputs[0].default_value=0
        lt=N.new('ShaderNodeMath')
        if grow=='-y': lt.operation='GREATER_THAN'; L.new(sep.outputs[1],lt.inputs[0])
        else: lt.operation='LESS_THAN'; L.new(sep.outputs[grow],lt.inputs[0])
        L.new(v.outputs[0],lt.inputs[1])
        mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(a_out,mu.inputs[0]); L.new(lt.outputs[0],mu.inputs[1]); a_out=mu.outputs[0]
    fade=N.new('ShaderNodeValue'); fade.name='fade'; fade.outputs[0].default_value=1
    mu2=N.new('ShaderNodeMath'); mu2.operation='MULTIPLY'; L.new(a_out,mu2.inputs[0]); L.new(fade.outputs[0],mu2.inputs[1])
    if alpha: L.new(mu2.outputs[0],bs.inputs['Alpha'])
    return m
def plane(name,x,y,z,w,h,m,anchor='c'):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.name=name
    o.scale=(w,h,1); bpy.ops.object.transform_apply(scale=True)
    if anchor=='b':
        for v in o.data.vertices: v.co.y+=h/2
    if anchor=='l':
        for v in o.data.vertices: v.co.x+=w/2
    o.location=(x,y,z); o.data.materials.append(m); return o
def iplane(name,f,x,y,h,z=0.0004,anchor='c',**kw):
    im=img(f); w=h*im.size[0]/im.size[1]; return plane(name,x,y,z,w,h,mat(name,f,**kw),anchor)
def keyval(m,node,f,v):
    n=m.node_tree.nodes[node]; n.outputs[0].default_value=v; n.outputs[0].keyframe_insert('default_value',frame=f)
def key(o,path,f,v):
    setattr(o,path,v); o.keyframe_insert(path,frame=f)
def appear(o,t,pop=1.3,hold_before=True):
    m=o.data.materials[0]; keyval(m,'fade',1,0); keyval(m,'fade',T(t)-1,0); keyval(m,'fade',T(t),1)
    s0=tuple(o.scale); key(o,'scale',T(t),(s0[0]*pop,s0[1]*pop,1)); key(o,'scale',T(t)+5,s0)
def wipe(o,axis,a,b,t0,t1):
    m=o.data.materials[0]; keyval(m,'grow',1,a); keyval(m,'grow',T(t0),a); keyval(m,'grow',T(t1),b)
# ================= paper 3.6 x 1.2 m =================
pm=mat('paper','paper6.jpg',alpha=False,rough=0.95,spec=0.1)
plane('paper',-0.2,0.1,0,3.6,1.2,pm)
# ================= PART A: notable models bars (AI Index 2026: 2025 counts) =================
U=0.006; BW=0.1
bars={'us':(-0.2,59),'cn':(0.0,35)}
for k,(x,v) in bars.items():
    m=mat('m_'+k,f'bar2_{k}.png',world_map=(x-BW/2,BW,0,BW*2400/420),grow=1,rough=0.75,spec=0.25)
    plane('bar_'+k,x,0,0.0003,BW,v*U,m,anchor='b')
plane('baseline',-0.01,0,0.0002,0.74,0.74*60/6000,mat('ink','line2.png',rough=0.8))
SW,SH=0.14,0.042
stk={}
for k,(x,y,r) in {'us':(-0.29,0.28,2.0),'cn':(0.09,0.15,-1.5),'in':(0.26,0.03,1.0)}.items():
    o=plane('st_'+k,x,y,0.004,SW,SH,mat('s_'+k,f'st2_{k}.png',rough=0.6,spec=0.3)); o.rotation_euler[2]=math.radians(r); stk[k]=o
    bpy.ops.object.modifier_add(type='SOLIDIFY'); o.modifiers[-1].thickness=0.0012
nums={}
for k,x,y,h in [('59',-0.2,59*U+0.012,0.06),('35',0.0,35*U+0.012,0.06),('0',0.26,0.062,0.09)]:
    nums[k]=iplane('num_'+k,f'n_{k}.png',x,y,h,anchor='b',rough=0.8)
for f,y,h in [('src1.png',-0.032,0.016),('src2.png',-0.054,0.011)]:
    im=img(f); w=h*im.size[0]/im.size[1]; plane(f,0.355-w,y,0.0003,w,h,mat('m'+f,f),anchor='l')
for k,a,b in [('cn',2.3,3.4),('us',2.35,4.4)]:
    m=bpy.data.materials['m_'+k]; v=bars[k][1]*U
    keyval(m,'grow',1,-0.001); keyval(m,'grow',T(a),-0.001); keyval(m,'grow',T(b),v+0.002)
    o=stk[k]; off=(v+0.002)-o.location[1]
    fc=o.driver_add('location',1); dr=fc.driver; dr.type='SCRIPTED'
    var=dr.variables.new(); var.name='g'; var.type='SINGLE_PROP'
    var.targets[0].id_type='MATERIAL'; var.targets[0].id=m; var.targets[0].data_path='node_tree.nodes["grow"].outputs[0].default_value'
    dr.expression=f'max(0.028,g-{off:.4f})'
for k,s in [('35',3.5),('59',4.5),('0',9.85)]:
    appear(nums[k],s)
# India's three models slide in beside the INDIA sticker; the count still reads 0
for i,(k,y,r,t) in enumerate([('krutrim',0.105,-3,8.7),('indus',0.07,2,8.9),('sarvam',0.035,-1.5,9.1)]):
    im=img(f'k_{k}.png'); h=0.026; w=h*im.size[0]/im.size[1]
    o=plane('k_'+k,0,0,0.005+i*0.0006,w,h,mat('k_'+k,f'k_{k}.png',rough=0.6,spec=0.3)); o.rotation_euler[2]=math.radians(r)
    bpy.ops.object.modifier_add(type='SOLIDIFY'); o.modifiers[-1].thickness=0.001
    m=o.data.materials[0]; keyval(m,'fade',1,0); keyval(m,'fade',T(t)-1,0); keyval(m,'fade',T(t),1)
    key(o,'location',1,(0.75,y+0.02,o.location.z)); key(o,'location',T(t),(0.75,y+0.02,o.location.z)); key(o,'location',T(t+0.35),(0.42,y,o.location.z))
# ================= light / world =================
bpy.ops.object.empty_add(location=(0.3,0.05,0)); aim=bpy.context.object
bpy.ops.object.light_add(type='AREA',location=(-1.1,1.3,1.6)); k1=bpy.context.object; k1.data.energy=95; k1.data.size=0.8; k1.data.color=(1,0.95,0.86)
c=k1.constraints.new('TRACK_TO'); c.target=aim; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.97,0.98,1.0,1); bg.inputs[1].default_value=0.42
def add_age(m):
    N=m.node_tree.nodes; L=m.node_tree.links; bs=N['Principled BSDF']; tx=[n for n in N if n.type=='TEX_IMAGE'][0]
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'
    v=N.new('ShaderNodeValue'); v.name='age'; v.outputs[0].default_value=0
    L.new(v.outputs[0],mx.inputs['Factor']); L.new(tx.outputs['Color'],mx.inputs['A']); mx.inputs['B'].default_value=(0.93,0.82,0.6,1)
    L.new(mx.outputs['Result'],bs.inputs['Base Color'])
# --- Stanford live print ---
spi=img('stanford_print.png'); SPW=0.25; SPH=SPW*spi.size[1]/spi.size[0]
sp_=plane('stanford',-0.05,-0.245,0.0005,SPW,SPH,mat('stanford','stanford_print.png',alpha=False,rough=0.3,spec=0.5)); sp_.rotation_euler[2]=math.radians(3)
stx=[n for n in bpy.data.materials['stanford'].node_tree.nodes if n.type=='TEX_IMAGE'][0]
sq=bpy.data.images.load(os.path.join(D,'st_seq','0001.png')); sq.source='SEQUENCE'; stx.image=sq
stx.image_user.frame_duration=40; stx.image_user.frame_start=1; stx.image_user.frame_offset=0; stx.image_user.use_auto_refresh=True; stx.image_user.use_cyclic=False
# --- taped tweet print with year roll ---
PW=0.26; PH=PW*2200/2460
pt=plane('tweet',0.85,0.15,0.0004,PW,PH,mat('tweet','tweet_print.png',alpha=False,rough=0.8,spec=0.2)); pt.rotation_euler[2]=math.radians(-2)
add_age(bpy.data.materials['tweet'])
yw,yh=PW*150/2460,PH*66/2200; yxo=(1369.5/2460-0.5)*PW; yyo=(0.5-192/2200)*PH
ym_=bpy.data.materials.new('years'); ym_.use_nodes=True; N=ym_.node_tree.nodes; L=ym_.node_tree.links; bs=N['Principled BSDF']; bs.inputs['Roughness'].default_value=0.8
tx=N.new('ShaderNodeTexImage'); tx.image=img('years.png'); tx.extension='EXTEND'
uv=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'],sp.inputs[0])
kv=N.new('ShaderNodeValue'); kv.name='yr'; kv.outputs[0].default_value=0
m1=N.new('ShaderNodeMath'); m1.operation='MULTIPLY'; m1.inputs[1].default_value=0.25; L.new(sp.outputs[1],m1.inputs[0])
m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY_ADD'; m2.inputs[1].default_value=-0.25; m2.inputs[2].default_value=0.75; L.new(kv.outputs[0],m2.inputs[0])
ad=N.new('ShaderNodeMath'); ad.operation='ADD'; L.new(m1.outputs[0],ad.inputs[0]); L.new(m2.outputs[0],ad.inputs[1])
cb=N.new('ShaderNodeCombineXYZ'); L.new(sp.outputs[0],cb.inputs[0]); L.new(ad.outputs[0],cb.inputs[1]); L.new(cb.outputs[0],tx.inputs[0])
L.new(tx.outputs['Color'],bs.inputs['Base Color']); add_age(ym_)
yp=plane('year',0,0,0,yw,yh,ym_); yp.parent=pt; yp.location=(yxo,yyo,0.0002)
for (tx_,ty_,r) in [(-0.11,0.105,35),(0.11,0.105,-35)]:
    tp=plane('tape',0,0,0,0.065,0.02,mat('tape','tape.png',rough=0.6,spec=0.3)); tp.parent=pt; tp.location=(tx_,ty_,0.0008); tp.rotation_euler[2]=math.radians(r)
bpy.context.view_layer.update()
YP=pt.matrix_world @ Vector((yxo,yyo,0)); YX,YY=YP.x,YP.y
for k,t in [(0,6.6),(1,6.75),(1,7.0),(2,7.15),(2,7.4),(3,7.55)]: keyval(ym_,'yr',T(t),k)
for mname in ['tweet','years']:
    mm=bpy.data.materials[mname]; keyval(mm,'age',1,0); keyval(mm,'age',T(6.6),0); keyval(mm,'age',T(7.6),0.85)
# --- magnifying glass ---
bpy.ops.object.empty_add(); mg=bpy.context.object; mg.name='mag'
R0=0.03
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=R0); ln_=bpy.context.object; ln_.scale=(1,1,0.22); bpy.ops.object.shade_smooth()
gm=bpy.data.materials.new('glass'); gm.use_nodes=True; gn=gm.node_tree.nodes; gl=gm.node_tree.links
for n in list(gn):
    if n.type=='BSDF_PRINCIPLED': gn.remove(n)
g=gn.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value=1.5; g.inputs['Roughness'].default_value=0.0; g.inputs['Color'].default_value=(0.98,0.99,0.98,1)
gl.new(g.outputs[0],gn['Material Output'].inputs['Surface']); ln_.data.materials.append(gm); ln_.parent=mg
bpy.ops.mesh.primitive_torus_add(major_radius=R0+0.0015,minor_radius=0.0028,major_segments=96,minor_segments=16); rim=bpy.context.object; bpy.ops.object.shade_smooth()
bm=bpy.data.materials.new('brass'); bm.use_nodes=True; b=bm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.72,0.52,0.22,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=0.3
rim.data.materials.append(bm); rim.parent=mg
ang=math.radians(-40)
bpy.ops.mesh.primitive_cylinder_add(radius=0.0065,depth=0.11,vertices=32); hd=bpy.context.object; bpy.ops.object.shade_smooth()
hd.rotation_euler=(0,math.radians(90),ang); hd.location=((R0+0.065)*math.cos(ang),(R0+0.065)*math.sin(ang),0)
wm=bpy.data.materials.new('wood'); wm.use_nodes=True; w=wm.node_tree.nodes['Principled BSDF']; w.inputs['Base Color'].default_value=(0.16,0.07,0.03,1); w.inputs['Roughness'].default_value=0.35
hd.data.materials.append(wm); hd.parent=mg
bpy.ops.mesh.primitive_cylinder_add(radius=0.0045,depth=0.016,vertices=24); fr_=bpy.context.object
fr_.rotation_euler=(0,math.radians(90),ang); fr_.location=((R0+0.008)*math.cos(ang),(R0+0.008)*math.sin(ang),0); fr_.data.materials.append(bm); fr_.parent=mg
random.seed(3)
for t in [5.6,6.2,6.6,7.0,7.4,7.8,8.4]:
    mg.location=(YX+random.uniform(-0.0012,0.0012),YY+random.uniform(-0.001,0.001),0.016+random.uniform(-0.0006,0.0006)); mg.keyframe_insert('location',frame=T(t))
# ================= PART B: the race (AI Index 2026, Fig 2.1.3, Arena) =================
RJ=json.load(open(os.path.join(D,'race.json'))); US,CN,XS=RJ['US'],RJ['CN'],RJ['XS']
X0=-1.62
def yv(s): return (s-950)/600*0.40
def xm(i): return X0+i*XS
lines={}
for k in ['us','cn']:
    o=plane('line_'+k,X0-0.01+RJ['CWm']/2,RJ['CHm']/2,0.0025 if k=='us' else 0.0018,RJ['CWm'],RJ['CHm'],mat('line_'+k,f'line_{k}.png',grow=0,rough=0.7,spec=0.25)); lines[k]=o
plane('xaxis',X0-0.02+0.38,-0.006,0.0002,0.76,0.76*60/6000,mat('xax','line2.png',rough=0.8),anchor='c')
plane('yaxis',X0-0.02,0.212,0.0002,0.436*60/2200,0.436,mat('yax','vline.png',rough=0.8))
tk={}
for name,i in [('JUN_2023',1),('FEB_2025',21),('MAR_2026',34)]:
    tk[name]=iplane('tk_'+name,f'tk_{name}.png',xm(i),-0.03,0.016)
title=iplane('r_title','r_title.png',X0-0.02,0.47,0.022,anchor='l',grow=0)
srcr=iplane('r_src','r_src.png',X0-0.02,-0.058,0.013,anchor='l',grow=0)
def stkcard(name,f,h):
    o=iplane(name,f,0,0,h,z=0.004,rough=0.6,spec=0.3)
    bpy.ops.object.modifier_add(type='SOLIDIFY'); o.modifiers[-1].thickness=0.0012; return o
rs={'us':stkcard('rs_us','st2_us.png',0.032),'cn':stkcard('rs_cn','st2_cn.png',0.032)}
tag1=stkcard('tag_gpt4','tag_gpt4.png',0.024); tag1.location=(xm(0)+0.06,yv(1322)+0.035,0.0045); tag1.rotation_euler[2]=math.radians(2)
tag2=stkcard('tag_ds','tag_ds.png',0.024); tag2.location=(xm(21)+0.04,yv(1400)-0.05,0.0045); tag2.rotation_euler[2]=math.radians(-2.5)
appear(tag1,17.0); appear(tag2,23.4)
ring=iplane('ring','ring.png',xm(21),yv(1402),0.05,z=0.0036); appear(ring,24.4,pop=1.15)
b1h=yv(1315)-yv(987)
brk1=plane('brk1',xm(1)+0.016,yv(987)+b1h/2,0.0032,0.018,b1h,mat('brk1','brk1.png',grow='-y'))
wipe(brk1,1,yv(1315)+0.01,yv(987)-0.01,19.95,20.7)
b2h=yv(1503)-yv(1464)+0.006
brk2=plane('brk2',xm(34)+0.016,(yv(1503)+yv(1464))/2,0.0032,0.010,b2h,mat('brk2','brk2.png',grow='-y'))
wipe(brk2,1,yv(1503)+0.01,yv(1464)-0.01,30.55,30.85)
pct=iplane('pct','pct.png',xm(34)-0.05,0.40,0.055,z=0.0034,anchor='b'); appear(pct,30.75)
appear(tk['FEB_2025'],21.4,pop=1.15); appear(tk['MAR_2026'],26.9,pop=1.15)
for name in ['JUN_2023']: appear(tk[name],12.6,pop=1.1)
wipe(title,0,X0-0.03,X0+0.5,28.45,29.0); wipe(srcr,0,X0-0.03,X0+0.62,28.9,29.5)
for o in [lines['us'],lines['cn']]:
    pass
def ease(u): u=min(max(u,0),1); return u*u*(3-2*u)
def mt(t):
    if t<12.3: return -0.3
    if t<12.9: return -0.3+1.3*ease((t-12.3)/0.6)
    if t<21.4: return 1.0
    if t<23.35: return 1+20*ease((t-21.4)/1.95)
    if t<26.9: return 21.0
    if t<28.4: return 21+13*ease((t-26.9)/1.5)
    return 34.0
def head(data,m):
    m=min(max(m,0),34); i=int(min(m,33)); f=m-i; return data[i]*(1-f)+data[i+1]*f
for k in ['us','cn']:
    keyval(lines[k].data.materials[0],'fade',1,0); keyval(lines[k].data.materials[0],'fade',T(12.25),0); keyval(lines[k].data.materials[0],'fade',T(12.3),1)
    m=rs[k].data.materials[0]; keyval(m,'fade',1,0); keyval(m,'fade',T(12.35),0); keyval(m,'fade',T(12.55),1)
for f in range(T(11.5),NF+1):
    t=(f-1)/FPS; m=mt(t)
    for k in ['us','cn']:
        mm=lines[k].data.materials[0]; keyval(mm,'grow',f,xm(max(m,0))-0.002 if m>0 else X0-0.02)
    yu,yc=yv(head(US,m)),yv(head(CN,m)); gap=yu-yc; sp=min(max((0.07-gap)/0.07,0),1)*0.024
    xh=xm(max(m,0))+0.085
    key(rs['us'],'location',f,(xh,yu+sp,0.0045)); key(rs['cn'],'location',f,(xh,max(yc-sp,0.018),0.0042))
for o in [ring,brk1,brk2,pct,lines['us'],lines['cn']]: o.visible_shadow=False
# ================= camera =================
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam
cam.data.lens=85; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=0.85
TILT=math.radians(20)
def camkey(f,tx,ty,d):
    cam.location=(tx,ty-d*math.sin(TILT),d*math.cos(TILT)); cam.rotation_euler=(TILT,0,0)
    cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    cam.data.dof.focus_distance=d; cam.data.dof.keyframe_insert('focus_distance',frame=f)
CK=[(0,-0.05,-0.25,0.45),(1.3,-0.05,-0.25,0.42),(1.75,-0.06,-0.2,0.8),(2.3,-0.08,0.10,1.45),(3.3,-0.09,0.16,1.4),(4.45,-0.15,0.29,1.45),
    (5.2,-0.015,0.18,2.3),(5.65,-0.01,0.18,2.22),(6.25,0.85,0.15,1.0),(6.6,YX,YY,0.47),(7.9,YX,YY,0.43),(8.55,0.25,0.11,1.35),(9.9,0.25,0.11,1.2),(11.55,0.25,0.11,1.12),
    (12.45,xm(1)+0.1,0.13,1.15),(15.9,xm(1)+0.1,0.13,1.08),(16.9,xm(1)+0.1,0.15,1.08),(19.6,xm(1)+0.1,0.13,1.1),(21.3,xm(1)+0.1,0.13,1.12),
    (22.4,xm(11)+0.08,0.26,0.86),(23.35,xm(21)+0.04,0.29,0.8),(24.3,xm(21)+0.02,0.28,0.66),(26.7,xm(21)+0.025,0.285,0.64),
    (27.7,xm(28)+0.05,0.32,0.86),(28.45,xm(34)+0.02,0.34,0.9),(29.6,X0+0.41,0.2,2.05),(30.35,X0+0.42,0.2,2.02),(31.2,xm(34)-0.01,0.385,1.0),(DUR,xm(34)-0.015,0.385,0.94)]
for t,x,y,d in CK: camkey(T(t),x,y,d)
for t,fs in [(0,3.5),(1.3,3.5),(2.1,0.85),(5.9,0.85),(6.45,4.0),(7.8,4.0),(8.4,0.85),(DUR,0.85)]:
    cam.data.dof.aperture_fstop=fs; cam.data.dof.keyframe_insert('aperture_fstop',frame=T(t))
# linear on per-frame race keys
for ob in [rs['us'],rs['cn'],lines['us'],lines['cn']]:
    ad_=ob.animation_data if ob.animation_data else None
for mt_ in [lines['us'].data.materials[0],lines['cn'].data.materials[0]]:
    pass
# ================= render =================
try:
    cp=bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type='OPTIX'; cp.refresh_devices()
    for dv in cp.devices: dv.use=(dv.type=='OPTIX')
    GPU=any(dv.use for dv in cp.devices)
except Exception: GPU=False
R=S.render; R.engine='CYCLES'; S.cycles.device='GPU' if GPU else 'CPU'; S.cycles.samples=int(args[1]) if len(args)>1 else 24
S.cycles.use_denoising=True; S.cycles.denoiser='OPTIX' if GPU else 'OPENIMAGEDENOISE'; S.cycles.max_bounces=6; S.cycles.transmission_bounces=4; S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=1; S.cycles.transparent_max_bounces=8
R.resolution_x=1920; R.resolution_y=1080; R.resolution_percentage=int(args[2]) if len(args)>2 else 100
R.use_motion_blur=True; R.motion_blur_shutter=0.5; R.use_persistent_data=True
S.view_settings.view_transform='Standard'; S.view_settings.look='None'
R.image_settings.file_format='JPEG'; R.image_settings.quality=94
if mode=='still':
    os.makedirs(os.path.join(D,'st'),exist_ok=True)
    for s in [float(x) for x in args[3].split(',')]:
        S.frame_set(T(s)); R.filepath=os.path.join(D,'st',f'still_{s}.jpg'); bpy.ops.render.render(write_still=True)
def assemble(nfr,outname,mixname):
    V=bpy.data.scenes.new('assemble'); V.view_settings.view_transform='Standard'; V.view_settings.look='None'; V.render.fps=FPS; V.frame_start=1; V.frame_end=nfr
    V.render.resolution_x=1920; V.render.resolution_y=1080; V.render.resolution_percentage=100
    se=V.sequence_editor_create(); col=se.strips if hasattr(se,'strips') else se.sequences
    fr=sorted(f for f in os.listdir(os.path.join(D,'frB6')) if f.endswith('.jpg'))[:nfr]
    im=col.new_image('frames',os.path.join(D,'frB6',fr[0]),1,1)
    for f in fr[1:]: im.elements.append(f)
    col.new_sound('mix',os.path.join(D,mixname),2,1)
    o=V.render.image_settings
    try: o.media_type='VIDEO'
    except Exception: pass
    o.file_format='FFMPEG'; V.render.ffmpeg.format='MPEG4'; V.render.ffmpeg.codec='H264'; V.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    V.render.ffmpeg.audio_codec='AAC'; V.render.ffmpeg.audio_bitrate=256; V.render.ffmpeg.audio_mixrate=48000
    V.render.filepath=os.path.join(D,outname); V.render.use_sequencer=True
    bpy.ops.render.render(animation=True,scene=V.name)
if mode=='anim':
    a,b=int(args[3]),int(args[4]); S.frame_start=a; S.frame_end=b
    R.filepath=os.path.join(D,'frB6','f'); bpy.ops.render.render(animation=True)
if mode in ('anim','assemble'):
    assemble(NF,'102-block06.mp4','mixb6.wav')
