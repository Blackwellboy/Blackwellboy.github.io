import bpy, sys, math, random, os
from mathutils import Vector
argv=sys.argv[1:]
FR=[float(x) for x in argv[0].split(',')]; W=int(argv[1]); SPP=int(argv[2]); OUT=argv[3]; THREADS=int(argv[4]) if len(argv)>4 else 4
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; D=bpy.data; here=os.path.dirname(os.path.abspath(__file__))+'/'
# ---------- materials
def mat(name,col,rough=.4,metal=0.,emit=None,es=1.,coat=0.,spec=.5,aniso=0.):
    m=D.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08; b.inputs['Anisotropic'].default_value=aniso
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
def img(m,file,sock,noncolor=False,ramp=None):
    nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexImage'); n.image=D.images.load(here+file); n.interpolation='Cubic'
    if noncolor: n.image.colorspace_settings.name='Non-Color'
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'],n.inputs['Vector'])
    nt.links.new(n.outputs['Color'],nt.nodes['Principled BSDF'].inputs[sock]); return n
def brushed(m,scale=(2,160,2),amt=.12):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; n.inputs['Detail'].default_value=4
    r=nt.nodes.new('ShaderNodeMapRange'); base=b.inputs['Roughness'].default_value; r.inputs['To Min'].default_value=max(.05,base-amt); r.inputs['To Max'].default_value=base+amt
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs[0]); nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Roughness'])
    return m
M={}
M['black']=mat('black',(.018,.019,.022),.42,.6)
M['frame']=brushed(mat('frame',(.10,.105,.115),.38,.9))
M['nickel']=brushed(mat('nickel',(.62,.63,.65),.26,1.),amt=.09)
M['copper']=brushed(mat('copper',(.86,.42,.24),.24,1.),amt=.08)
M['gold']=mat('gold',(.88,.62,.25),.25,1.)
M['tin']=mat('tin',(.70,.71,.73),.3,1.)
M['ind']=mat('ind',(.085,.088,.095),.55,.3)
M['chip']=mat('chip',(.014,.015,.017),.35)
M['mlcc']=mat('mlcc',(.36,.25,.17),.45)
M['tanta']=mat('tanta',(.045,.04,.035),.4)
M['sub']=mat('sub',(.012,.05,.042),.28,coat=.4)
M['inter']=mat('inter',(.05,.055,.075),.09,.85)
M['silicon']=mat('silicon',(.10,.11,.13),.16,.7)
M['hbmlayer']=mat('hl',(.055,.058,.066),.25,.4)
M['hbmbond']=mat('hb',(.55,.40,.20),.35,.9)
M['steel']=mat('steel',(.5,.51,.53),.25,1.)
M['rubber']=mat('rubber',(.01,.01,.011),.5)
M['tray']=brushed(mat('tray',(.075,.08,.09),.36,.9),scale=(.6,40,1),amt=.1)
M['floor']=mat('floor',(.02,.021,.025),.22,.2)
M['rack']=mat('rack',(.02,.021,.024),.4,.5)
M['blue']=mat('blue',(0,0,0),emit=(.18,.45,1.),es=9)
M['amber']=mat('amber',(0,0,0),emit=(1.,.42,.06),es=9)
M['white']=mat('white',(0,0,0),emit=(.75,.88,1.),es=5)
M['pcb']=mat('pcb',(.02,.03,.03),.3,coat=.35); img(M['pcb'],'pcb.png','Base Color'); img(M['pcb'],'pcb_r.png','Roughness',True); img(M['pcb'],'pcb_m.png','Metallic',True)
M['die']=mat('die',(.1,.1,.1),.17,.75,coat=.9); img(M['die'],'die.png','Base Color'); M['die'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.55; M['die'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.24
b=M['die'].node_tree.nodes['Principled BSDF']; b.inputs['Thin Film Thickness'].default_value=430; b.inputs['Thin Film IOR'].default_value=1.7
M['hbmtop']=mat('ht',(.1,.1,.1),.2,.35,coat=.5); img(M['hbmtop'],'hbm.png','Base Color')
# ---------- geometry helpers
hero=D.collections.new('hero'); sc.collection.children.link(hero)
world=D.collections.new('world'); sc.collection.children.link(world)
cache={}
def cube_mesh(sx,sy,sz,bev,seg=2,m=None,top=None):
    k=(round(sx,4),round(sy,4),round(sz,4),bev,seg,m,top)
    if k in cache: return cache[k]
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
    me=D.meshes.new('c'); uv=bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        f.smooth=False
        if top and f.normal.z>.99: f.material_index=1
        for l in f.loops: l[uv].uv=(l.vert.co.x/sx+.5,l.vert.co.y/sy+.5)
    bm.to_mesh(me); bm.free(); me.materials.append(M[m]); 
    if top: me.materials.append(M[top])
    cache[k]=me; return me
def cyl_mesh(r,h,m,v=32,bev=.0,r2=None):
    k=('y',r,h,m,v,bev,r2)
    if k in cache: return cache[k]
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-5],offset=bev,segments=2,profile=.5,affect='EDGES')
    for f in bm.faces: f.smooth=abs(f.normal.z)<.5
    me=D.meshes.new('y'); bm.to_mesh(me); bm.free(); me.materials.append(M[m]); cache[k]=me; return me
