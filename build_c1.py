import bpy, os, math, aud, numpy as np
H=os.path.expanduser('~')
ROOT=os.path.join(H,'OneDrive','Desktop','Sokratesgonemad')
S=os.path.join(ROOT,'S005 buddha boy')
IMG=os.path.join(S,'assets','images')
LEAF=os.path.join(S,'assets','leaves')
AUD=os.path.join(S,'audio')
SFX=os.path.join(ROOT,'sfx-library')
FONT=os.path.join(ROOT,'S001 brain vs AI','fonts','Anton-Regular.ttf')
FPS=30
RENDER=globals().get('RENDER',False)
def F(t): return int(round(t*FPS))+1
END=F(10.45)

# ---------- reset ----------
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
for coll_ in (bpy.data.meshes,bpy.data.materials,bpy.data.curves,bpy.data.cameras,bpy.data.lights,bpy.data.images,bpy.data.actions):
    for b in list(coll_): coll_.remove(b)
if sc.sequence_editor: sc.sequence_editor_clear()
sc.name='S005'
for eng in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE'):
    try: sc.render.engine=eng; break
    except Exception: pass
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=100
sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=END
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.film_transparent=False
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
try: sc.eevee.taa_render_samples=16
except Exception: pass

# ---------- camera: sees height == depth ----------
cd=bpy.data.cameras.new('Cam'); cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=36
cd.clip_start=0.05; cd.clip_end=200
cam=bpy.data.objects.new('Cam',cd); sc.collection.objects.link(cam); sc.camera=cam
cam.location=(0,0,0); cam.rotation_euler=(0,0,0)
cd.dof.use_dof=True; cd.dof.focus_distance=1.85; cd.dof.aperture_fstop=64

# ---------- helpers ----------
def ease(obj, path, pts, interp='BEZIER', idx=-1):
    for fr,v in pts:
        if idx>=0: getattr(obj,path)[idx]=v
        else: setattr(obj,path,v)
        obj.keyframe_insert(path,frame=fr,index=idx)
    ad=getattr(obj,'animation_data',None)
    if ad and ad.action:
        for fc in iter_fcurves(ad.action):
            if fc.data_path==path:
                for k in fc.keyframe_points:
                    k.interpolation=interp
                    if interp=='BEZIER': k.easing='AUTO'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def iter_fcurves(act):
    try:
        return list(act.fcurves)
    except Exception:
        out=[]
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out+=list(cb.fcurves)
        return out
def setinterp(obj, interp, path=None):
    ad=obj.animation_data
    if not(ad and ad.action): return
    for fc in iter_fcurves(ad.action):
        if path and fc.data_path!=path: continue
        for k in fc.keyframe_points: k.interpolation=interp

def vis(obj, on, off):
    obj.hide_render=True; obj.keyframe_insert('hide_render',frame=1)
    obj.hide_render=False; obj.keyframe_insert('hide_render',frame=on)
    if off: obj.hide_render=True; obj.keyframe_insert('hide_render',frame=off)
    setinterp(obj,'CONSTANT','hide_render')
    obj.hide_viewport=False

