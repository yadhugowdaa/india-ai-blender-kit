# Block 14: port container of imported chips -> crane cable ride -> Dholera fab board (date rolls) -> clean room wafer (90 nm)
# Part A = port/Dholera/clean room (one camera). Part B = line-up table. Part M = wafer mask of part A for the portal.
# args: part mode samples [times... | start end]
import bpy, math, sys, os, json
from mathutils import Vector, Euler
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
PART=args[0] if args else 'A'; mode=args[1] if len(args)>1 else 'still'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene; FPS=30; S.render.fps=FPS
T=lambda s:1+round(s*FPS)
P=lambda n: os.path.join(D,n)
K=json.load(open(P('keys14.json')))
_imgs={}
def img(n,nc=False):
    if n in _imgs: return _imgs[n]
    i=bpy.data.images.load(P(n)); _imgs[n]=i
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def nd(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def flat(name,col,rough=0.6,metal=0.0):
    m,nt,bs=newmat(name); bs.inputs['Base Color'].default_value=col; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal; return m
def emis(name,col,stren):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e=nd(nt,'ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=stren
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
def texmat(name,f,rough=0.7,emit=0.0,scale=(1,1,1),box=False,alpha=False,bump=0.0,metal=0.0,ext='REPEAT'):
    m,nt,bs=newmat(name); L=nt.links; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
    tx=nd(nt,'ShaderNodeTexImage'); tx.image=img(f); tx.interpolation='Cubic'; tx.extension=ext
    tc=nd(nt,'ShaderNodeTexCoord'); mp=nd(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale
    if box: tx.projection='BOX'; tx.projection_blend=0.15; L.new(tc.outputs['Object'],mp.inputs[0])
    else: L.new(tc.outputs['UV'],mp.inputs[0])
    L.new(mp.outputs[0],tx.inputs[0]); L.new(tx.outputs['Color'],bs.inputs['Base Color'])
    if emit: L.new(tx.outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=emit
    if alpha: L.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
    if bump:
        bp=nd(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; L.new(tx.outputs['Color'],bp.inputs['Height']); L.new(bp.outputs[0],bs.inputs['Normal'])
    return m
def box(name,loc,size,mat=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def plane(name,loc,w,h,mat=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=(w,h,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def card(name,f,loc,w,rot=(0,0,0),rough=0.6,emit=0.0):
    i=img(f); h=w*i.size[1]/i.size[0]
    return plane(name,loc,w,h,texmat('m_'+name,f,rough,emit=emit,alpha=True,ext='CLIP'),rot)
def cyl(name,loc,r,depth,mat=None,rot=(0,0,0),verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,location=loc,rotation=rot,vertices=verts); o=bpy.context.object; o.name=name
    if mat: o.data.materials.append(mat)
    return o
def beam(name,a,b,r,mat):  # square strut from a to b
    a=Vector(a); b=Vector(b); v=b-a; o=box(name,(a+b)/2,(r,r,v.length),mat)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=v.to_track_quat('Z','Y'); return o
def keyv(sock,keys):
    for t,v in keys: sock.default_value=v; sock.keyframe_insert('default_value',frame=T(t))
R=S.render; R.engine='CYCLES'; R.resolution_x=1920; R.resolution_y=1080
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; wnt=W.node_tree; wbg=wnt.nodes['Background']
# ======================================================================================
if PART in ('A','M'):
    S.frame_start=T(K['A_start']); S.frame_end=T(K['A_end'])
    # ---- sky: two panoramas around the horizon, mixed by 'skymix'; strength keyed
    tc=nd(wnt,'ShaderNodeTexCoord'); sp=nd(wnt,'ShaderNodeSeparateXYZ'); wnt.links.new(tc.outputs['Generated'],sp.inputs[0])
    at=nd(wnt,'ShaderNodeMath',operation='ARCTAN2'); wnt.links.new(sp.outputs[1],at.inputs[0]); wnt.links.new(sp.outputs[0],at.inputs[1])
    u=nd(wnt,'ShaderNodeMath',operation='MULTIPLY_ADD'); u.inputs[1].default_value=2/(2*math.pi); u.inputs[2].default_value=0.5; wnt.links.new(at.outputs[0],u.inputs[0])
    v=nd(wnt,'ShaderNodeMath',operation='MULTIPLY_ADD'); v.inputs[1].default_value=2.2; v.inputs[2].default_value=0.12; wnt.links.new(sp.outputs[2],v.inputs[0])
    cmb=nd(wnt,'ShaderNodeCombineXYZ'); wnt.links.new(u.outputs[0],cmb.inputs[0]); wnt.links.new(v.outputs[0],cmb.inputs[1])
    s1=nd(wnt,'ShaderNodeTexImage'); s1.image=img('51.png'); s1.extension='EXTEND'; s2=nd(wnt,'ShaderNodeTexImage'); s2.image=img('52.png'); s2.extension='EXTEND'
    for s_ in (s1,s2): wnt.links.new(cmb.outputs[0],s_.inputs[0])
    mx=nd(wnt,'ShaderNodeMix',data_type='RGBA'); mx.name='skymix'; wnt.links.new(s1.outputs[0],mx.inputs[6]); wnt.links.new(s2.outputs[0],mx.inputs[7])
    wnt.links.new(mx.outputs[2],wbg.inputs[0])
    keyv(mx.inputs[0],K['skymix']); keyv(wbg.inputs[1],K['skystr'])
    bpy.ops.object.light_add(type='SUN'); sun=bpy.context.object; sun.data.angle=math.radians(2)
    for t,e,r,g,b,rx,rz in K['sun']:
        sun.data.energy=e; sun.data.color=(r,g,b); sun.rotation_euler=(math.radians(rx),0,math.radians(rz))
        sun.data.keyframe_insert('energy',frame=T(t)); sun.data.keyframe_insert('color',frame=T(t)); sun.keyframe_insert('rotation_euler',frame=T(t))
    # ---- port ground + earth ground (Dholera), earth feathered on its port side
    plane('port',(60,0,0),700,700,texmat('concrete','concrete.jpg',0.85,scale=(70,70,1)))
    em=texmat('earth','53.png',0.95,scale=(30,30,1)); nt=em.node_tree; bs=nt.nodes['Principled BSDF']; out=nt.nodes['Material Output']
    tc2=nd(nt,'ShaderNodeTexCoord'); sx=nd(nt,'ShaderNodeSeparateXYZ'); nt.links.new(tc2.outputs['UV'],sx.inputs[0])
    mr=nd(nt,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.0; mr.inputs['From Max'].default_value=0.12; nt.links.new(sx.outputs[0],mr.inputs['Value'])
    tr=nd(nt,'ShaderNodeBsdfTransparent'); ms=nd(nt,'ShaderNodeMixShader'); nt.links.new(mr.outputs[0],ms.inputs[0]); nt.links.new(tr.outputs[0],ms.inputs[1]); nt.links.new(bs.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],out.inputs[0])
    plane('earth',(330,0,0.02),420,420,em)
    # ---- container (long axis y, doors at -y end)
    CL,CW,CH=12.19,2.44,2.59; C0=Vector((0,0,0))
    cm=texmat('cont','49.png',0.75,box=True,scale=(0.2,0.2,0.2),bump=0.25,metal=0.3)
    th=0.04
    box('c_wL',(-CW/2,0,CH/2),(th,CL,CH),cm); box('c_wR',(CW/2,0,CH/2),(th,CL,CH),cm)
    box('c_roof',(0,0,CH-th/2),(CW,CL,th),cm); box('c_end',(0,CL/2,CH/2),(CW,th,CH),cm)
    box('c_floor',(0,0,0.08),(CW,CL,0.16),texmat('ply','61.png',0.8,box=True,scale=(0.5,0.5,0.5)))
    for sgn in (-1,1):   # doors swung open ~105 deg
        dr=box('c_door%d'%sgn,(0,0,0),(CW/2,0.05,CH),cm); dr.location=(sgn*(CW/2+0.0),-CL/2,CH/2)
        for v_ in dr.data.vertices: v_.co.x+= sgn*CW/4
        dr.rotation_euler=(0,0,math.radians(sgn*105))
    # stencil on the left long side (outside)
    st=card('stencil','t_imported.png',(-CW/2-th/2-0.006,-1.0,1.55),5.4,rot=(math.radians(90),0,math.radians(-90)),rough=0.8)
    # interior worklight
    bpy.ops.object.light_add(type='AREA',location=(0,-2.5,CH-0.15)); wl=bpy.context.object; wl.data.energy=420; wl.data.size=1.2; wl.data.color=(1.0,0.86,0.68)
    # crates + tray stacks
    crm=flat('crate',(0.32,0.24,0.15,1),0.8); traym=texmat('tray','48.png',0.45,scale=(1,1,1)); trays=flat('trayside',(0.02,0.02,0.022,1),0.5)
    def traystack(x,y,z,n,w=0.16,d=0.16,h=0.012):
        for i in range(n):
            box('trs',(x,y,z+h*(i+0.5)),(w,d,h),trays); plane('trt',(x,y,z+h*(i+1)+0.0006),w*0.995,d*0.995,traym)
    box('crate0',(0,-4.2,0.16+0.42),(1.0,0.8,0.84),crm)
    TZ=0.16+0.84
    for dx_,dy_,n in [(0,0,4),(-0.19,0.06,6),(0.2,-0.05,3),(-0.12,-0.22,5),(0.21,0.2,7),(0.02,0.2,2)]: traystack(dx_,-4.2+dy_,TZ,n)
    for j,(x,y) in enumerate([(-0.6,-1.5),(0.55,-1.2),(-0.55,0.6),(0.5,1.4),(-0.5,3.0),(0.5,3.6)]):
        box('crate%d'%(j+1),(x,y,0.16+0.45),(0.95,1.0,0.9),crm)
        for dx_ in (-0.25,0,0.25):
            for dy_ in (-0.3,0,0.3): traystack(x+dx_,y+dy_,0.16+0.9,4+(j+int(dx_*8))%5)
    # ---- port: stacks of containers + ship-to-shore crane
    cols=[(0.55,0.12,0.1,1),(0.12,0.28,0.5,1),(0.15,0.4,0.25,1),(0.6,0.45,0.12,1),(0.4,0.42,0.45,1)]
    k=0
    for gx in range(-5,7):
        for gy in range(1,5):
            if gx in (-1,0,1) and gy<3: continue
            hgt=1+(gx*7+gy*3)%3
            for lv in range(hgt):
                k+=1; c=cols[k%5]; m_=bpy.data.materials.get('cc%d'%(k%5)) or texmat('cc%d'%(k%5),'49.png',0.75,box=True,scale=(0.2,0.2,0.2),bump=0.2)
                if k<=5:
                    hs=nd(m_.node_tree,'ShaderNodeHueSaturation'); tx=[n for n in m_.node_tree.nodes if n.type=='TEX_IMAGE'][0]; bsd=m_.node_tree.nodes['Principled BSDF']
                    m_.node_tree.links.new(tx.outputs['Color'],hs.inputs['Color']); m_.node_tree.links.new(hs.outputs[0],bsd.inputs['Base Color'])
                    hs.inputs['Hue'].default_value=[0.5,0.0,0.33,0.62,0.5][k%5]; hs.inputs['Saturation'].default_value=[1.4,1.0,0.8,1.2,0.1][k%5]
                box('stk',(gx*3.2,gy*13.5-6+((gx*5)%3)*0.3,CH*(lv+0.5)),(CW,CL,CH),m_)
    stl=texmat('steel','50.png',0.6,box=True,scale=(0.6,0.6,0.6),metal=0.4)
    CRX=[-11,11]; BZ=38.0
    for x in CRX:
        for y in (-9,9): beam('leg',(x,y,0),(x,y,BZ),0.9,stl)
        beam('sill',(x,-9,BZ),(x,9,BZ),0.8,stl); beam('lowb',(x,-9,14),(x,9,14),0.6,stl)
    for y in (-1.2,1.2): beam('boom',(-40,y,BZ+1.5),(60,y,BZ+1.5),1.0,stl)
    beam('apex',(-11,0,BZ+1.5),(-11,0,BZ+14),0.7,stl); beam('stay1',(-11,0,BZ+14),(60,-1.2,BZ+2),0.25,stl); beam('stay2',(-11,0,BZ+14),(60,1.2,BZ+2),0.25,stl)
    box('trolley',(0,0,BZ),(4,3.4,1.6),stl); box('cabin',(3.5,0,BZ-2.2),(2.6,2.4,2.4),flat('cab',(0.85,0.85,0.82,1),0.5))
    cab=flat('cable',(0.05,0.05,0.05,1),0.4,0.8)
    SPZ=7.5
    for dx_ in (-1.2,1.2):
        for dy_ in (-0.9,0.9): beam('hoist',(dx_,dy_,BZ-0.8),(dx_*1.6,dy_*2.6,SPZ+0.4),0.035,cab)
    box('spreader',(0,0,SPZ),(CW*1.05,CL*0.8,0.5),stl)
    # long cable from boom tip to Dholera tower crane jib
    DX=260.0; JZ=46.0
    beam('zipline',(60,0,BZ+1.0),(DX-55,-4,JZ+0.4),0.06,cab)
    # ---- Dholera site
    BRD=Vector(K['board'])  # board centre
    # tower crane
    ml=flat('mast',(0.85,0.62,0.08,1),0.55,0.3)
    MX,MY=DX-30,8
    for dx_ in (-1,1):
        for dy_ in (-1,1): beam('mast',(MX+dx_,MY+dy_,0),(MX+dx_,MY+dy_,JZ),0.22,ml)
    for z in range(0,int(JZ),3):
        beam('br',(MX-1,MY-1,z),(MX+1,MY+1,z+3),0.1,ml); beam('br',(MX+1,MY-1,z),(MX-1,MY+1,z+3),0.1,ml)
    for dy_ in (-0.9,0.9): beam('jib',(MX-26,MY+dy_,JZ),(MX+22,MY+dy_,JZ),0.3,ml)
    beam('jibt',(MX-26,MY,JZ+1.6),(MX+22,MY,JZ+1.6),0.25,ml); box('cw',(MX+18,MY,JZ-1.2),(4,2.2,2.2),flat('cwm',(0.5,0.5,0.5,1),0.8))
    beam('hook',(MX-22,MY,JZ),(MX-22,MY,9),0.04,cab); box('hookb',(MX-22,MY,8.6),(0.6,0.4,0.8),ml)
    # fab shell: front wall with a real opening, walls, roof; right part is bare steel frame
    FY=6.0; FX0,FX1=DX-40,DX+70; FH=16.0
    fm=texmat('facade','54.png',0.85,box=True,scale=(0.055,0.055,0.055))
    WO=Vector(K['window'])   # opening centre
    fw=box('front',((FX0+DX+30)/2,FY,FH/2),(DX+30-FX0,0.4,FH),fm)
    bpy.ops.mesh.primitive_cube_add(size=1,location=WO); cut=bpy.context.object; cut.scale=(3.0,2.0,2.0); cut.hide_render=True; cut.hide_viewport=True
    b_=fw.modifiers.new('b','BOOLEAN'); b_.object=cut; b_.operation='DIFFERENCE'
    box('back',((FX0+DX+30)/2,FY+40,FH/2),(DX+30-FX0,0.4,FH),fm); box('sideL',(FX0,FY+20,FH/2),(0.4,40,FH),fm)
    box('roofF',((FX0+DX+30)/2,FY+20,FH),(DX+30-FX0,40.4,0.4),flat('roofm',(0.5,0.5,0.52,1),0.8))
    for x in range(int(DX+30),int(FX1),8):
        beam('col',(x,FY,0),(x,FY,FH),0.45,stl); beam('col',(x,FY+40,0),(x,FY+40,FH),0.45,stl)
        beam('rb',(x,FY,FH),(x,FY+40,FH),0.4,stl)
    beam('eave',(DX+30,FY,FH),(FX1-2,FY,FH),0.4,stl); beam('eave2',(DX+30,FY,FH*0.5),(FX1-2,FY,FH*0.5),0.3,stl)
    sc=flat('scaf',(0.55,0.56,0.58,1),0.4,0.8)
    for x in range(int(DX+6),int(DX+30),2):
        beam('sp',(x,FY-1.4,0),(x,FY-1.4,12),0.05,sc)
    for z in range(2,13,2): beam('sh',(DX+6,FY-1.4,z),(DX+30,FY-1.4,z),0.05,sc)
    # site board on two posts, date strips roll behind its windows
    L_=json.load(open(P('board_layout.json'))); BWm=5.0; BHm=BWm*L_['H']/L_['W']
    bm=texmat('board','board_holes.png',0.6,alpha=True,ext='CLIP')
    plane('board',BRD,BWm,BHm,bm,rot=(math.radians(90),0,0))
    box('boardback',(BRD.x,BRD.y+0.09,BRD.z),(BWm,0.03,BHm),flat('bb',(0.12,0.13,0.15,1),0.7))
    for sx_ in (-1,1): beam('post',(BRD.x+sx_*BWm*0.42,BRD.y+0.1,0),(BRD.x+sx_*BWm*0.42,BRD.y+0.1,BRD.z+BHm/2),0.12,flat('postm',(0.1,0.2,0.45,1),0.6))
    def px2w(px,py): return Vector((BRD.x-BWm/2+px/L_['W']*BWm, BRD.y, BRD.z+BHm/2-py/L_['H']*BHm))
    cellh=L_['wh']/L_['W']*BWm*300/L_['wh']*L_['wh']/300  # world height of one strip cell == window height
    cellh=L_['wh']/L_['W']*BWm
    strips={}
    for key,f,ncell,(cx,w) in [('word','wheel_word.png',2,L_['word']),('digit','wheel_digits.png',10,L_['digit'])]:
        ww_=w/L_['W']*BWm; c=px2w(cx,L_['cy'])
        o=plane('strip_'+key,(0,0,0),ww_,cellh*ncell,texmat('m_'+key,f,0.6,ext='CLIP'),rot=(math.radians(90),0,0))
        for v_ in o.data.vertices: v_.co.y-= cellh*ncell/2-cellh/2   # top cell centred at origin
        mm=o.data.materials[0]; nt_=mm.node_tree; bs_=nt_.nodes['Principled BSDF']; out_=nt_.nodes['Material Output']
        gp=nd(nt_,'ShaderNodeNewGeometry'); sz=nd(nt_,'ShaderNodeSeparateXYZ'); nt_.links.new(gp.outputs['Position'],sz.inputs[0])
        ad=nd(nt_,'ShaderNodeMath',operation='ABSOLUTE'); sb=nd(nt_,'ShaderNodeMath',operation='SUBTRACT'); sb.inputs[1].default_value=c.z; nt_.links.new(sz.outputs[2],sb.inputs[0]); nt_.links.new(sb.outputs[0],ad.inputs[0])
        lt=nd(nt_,'ShaderNodeMath',operation='LESS_THAN'); lt.inputs[1].default_value=cellh*0.52; nt_.links.new(ad.outputs[0],lt.inputs[0])
        trn=nd(nt_,'ShaderNodeBsdfTransparent'); mxs=nd(nt_,'ShaderNodeMixShader'); nt_.links.new(lt.outputs[0],mxs.inputs[0]); nt_.links.new(trn.outputs[0],mxs.inputs[1]); nt_.links.new(bs_.outputs[0],mxs.inputs[2]); nt_.links.new(mxs.outputs[0],out_.inputs[0])
        o.location=(c.x,BRD.y+0.045,c.z); strips[key]=(o,c)
    for key in ('word','digit'):
        o,c=strips[key]
        for t,cell in K['strip_'+key]: o.location=(c.x,BRD.y+0.045,c.z+cell*cellh); o.keyframe_insert('location',frame=T(t))
    # ---- clean room behind the opening (inward-facing box), amber light
    RX0,RX1,RY0,RY1,RZ=WO.x-9,WO.x+9,FY+0.25,FY+14,4.6
    wallm=texmat('crwall','56.png',0.4,box=True,scale=(0.35,0.35,0.35)); ceilm=texmat('crceil','57.png',0.5,emit=2.2,box=True,scale=(0.4,0.4,0.4)); floorm=texmat('crfloor','58.png',0.3,box=True,scale=(0.5,0.5,0.5),metal=0.3)
    box('crback',((RX0+RX1)/2,RY1,RZ/2),(RX1-RX0,0.1,RZ),wallm); box('crL',(RX0,(RY0+RY1)/2,RZ/2),(0.1,RY1-RY0,RZ),wallm); box('crR',(RX1,(RY0+RY1)/2,RZ/2),(0.1,RY1-RY0,RZ),wallm)
    box('crceil',((RX0+RX1)/2,(RY0+RY1)/2,RZ),(RX1-RX0,RY1-RY0,0.1),ceilm); box('crfloor',((RX0+RX1)/2,(RY0+RY1)/2,0.03),(RX1-RX0,RY1-RY0,0.06),floorm)
    crf=box('crfront',((RX0+RX1)/2,RY0+0.06,RZ/2),(RX1-RX0,0.1,RZ),wallm); b2=crf.modifiers.new('b','BOOLEAN'); b2.object=cut; b2.operation='DIFFERENCE'
    for x in (RX0+3,RX1-3):
        bpy.ops.object.light_add(type='AREA',location=(x,(RY0+RY1)/2,RZ-0.2)); l=bpy.context.object; l.data.energy=900; l.data.size=4; l.data.color=(1.0,0.78,0.35)
    # tools on the sides (simple machines)
    mach=flat('mach',(0.86,0.86,0.84,1),0.35,0.2)
    for x in (RX0+1.5,RX0+4.0,RX1-1.5,RX1-4.0): box('tool',(x,RY1-2.2,0.9),(1.6,2.2,1.8),mach)
    # wafer in a gloved hand + tag
    WF=Vector(K['wafer'])
    wtop=texmat('wafer','59.png',0.12,metal=0.55)
    wd=cyl('wafer',WF,0.15,0.0015,wtop,rot=(math.radians(90),0,0),verts=96)
    # map wafer UV planar: use object coords on the front cap
    nt=wtop.node_tree; tx=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; mp=[n for n in nt.nodes if n.type=='MAPPING'][0]; tcn=[n for n in nt.nodes if n.type=='TEX_COORD'][0]
    nt.links.new(tcn.outputs['Object'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1/0.302,1/0.302,1); mp.inputs['Location'].default_value=(0.5,0.5,0)
    for l_ in list(nt.links):
        if l_.to_node==mp and l_.from_node==tcn and l_.from_socket.name=='UV': nt.links.remove(l_)
    gl=card('glove','glove.png',(0,0,0),0.26,rot=(math.radians(90),0,0),rough=0.7)
    gl.location=(WF.x+K['glove_off'][0],WF.y-0.01,WF.z+K['glove_off'][1])
    card('tagw','tag_wafer.png',(WF.x+0.30,WF.y-0.02,WF.z-0.08),0.20,rot=(math.radians(90),0,0))
    bpy.ops.object.light_add(type='AREA',location=(WF.x-0.6,WF.y-1.2,WF.z+0.6)); l=bpy.context.object; l.data.energy=60; l.data.size=0.8; l.data.color=(1,0.85,0.55)
    l.rotation_euler=Vector((WF-l.location)).to_track_quat('-Z','Y').to_euler()
    if PART=='M':   # mask render: wafer white, everything else black
        blk=emis('blk',(0,0,0,1),0); wht=emis('wht',(1,1,1,1),1)
        for o in bpy.data.objects:
            if o.type=='MESH':
                o.data.materials.clear(); o.data.materials.append(wht if o.name=='wafer' else blk)
        wbg.inputs[1].default_value=0
        for o in [o for o in bpy.data.objects if o.type=='LIGHT']: o.hide_render=True
# ======================================================================================
if PART=='B':
    S.frame_start=T(K['B_start']); S.frame_end=T(K['B_end'])
    wbg.inputs[0].default_value=(0.02,0.018,0.016,1); wbg.inputs[1].default_value=1
    tz=0.75
    wm=texmat('walnut','61.png',0.8,scale=(7,3.1,1),bump=0.15)
    _nt=wm.node_tree; _tx=[n for n in _nt.nodes if n.type=='TEX_IMAGE'][0]; _bs=_nt.nodes['Principled BSDF']
    _hs=_nt.nodes.new('ShaderNodeHueSaturation'); _hs.inputs['Saturation'].default_value=0.62; _hs.inputs['Value'].default_value=0.5
    _nt.links.new(_tx.outputs['Color'],_hs.inputs['Color']); _nt.links.new(_hs.outputs[0],_bs.inputs['Base Color'])
    box('table',(0.3,0,tz-0.02),(3.2,1.4,0.04),wm)
    plane('floor',(0,0,0),20,20,flat('fl',(0.03,0.028,0.026,1),0.9))
    box('wall',(0,1.8,1.5),(20,0.1,3),flat('wl',(0.05,0.045,0.04,1),0.9))
    for nm,f,x,y,w,rz in K['items']:
        o=card(nm,f,(x,y,tz+0.0015),w,rot=(0,0,math.radians(rz)),rough=(0.7 if nm.startswith('ph_') else 0.4))
        if nm.startswith('ph_'):   # phone thickness shadow-catcher slab
            pass
    # India card slides in, tape slaps down
    ic=bpy.data.objects.get('tag_india')
    if ic:
        for t,x,y in K['india_slide']: ic.location=(x,y,tz+0.0025); ic.keyframe_insert('location',frame=T(t))
    tp=card('tape','tape_us.png',(0,0,0),0.16,rot=(0,0,0),rough=0.5)
    for t,x,y,z,rz,sc in K['tape']:
        tp.location=(x,y,tz+z); tp.rotation_euler=(0,0,math.radians(rz)); tp.scale=(sc,sc,sc)
        tp.keyframe_insert('location',frame=T(t)); tp.keyframe_insert('rotation_euler',frame=T(t)); tp.keyframe_insert('scale',frame=T(t))
    bpy.ops.object.light_add(type='AREA',location=(-1.0,0.6,1.45)); l=bpy.context.object; l.data.energy=170; l.data.size=1.2; l.data.color=(1,0.9,0.78)
    l.rotation_euler=(Vector((0.3,0,tz))-l.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.light_add(type='AREA',location=(1.2,0.8,1.4)); l=bpy.context.object; l.data.energy=35; l.data.size=1.5; l.data.color=(0.8,0.85,1)
    l.rotation_euler=(Vector((0.3,0,tz))-l.location).to_track_quat('-Z','Y').to_euler()
# ======================================================================================
# camera: keys are [t, x,y,z, tx,ty,tz, lens] (look-at) or [t, x,y,z, 'E', rx,ry,rz, lens]
bpy.ops.object.camera_add(); cam=bpy.context.object; S.camera=cam; cam.data.sensor_width=36; cam.data.clip_start=0.005; cam.data.clip_end=5000
prev=None
for k in K['cam_'+('A' if PART in ('A','M') else 'B')]:
    t,x,y,z=k[:4]
    if k[4]=='E': e=Euler((math.radians(k[5]),math.radians(k[6]),math.radians(k[7])),'XYZ'); lens=k[8]
    else:
        d=Vector((k[4],k[5],k[6]))-Vector((x,y,z)); e=d.to_track_quat('-Z','Y').to_euler('XYZ',prev) if prev else d.to_track_quat('-Z','Y').to_euler('XYZ'); lens=k[7]
    if prev: e.make_compatible(prev)
    prev=e.copy()
    cam.location=(x,y,z); cam.rotation_euler=e; cam.data.lens=lens
    cam.keyframe_insert('location',frame=T(t)); cam.keyframe_insert('rotation_euler',frame=T(t)); cam.data.keyframe_insert('lens',frame=T(t))
if 'dof_'+PART in K:
    cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=K['dof_'+PART][0]
    for t,dist in K['dof_'+PART][1]: cam.data.dof.focus_distance=dist; cam.data.dof.keyframe_insert('focus_distance',frame=T(t))
# ---- render settings
S.cycles.samples=int(args[2]) if len(args)>2 else 16; S.cycles.use_denoising=(PART!='M'); S.cycles.max_bounces=4
R.use_motion_blur=(PART!='M'); R.motion_blur_shutter=0.25
if PART=='M': S.cycles.samples=1; S.view_settings.view_transform='Standard'; S.view_settings.look='None'
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX','CUDA'):
        try: pr.compute_device_type=dt; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'; S.cycles.denoiser='OPTIX' if dt=='OPTIX' else 'OPENIMAGEDENOISE'; break
        except Exception: pass
R.resolution_percentage=int(os.environ.get('PCT','100'))
R.image_settings.file_format='JPEG'; R.image_settings.quality=93
OUTD=os.environ.get('OUTD','fr'+PART)
if mode=='still':
    os.makedirs(P('st'),exist_ok=True)
    for t in [float(x) for x in args[3:]]:
        S.frame_set(T(t)); R.filepath=P(f'st/{PART}{t:05.2f}.jpg'); bpy.ops.render.render(write_still=True)
elif mode=='anim':
    S.frame_start=int(args[3]); S.frame_end=int(args[4]); R.filepath=P(OUTD+'/f'); bpy.ops.render.render(animation=True)