def put(me,x,y,z,layer=None,rot=0,col=None):
    o=D.objects.new('o',me); (col or hero).objects.link(o); o.location=(x,y,z); o.rotation_euler[2]=rot
    if layer: o.parent=L[layer]
    return o
def box(x,y,z0,sx,sy,sz,m,layer=None,bev=.02,top=None,seg=2,col=None): return put(cube_mesh(sx,sy,sz,bev,seg,m,top),x,y,z0+sz/2,layer,col=col)
def cyl(x,y,z0,r,h,m,layer=None,bev=0,v=32,r2=None,col=None): return put(cyl_mesh(r,h,m,v,bev,r2),x,y,z0+h/2,layer,col=col)
L={}
names=['base','pcb','sub','die','ring','fins','cover','screw']+[f'hbm{i}' for i in range(8)]
for n in names:
    e=D.objects.new('L_'+n,None); hero.objects.link(e); L[n]=e
# base frame
box(0,0,0,10.3,7.3,.22,'frame','base',.06,seg=3)
for sx in(-1,1):
    for sy in(-1,1): cyl(sx*4.75,sy*3.25,.2,.2,.16,'steel','base',.02)
    box(sx*3.6,0,-.22,1.2,5.2,.24,'black','base',.03)
# board
box(0,0,.36,10,7,.13,'black','pcb',.012,top='pcb')
z=.49
def smd(x,y,s=.09,rot=0,m='mlcc'):
    o=box(x,y,z,s*1.0,s*.9,s*.75,m,'pcb',.008,seg=1); o.rotation_euler[2]=rot
    dx,dy=math.cos(rot)*s*.68,math.sin(rot)*s*.68
    for q in(-1,1):
        e=box(x+q*dx,y+q*dy,z,s*.36,s*.94,s*.79,'tin','pcb',.008,seg=1); e.rotation_euler[2]=rot
for sx in(-1,1):
    for i in range(9):
        y=-2.72+i*.68
        box(sx*4.28,y,z,.60,.56,.46,'ind','pcb',.045,seg=3)
        box(sx*4.28,y,z+.0,.70,.30,.06,'tin','pcb',.01,seg=1)
        box(sx*3.62,y,z,.36,.44,.075,'chip','pcb',.012)
        for q in range(4): box(sx*3.40,y-.15+q*.1,z,.06,.05,.03,'tin','pcb',.004,seg=1)
        for q in range(3): smd(sx*3.22,y-.18+q*.18,.085)
    for i in range(12): cyl(sx*4.80,-2.75+i*.5,z,.115,.24,'tin','pcb',.018,24); cyl(sx*4.80,-2.75+i*.5,z,.13,.04,'black','pcb',0,24)
for sy in(-1,1):
    for i in range(11):
        x=-2.75+i*.55; box(x,sy*3.08,z,.38,.30,.17,'tanta','pcb',.02); box(x,sy*3.08,z,.44,.18,.05,'tin','pcb',.006,seg=1)
    for i in range(34): smd(-2.9+i*.175,sy*2.72,.08,math.pi/2)
    for i in range(5): box(-2.2+i*1.1,sy*3.33,z,.7,.1,.03,'gold','pcb',.004,seg=1)