def mat_img(name, path, feather_top=0.0, feather_all=0.0, add=False, color=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    try: m.surface_render_method='BLENDED'
    except Exception:
        try: m.blend_method='BLEND'
        except Exception: pass
    nt=m.node_tree; N=nt.nodes; Lk=nt.links
    for n in list(N): N.remove(n)
    out=N.new('ShaderNodeOutputMaterial')
    em=N.new('ShaderNodeEmission'); tr=N.new('ShaderNodeBsdfTransparent')
    op=N.new('ShaderNodeValue'); op.name='OP'; op.outputs[0].default_value=1.0
    alpha_sock=None
    if path:
        im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(path,check_existing=True)
        im.extension='CLIP'; im.interpolation='Cubic'
        Lk.new(im.outputs['Color'],em.inputs['Color']); alpha_sock=im.outputs['Alpha']
    else:
        em.inputs['Color'].default_value=color or (1,1,1,1)
    mul=N.new('ShaderNodeMath'); mul.operation='MULTIPLY'
    Lk.new(op.outputs[0],mul.inputs[0])
    if alpha_sock: Lk.new(alpha_sock,mul.inputs[1])
    else: mul.inputs[1].default_value=1.0
    fac=mul.outputs[0]
    if feather_top>0 or feather_all>0:
        tc=N.new('ShaderNodeTexCoord'); sep=N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['UV'],sep.inputs[0])
        def ramp(sock, a, b):
            mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=a; mr.inputs['From Max'].default_value=b
            mr.clamp=True; Lk.new(sock,mr.inputs['Value']); return mr.outputs[0]
        if feather_top>0:
            r=ramp(sep.outputs['Y'],1.0,1.0-feather_top)
            m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; Lk.new(fac,m2.inputs[0]); Lk.new(r,m2.inputs[1]); fac=m2.outputs[0]
        if feather_all>0:
            # radial soft spot
            sub=N.new('ShaderNodeVectorMath'); sub.operation='DISTANCE'; Lk.new(tc.outputs['UV'],sub.inputs[0]); sub.inputs[1].default_value=(0.5,0.5,0)
            r=ramp(sub.outputs['Value'],0.5,0.5-feather_all)
            m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; Lk.new(fac,m2.inputs[0]); Lk.new(r,m2.inputs[1]); fac=m2.outputs[0]
    if add:
        em2=N.new('ShaderNodeMixRGB');
        sh=N.new('ShaderNodeAddShader')
        mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; Lk.new(fac,mm.inputs[0]); mm.inputs[1].default_value=1.0
        Lk.new(mm.outputs[0],em.inputs['Strength'])
        Lk.new(tr.outputs[0],sh.inputs[0]); Lk.new(em.outputs[0],sh.inputs[1]); Lk.new(sh.outputs[0],out.inputs['Surface'])
    else:
        mix=N.new('ShaderNodeMixShader'); Lk.new(fac,mix.inputs[0]); Lk.new(tr.outputs[0],mix.inputs[1]); Lk.new(em.outputs[0],mix.inputs[2])
        Lk.new(mix.outputs[0],out.inputs['Surface'])
    return m

def plane(name, w, h, mat, loc=(0,0,-10), parent=None, rot=0):
    me=bpy.data.meshes.new(name)
    me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    uv=me.uv_layers.new();
    for i,(u,v) in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=(u,v)
    me.materials.append(mat)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if parent: o.parent=parent
    o.location=loc; o.rotation_euler=(0,0,math.radians(rot))
    return o

def img(name, file, depth, hfrac=1.08, x=0, y=0, folder=IMG, **kw):
    p=os.path.join(folder,file); im=bpy.data.images.load(p,check_existing=True)
    ar=im.size[0]/im.size[1]; h=depth*hfrac; w=h*ar
    return plane(name,w,h,mat_img('M_'+name,p,**kw),(x,y,-depth))

def mix_dim(obj,k):
    nt=obj.active_material.node_tree; em=[n for n in nt.nodes if n.type=='EMISSION'][0]
    em.inputs['Strength'].default_value=k
def opkeys(obj, pts, interp='BEZIER'):
    n=obj.active_material.node_tree.nodes['OP']
    for fr,v in pts:
        n.outputs[0].default_value=v; n.outputs[0].keyframe_insert('default_value',frame=fr)
    a=obj.active_material.node_tree.animation_data
    for fc in iter_fcurves(a.action):
        for k in fc.keyframe_points: k.interpolation=interp