for sx in(-1,1): box(sx*2.98,2.95,z,.34,.34,.07,'chip','pcb',.01); 
# package substrate
box(0,0,.5,5.5,5.0,.14,'sub','sub',.02)
zs=.64
def dcap(x,y,rot):
    global z
    keep=z; z=zs
    o1=box(x,y,z,.07,.06,.05,'mlcc','sub',.006,seg=1); o1.rotation_euler[2]=rot
    for q in(-1,1):
        e=box(x+q*.048*math.cos(rot),y+q*.048*math.sin(rot),z,.026,.064,.054,'tin','sub',.005,seg=1); e.rotation_euler[2]=rot
    z=keep
for i in range(26):
    for sy in(-1,1):
        dcap(-2.25+i*.18,sy*2.12,math.pi/2)
for i in range(20):
    for sx in(-1,1): dcap(sx*2.36,-1.75+i*.184,0)
for i in range(30):
    for sy in(-1,1): box(-2.5+i*.1725,sy*2.4,zs,.09,.05,.008,'gold','sub',0)
# interposer and dies
box(0,0,.64,4.35,3.95,.05,'inter','die',.008)
for sy in(-1,1): box(0,sy*.93,.69,1.92,1.80,.09,'silicon','die',.008,top='die')
# memory
HB=[(sx*1.56,-1.41+j*.94) for sx in(-1,1) for j in range(4)]
for i,(x,y) in enumerate(HB):
    n=f'hbm{i}'
    box(x,y,.69,.98,.84,.03,'chip',n,.005)
    for k in range(6):
        box(x,y,.72+k*.021,.93,.79,.0165,'hbmlayer',n,.003,seg=1); box(x,y,.7365+k*.021,.915,.775,.0045,'hbmbond',n,0)
    box(x,y,.846,.93,.79,.03,'hbmlayer',n,.004,top='hbmtop')
# stiffener ring
for s in(-1,1): box(0,s*2.42,.64,5.5,.2,.2,'nickel','ring',.025); box(s*2.66,0,.64,.2,4.66,.2,'nickel','ring',.025)
# copper base with fins
box(0,0,.90,4.7,4.3,.14,'copper','fins',.02)
for i in range(56): box(-2.02+i*.0735,0,1.04,.028,3.6,.36,'copper','fins',0)
box(0,2.0,1.04,4.4,.12,.2,'copper','fins',.02); box(0,-2.0,1.04,4.4,.12,.2,'copper','fins',.02)
# cold plate cover
box(0,0,1.10,5.9,5.5,.50,'nickel','cover',.09,seg=4)
box(0,0,1.60,4.4,3.5,.05,'frame','cover',.03,seg=2)
for sx in(-1,1):
    for s in(-1,1): box(sx*2.95,s*2.0,1.12,.9,.7,.16,'nickel','cover',.05,seg=3)
def tube(pts,r,m,layer):
    c=D.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.resolution_u=16
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    c.materials.append(M[m]); o=D.objects.new('tube',c); hero.objects.link(o)
    if layer:o.parent=L[layer]
    return o
for sx,mm in((-1,'blue'),(1,'amber')):
    x=sx*1.7
    cyl(x,2.15,1.58,.36,.16,'steel','cover',.03,6); cyl(x,2.15,1.7,.25,.5,'nickel','cover',.03); cyl(x,2.15,1.86,.29,.07,mm if False else 'black','cover',.01)
    cyl(x,2.15,1.98,.292,.05,mm,'cover')
    tube([(x,2.15,2.1),(x,2.25,2.72),(x,2.95,3.05),(x,4.3,3.05)],.2,'rubber','cover')
# name mark
def text(s,size,x,y,z,m,layer):
    c=D.curves.new('tx','FONT'); c.body=s; c.size=size; c.extrude=.008; c.align_x='CENTER'; c.align_y='CENTER'; c.space_character=1.12
    c.font=D.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'); c.materials.append(M[m]); o=D.objects.new('tx',c); hero.objects.link(o); o.location=(x,y,z); o.parent=L[layer]