font=bpy.data.fonts.load(FONT,check_existing=True)
WHITE=(1,1,1,1); GOLD=(1.0,0.70,0.08,1); INK=(0.015,0.012,0.01,1); RED=(0.85,0.06,0.04,1)
def solid(name,col): return mat_img(name,None,color=col)
def txt(name, body, size, col, depth=2.0, x=0, y=0, shear=0.18):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.font=font; cu.size=size; cu.shear=shear
    cu.align_x='CENTER'; cu.align_y='CENTER'
    o=bpy.data.objects.new(name,cu); sc.collection.objects.link(o)
    o.data.materials.append(solid('M_'+name,col))
    o.location=(x,y,-depth); return o
def width_of(o):
    bpy.context.view_layer.update(); return o.dimensions.x

def tape_line(prefix, words, size, y, on_frames, off, depth=2.0, cols=None, tape=True, rot=-2.0, pop=True):
    """words appear one by one on a black tape strip (Nokia style)"""
    cols=cols or [WHITE]*len(words)
    objs=[txt(f'{prefix}_{i}',wd,size,cols[i],depth) for i,wd in enumerate(words)]
    gap=size*0.28; ws=[width_of(o) for o in objs]; tot=sum(ws)+gap*(len(ws)-1)
    root=bpy.data.objects.new(prefix+'_root',None); sc.collection.objects.link(root)
    root.location=(0,y,-depth); root.rotation_euler=(0,0,math.radians(rot))
    cx=-tot/2
    for o,wd in zip(objs,ws):
        o.parent=root; o.location=(cx+wd/2,0,0.002); cx+=wd+gap
    if tape:
        tp=plane(prefix+'_tape',tot+size*0.7,size*1.25,solid('M_'+prefix+'_tape',(0,0,0,1)),(0,0,0),parent=root)
        opkeys(tp,[(1,0.88)])
        tp.scale=(0,1,1); ease(tp,'scale',[(on_frames[0]-3,(0.0,1,1)),(on_frames[0]+2,(1.0,1,1))])
        vis(tp,on_frames[0]-3,off)
    for o,fr in zip(objs,on_frames):
        vis(o,fr,off)
        if pop: ease(o,'scale',[(fr,(1.35,1.35,1)),(fr+3,(0.96,0.96,1)),(fr+5,(1,1,1))])
    return root,objs

def flash(fr, col=(1,1,1,1), n=2):
    f=plane(f'flash{fr}',3,4,solid(f'M_flash{fr}',col),(0,0,-1.0))
    opkeys(f,[(fr,1.0),(fr+n,1.0),(fr+n+2,0.0)])
    vis(f,fr,fr+n+3)

# =================== SHOT A  0 - 3.52s ===================
A0,A1=1,F(3.52)
mist=img('A_mist','02-jungle-mist.png',14,1.12)
hero=img('A_hero','03-boy-fig-tree-hero.png',10,1.16,feather_top=0.22)
pil=img('A_pilgrims','04-pilgrims-kneeling-cutout.png',5,0.46)
mix_dim(pil,0.62)
for o in (mist,hero,pil): vis(o,A0,A1)
ease(mist,'location',[(1,(0,0.9,-14)),(A1,(0,1.6,-14))],'LINEAR')
ease(hero,'location',[(1,(0,-6.2,-10)),(F(1.5),(0,-0.25,-10)),(A1,(0,0.1,-10))])
ease(hero,'scale',[(1,(1,1,1)),(A1,(1.07,1.07,1))],'LINEAR')
ease(pil,'location',[(F(0.7),(0,-4.0,-5)),(F(1.8),(0.05,-1.95,-5)),(A1,(-0.08,-1.9,-5))])
ease(pil,'scale',[(F(0.7),(1,1,1)),(A1,(1.05,1.05,1))],'LINEAR')
haze=img('A_haze','02-jungle-mist.png',3,1.15)
opkeys(haze,[(1,0.85),(F(0.6),0.55),(F(1.8),0.0)]); vis(haze,1,F(1.9))
tape_line('T_buddha',['THE','NEXT','BUDDHA'],0.17,0.55,[F(2.24),F(2.40),F(2.72)],A1,cols=[WHITE,WHITE,GOLD])
flash(A1-1)

# =================== SHOT B  3.52 - 5.84s ===================
B0,B1=A1,F(5.84)
crt=img('B_court','05-arrest-courtyard-v1.png',10,1.08)
vis(crt,B0,F(4.22))
ease(crt,'scale',[(B0,(1.38,1.38,1)),(B0+10,(1.12,1.12,1)),(F(4.22),(1.08,1.08,1))])
ease(crt,'location',[(B0,(0,-0.8,-10)),(F(4.22),(0,-0.3,-10))])
cls=img('B_close','33-arrest-closeup.png',10,1.08)
vis(cls,F(4.22),B1+2)
ease(cls,'scale',[(F(4.22),(1.0,1.0,1)),(B1,(1.12,1.12,1))],'LINEAR')
ease(cls,'location',[(F(4.22),(0.15,0.2,-10)),(B1,(0.1,0.35,-10))],'LINEAR')
# police light wash: red left / blue right, alternating
for side,col,ph in ((-1,(1,0.05,0.05,1),0),(1,(0.1,0.25,1,1),1)):
    L=plane(f'B_light{side}',2.2,3.0,mat_img(f'M_light{side}',None,color=col,feather_all=0.5,add=True),(side*0.55,0.25,-3))
    pts=[]; fr=B0
    k=0
    while fr<=B1:
        pts.append((fr,0.55 if (k+ph)%2==0 else 0.05)); fr+=5; k+=1
    opkeys(L,pts,'LINEAR'); vis(L,B0,B1+1)
# ARRESTED stamp
st=bpy.data.objects.new('B_stamp',None); sc.collection.objects.link(st); st.location=(0,-0.45,-2); st.rotation_euler=(0,0,math.radians(-9))
stt=txt('B_stamp_t','ARRESTED',0.27,(1,0.07,0.04,1),2,shear=0.0); stt.parent=st; stt.location=(0,0,0.003)
sw=width_of(stt)
for i,(ww,hh,yy) in enumerate([(sw+0.14,0.03,0.22),(sw+0.14,0.03,-0.22)]):
    b=plane(f'B_stamp_b{i}',ww,hh,solid(f'M_sb{i}',RED),(0,yy,0),parent=st); vis(b,F(4.64),B1+1)
vis(stt,F(4.64),B1+1)
ease(st,'scale',[(F(4.64),(2.4,2.4,1)),(F(4.64)+3,(0.95,0.95,1)),(F(4.64)+5,(1,1,1))])

# =================== SHOT C  5.84 - 7.1s : year card ===================
C1=F(7.12)
gp=img('C_paper','06-graph-paper.png',1.9,1.12)
gp.location=(0,-2.3,-1.9)
ease(gp,'location',[(B1-8,(0,-2.3,-1.9)),(B1,(0,0,-1.9)),(C1-7,(0,0.04,-1.9)),(C1+2,(0,2.4,-1.9))])
ease(gp,'rotation_euler',[(B1-8,(0,0,math.radians(4))),(B1,(0,0,math.radians(-1))),(C1+2,(0,0,math.radians(-6)))])
vis(gp,B1-8,C1+3)
yr=txt('C_2005','2005',0.42,INK,1.2,shear=0.12)
vis(yr,F(6.04),C1)
ease(yr,'location',[(F(6.04),(0,-0.05,-1.2)),(F(6.04)+9,(0,0.0,-1.85)),(C1-8,(0,0.02,-1.85)),(C1,(0,0.5,-1.85))])
ease(yr,'scale',[(F(6.04),(0.62,0.62,1)),(F(6.04)+9,(1,1,1)),(C1-8,(1.03,1.03,1)),(C1,(0.9,0.9,1))])
# DOF: blur only while the year rises in
ease(cd.dof,'aperture_fstop',[(1,64),(B1+1,64),(B1+2,0.9),(F(6.04)+9,0.9),(F(6.04)+12,64)],'LINEAR')
und=plane('C_underline',0.62,0.018,solid('M_und',RED),(0,-0.17,-1.849))
vis(und,F(6.6),C1); und.scale=(0,1,1)
ease(und,'scale',[(F(6.6),(0,1,1)),(F(6.6)+7,(1,1,1))]); ease(und,'location',[(C1-8,(0,-0.17,-1.849)),(C1,(0,0.33,-1.849))])