M['mark']=mat('mark',(.8,.8,.8),.4,emit=(1,.95,.88),es=.75); text('BLACKWELLBOY',.42,0,-.05,1.655,'mark','cover')
box(0,-.5,1.65,2.9,.035,.012,'amber','cover',0)
# screws
for sx in(-1,1):
    for s in(-1,1):
        x,y=sx*3.1,s*2.0
        cyl(x,y,1.42,.16,.16,'steel','screw',.02,6); cyl(x,y,1.30,.24,.1,'steel','screw',.02); cyl(x,y,.6,.085,.8,'steel','screw',0,20)
# ---------- seven more modules: static copy, instanced
stat=D.collections.new('stat')
for o in hero.objects:
    if o.type=='EMPTY': continue
    c=o.copy(); c.parent=None; stat.objects.link(c)
SP=(11.6,9.2); inst=[]
for gx in range(4):
    for gy in range(2):
        X,Y=(gx-1)*SP[0],gy*SP[1]
        # sockets in the tray
        box(X,Y,-.62,10.9,7.9,.16,'black',None,.04,col=world); 
        for sx in(-1,1):
            box(X+sx*3.6,Y,-.47,1.45,5.5,.2,'chip',None,.03,col=world)
            for j in range(2):
                for q in range(26): box(X+sx*3.6-.3+j*.6,Y-2.5+q*.2,-.29,.12,.1,.02,'gold',None,0,col=world)
        if (gx,gy)!=(1,0):
            e=D.objects.new('inst',None); e.instance_type='COLLECTION'; e.instance_collection=stat; world.objects.link(e); inst.append((e,X,Y))
inst.sort(key=lambda t:(t[1]**2+t[2]**2))
CX,CY=.5*SP[0],.5*SP[1]
box(CX,CY,-.9,50,23,.3,'tray',None,.05,col=world)
for s in(-1,1): box(CX,CY+s*11.6,-.9,50,.3,2.2,'tray',None,.06,col=world); 
for s in(-1,1): box(CX+s*25,CY,-.9,.3,23.4,2.2,'tray',None,.06,col=world)
# coolant rails behind
for k,mm in enumerate(('blue','amber')):
    box(CX,4.6 if k==0 else 4.6,-.2,.01,.01,.01,'black',None,0,col=world)
box(0,0,-3.2,300,300,.2,'floor',None,0,col=world)
# racks: two rows forming an aisle, seen out of focus
random.seed(11)
def rack(x,y,rot):
    e=D.objects.new('r',None); world.objects.link(e); e.location=(x,y,-3); e.rotation_euler[2]=rot
    def rb(px,pz,sx,sz,m,py=-.02,sy=.1):
        o=D.objects.new('b',cube_mesh(sx,sy,sz,0,1,m)); world.objects.link(o); o.parent=e; o.location=(px,py,pz)
    rb(0,17,11.6,34,'rack',6,12)
    for u in range(15):
        zc=2+u*2.15
        rb(0,zc,10.4,1.85,'black',-.08,.2)
        for q in range(random.randint(5,12)): rb(-4.8+random.random()*9.6,zc+random.choice((-.45,.45)),.16,.12,random.choices(('blue','white','amber'),(6,4,3))[0],-.22)
        if random.random()<.5: rb(-3.6+random.random()*3,zc,2.6,.09,random.choice(('blue','blue','white')),-.22)
    rb(5.75,17,.1,33,'blue' if random.random()<.6 else 'white',-.12)
for i in range(9): rack(-52+i*12.2,62,0)
for i in range(6): rack(-62,50-i*12.2,math.pi/2); rack(74,50-i*12.2,-math.pi/2)
# ---------- light
def area(name,loc,tgt,size,power,col,sy=None):
    l=D.lights.new(name,'AREA'); l.energy=power; l.color=col; l.shape='RECTANGLE'; l.size=size; l.size_y=sy or size
    o=D.objects.new(name,l); world.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