# =================== SHOT D  7.1 - 9.52s : jungle fly-in + map ===================
D0,D1=C1-2,F(9.5)
jg=img('D_jungle','07-jungle-path.png',10,1.08)
vis(jg,D0,D1+8)
ease(jg,'scale',[(D0,(1.0,1.0,1)),(D1+8,(1.42,1.42,1))],'LINEAR')
ease(jg,'location',[(D0,(0,0.2,-10)),(D1+8,(0,-0.6,-10))],'LINEAR')
import random; random.seed(5)
leafs=[('leaf1.png',-1,0.3,D0),('leaf4.png',1,-0.2,D0+10),('leaf2.png',-1,-0.5,D0+22),('leaf5.png',1,0.6,D0+30),('leaf3.png',1,0.1,D0+44)]
for i,(fn,side,yy,f0) in enumerate(leafs):
    p=os.path.join(LEAF,fn); im=bpy.data.images.load(p); ar=im.size[0]/im.size[1]
    o=plane(f'D_leaf{i}',1.6*ar,1.6,mat_img(f'M_leaf{i}',p),(side*0.9,yy,-9))
    ease(o,'location',[(f0,(side*0.5,yy,-9)),(f0+26,(side*1.9,yy*1.6,-1.3))],'LINEAR')
    ease(o,'rotation_euler',[(f0,(0,0,math.radians(side*20))),(f0+26,(0,0,math.radians(side*55)))],'LINEAR')
    vis(o,f0,f0+27)
mp=img('D_map','09-map-card-cutout.png',3.2,0.3)
mp.location=(0,-0.15,-3.2); mp.rotation_euler=(0,0,math.radians(-5))
vis(mp,F(8.30),D1+8)
ease(mp,'scale',[(F(8.30),(0.1,0.1,1)),(F(8.30)+5,(1.08,1.08,1)),(F(8.30)+8,(1,1,1)),(D1+8,(1.06,1.06,1))])
# red pin on southern Nepal (map local coords: card is ~2.3 x 1.54)
pin=plane('D_pin',0.085,0.085,mat_img('M_pin',None,color=RED,feather_all=0.12),(0.07,-0.22,0.01)); pin.parent=mp
ring=plane('D_ring',0.085,0.085,mat_img('M_ring',None,color=RED,feather_all=0.06,add=True),(0.07,-0.22,0.008)); ring.parent=mp
vis(pin,F(8.56),D1+8); vis(ring,F(8.56),D1+8)
ease(pin,'scale',[(F(8.56),(3,3,1)),(F(8.56)+4,(1,1,1))])
ease(ring,'scale',[(F(8.56),(1,1,1)),(F(8.56)+18,(5,5,1))],'LINEAR'); opkeys(ring,[(F(8.56),0.9),(F(8.56)+18,0.0)],'LINEAR')
tape_line('T_nepal',['SOUTHERN','NEPAL'],0.16,0.62,[F(8.32),F(8.56)],D1+8,cols=[WHITE,GOLD])
# big leaf wipe past the lens
p=os.path.join(LEAF,'leaf3.png'); im=bpy.data.images.load(p,check_existing=True); ar=im.size[0]/im.size[1]
wl=plane('D_wipe_leaf',2.6*ar,2.6,mat_img('M_wipe',p),(1.6,0,-1.1))
ease(wl,'location',[(D1-6,(1.9,-0.2,-1.1)),(D1+2,(0.0,0.0,-1.0)),(D1+10,(-2.0,0.25,-1.0))],'LINEAR')
ease(wl,'rotation_euler',[(D1-6,(0,0,math.radians(30))),(D1+10,(0,0,math.radians(-10)))],'LINEAR')
vis(wl,D1-6,D1+11)