rig=D.objects.new('rig',None); world.objects.link(rig)
Ls=[area('die',(-3.5,7.5,12),(0,0,1),7,1500,(.80,.90,1.),5),area('key',(-7,-9,19),(0,0,2),9,2300,(1,.97,.93),4),area('rim',(13,9,9),(0,0,2),3,2100,(1.,.58,.22),12),area('cool',(-15,7,8),(0,0,2),3,2300,(.42,.66,1.),12),area('front',(5,-17,5),(0,0,3),10,520,(.85,.92,1.),1.6),area('over',(4,8,24),(5,4,0),40,2600,(.72,.84,1.),1.2)]
wd=D.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.012,.016,.026,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.7
# ---------- motion
def ss(a,b,t):
    x=min(1,max(0,(t-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
EXP={'base':0,'pcb':1.15,'sub':2.25,'die':3.15,'ring':4.9,'fins':5.7,'cover':6.9,'screw':8.6}
LAND={'base':(0,.01),'pcb':(.07,.17),'sub':(.10,.22),'die':(.14,.27),'ring':(.46,.55),'fins':(.50,.61),'cover':(.57,.70),'screw':(.66,.76)}
def pose(t):
    for n in EXP:
        a,b=LAND[n]; z=EXP[n]*(1-ss(a,b,t))
        if n in('ring','fins','cover','screw'): z+=13*ss(.07,.22,t)*(1-ss(a-.06,b-.01,t))
        L[n].location=(0,0,z)
    for i in range(8):
        a=.23+.023*[0,4,1,5,2,6,3,7][i]; k=1-ss(a,a+.12,t); x,y=HB[i]
        base=3.85*(1-ss(.14,.27,t))+1.6*ss(.12,.26,t)
        L[f'hbm{i}'].location=(math.copysign(.62,x)*k,(y/1.41)*.42*k,base*k if t>.0 else 3.85)
    for j,(e,X,Y) in enumerate(inst):
        a=.765+j*.019; e.location=(X,Y,17*(1-ss(a,a+.10,t))); e.hide_render=t<a
KEY=[ # t, azimuth, elevation, distance, target
(0,-58,21,30,(0,0,4.3)),(.09,-52,22,28,(0,0,4.0)),(.27,-34,38,14.2,(0,0,1.1)),(.44,-16,40,12.8,(0,0,.75)),(.62,6,31,17,(0,0,1.6)),(.75,20,26,19.5,(0,0,1.2)),(1.0,-22,27,66,(5.8,4.6,1.2))]
def cam(t):
    n=len(KEY); i=max(0,min(n-2,next((k for k in range(n-1) if t<=KEY[k+1][0]),n-2)))
    fl=lambda k:[KEY[k][1],KEY[k][2],math.log(KEY[k][3]),*KEY[k][4]]
    def tan(k):
        if k==0 or k==n-1: return [0]*6
        d=KEY[k+1][0]-KEY[k-1][0]; return [(q-p)/d for p,q in zip(fl(k-1),fl(k+1))]
    h=KEY[i+1][0]-KEY[i][0]; u=(t-KEY[i][0])/h; p,q,a,b=fl(i),fl(i+1),tan(i),tan(i+1)
    v=[(2*u**3-3*u**2+1)*p[j]+(u**3-2*u**2+u)*h*a[j]+(-2*u**3+3*u**2)*q[j]+(u**3-u**2)*h*b[j] for j in range(6)]
    return v[0],v[1],math.exp(v[2]),Vector(v[3:])
C=D.cameras.new('c'); co=D.objects.new('c',C); sc.collection.objects.link(co); sc.camera=co; C.lens=52; C.dof.use_dof=True; C.clip_end=600
# ---------- render
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=4; cy.transmission_bounces=0; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4
cy.use_light_tree=True
sc.render.use_persistent_data=True; sc.render.threads_mode='FIXED'; sc.render.threads=THREADS
sc.render.resolution_x=W; sc.render.resolution_y=round(W*2/3); sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.75
import time
for t in FR:
    T=time.time(); pose(t); az,el,di,tg=cam(t); a,e=math.radians(az),math.radians(el)
    p=tg+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*di
    co.location=p; co.rotation_euler=(tg-p).to_track_quat('-Z','Y').to_euler(); C.dof.focus_distance=di*.97; C.dof.aperture_fstop=max(.35,1.1*18/di) if di<25 else .9
    sc.render.filepath=f'{OUT}/f{round(t*10000):05d}.png'
    bpy.ops.render.render(write_still=True); print('FRAME',t,round(time.time()-T,1),flush=True)