# =================== SHOT E  9.52 - : boy walking + age tag ===================
E0=D1+2
wk=img('E_walk','10-boy-walking.png',10,1.1)
vis(wk,E0,None)
ease(wk,'location',[(E0,(0.35,0,-10)),(END,(0.0,0.05,-10))],'LINEAR')
ease(wk,'scale',[(E0,(1.12,1.12,1)),(END,(1.05,1.05,1))],'LINEAR')
tape_line('T_age',['15','YEARS','OLD'],0.16,0.55,[F(9.68),F(9.85),F(10.0)],None,cols=[GOLD,WHITE,WHITE])

# =================== AUDIO ===================
se=sc.sequence_editor_create()
coll=se.strips if hasattr(se,'strips') else se.sequences
def snd(name,path,frame,vol,ch):
    s=coll.new_sound(name,path,ch,frame); s.volume=vol; return s
v=snd('voice',os.path.join(AUD,'voice-take1.mp3'),1,1.0,1)
MOFF=3.8
mpath=os.path.join(AUD,'music-mystic-bowl-drum-90bpm-52s.mp3')
mu=snd('music',mpath,1-int(MOFF*FPS),1.0,2)
# level-ride the music so the bed sits ~12 dB under the voice (never silent, never on top)
d=aud.Sound(mpath).data(); d=d.mean(1) if d.ndim>1 else d
sr=48000 if abs(len(d)/48000-52)<1 else 44100
for t in np.arange(0,48.5,0.5):
    seg=d[int((t+MOFF-0.5)*sr):int((t+MOFF+0.5)*sr)]
    r=20*np.log10(np.sqrt((seg**2).mean())+1e-9) if len(seg) else -40
    g=float(np.clip(10**((-31.0-r)/20),0.12,1.6))
    mu.volume=g; mu.keyframe_insert('volume',frame=F(t))
SFXN=[0]
for name,fn,t,vol in [('sfx_stamp','stamp-slam-heavy-1s.mp3',4.62,2.0),
                      ('sfx_paper','paper-slide-desk-soft-1s.mp3',5.55,4.0),
                      ('sfx_paper2','paper-slide-desk-soft-1s.mp3',6.95,3.0),
                      ('sfx_leaves','leaves-rustle-pass-lens-1s.mp3',9.22,0.35),
                      ('sfx_tag','tag-pop-soft-2s.mp3',9.66,0.18)]:
    snd(name,os.path.join(SFX,fn),F(t),vol,3+SFXN[0]); SFXN[0]+=1

# =================== OUTPUT ===================
try: sc.render.image_settings.media_type='VIDEO'
except Exception: pass
sc.render.image_settings.file_format='FFMPEG'
sc.render.ffmpeg.format='MPEG4'; sc.render.ffmpeg.codec='H264'
sc.render.ffmpeg.constant_rate_factor='HIGH'; sc.render.ffmpeg.ffmpeg_preset='GOOD'
sc.render.ffmpeg.audio_codec='AAC'; sc.render.ffmpeg.audio_bitrate=256; sc.render.ffmpeg.audio_mixrate=48000
os.makedirs(os.path.join(S,'renders'),exist_ok=True)
sc.render.filepath=os.path.join(S,'renders','S005-chunk1-v1.mp4')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S,'S005_part1.blend'))
if RENDER:
    import subprocess
    subprocess.Popen([bpy.app.binary_path,'-b',os.path.join(S,'S005_part1.blend'),'-a'],stdout=open(os.path.join(S,'render.log'),'w'),stderr=subprocess.STDOUT)
result={'end':END,'objs':len(bpy.data.objects)}
