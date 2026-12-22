import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
rng=np.random.default_rng(7)
# --- board: dark solder mask with routed traces, vias and pads
W,H=2880,1980
a=Image.new('RGB',(W,H),(9,14,15)); r=Image.new('L',(W,H),95); d=ImageDraw.Draw(a); dr=ImageDraw.Draw(r); m=Image.new('L',(W,H),0); dm=ImageDraw.Draw(m)
def trace(x,y,n,w,col):
    for _ in range(n):
        ang=rng.choice([0,45,90,135,180,225,270,315]); L=rng.integers(40,260)
        x2=x+np.cos(np.radians(ang))*L; y2=y+np.sin(np.radians(ang))*L
        d.line([x,y,x2,y2],fill=col,width=w); dr.line([x,y,x2,y2],fill=70,width=w); x,y=x2,y2
    d.ellipse([x-6,y-6,x+6,y+6],fill=(150,112,48)); dm.ellipse([x-6,y-6,x+6,y+6],fill=255); d.ellipse([x-2,y-2,x+2,y+2],fill=(5,6,6))
for i in range(900):
    trace(rng.integers(0,W),rng.integers(0,H),rng.integers(2,6),int(rng.integers(2,5)),tuple(int(v) for v in np.array((17,31,32))+rng.integers(0,9)))
for k in range(24): # matched bus bundles
    x0=rng.integers(200,W-200);y0=rng.integers(100,H-100);hor=rng.random()<.5
    for j in range(14):
        o=j*9
        p=[(x0,y0+o),(x0+420,y0+o),(x0+560,y0+o+140),(x0+1000,y0+o+140)] if hor else [(x0+o,y0),(x0+o,y0+300),(x0+o+120,y0+420),(x0+o+120,y0+760)]
        d.line(p,fill=(25,44,45),width=4)
for i in range(1500):
    x,y=rng.integers(0,W),rng.integers(0,H); d.ellipse([x-5,y-5,x+5,y+5],fill=(120,90,40)); dm.ellipse([x-5,y-5,x+5,y+5],fill=255); d.ellipse([x-2,y-2,x+2,y+2],fill=(5,6,6))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',26)
for i in range(150):
    x,y=rng.integers(40,W-120),rng.integers(20,H-50); d.text((x,y),rng.choice(list('RCLUQ'))+str(rng.integers(10,990)),fill=(120,126,122),font=f)
for (x,y,w,h) in [(0,0,W,16),(0,H-16,W,16),(0,0,16,H),(W-16,0,16,H)]:
    d.rectangle([x,y,x+w,y+h],fill=(140,104,44)); dm.rectangle([x,y,x+w,y+h],fill=255)
a.save('pcb.png'); r.save('pcb_r.png'); m.save('pcb_m.png')
# --- die shot: mirrored grid of compute clusters around cache spines
N=2048
im=np.zeros((N,N,3),float)+np.array([20,22,34])
yy,xx=np.mgrid[0:N,0:N]
def block(x0,y0,x1,y1,col,kind):
    global im
    h,w=y1-y0,x1-x0
    base=np.ones((h,w,1))*np.array(col,float)
    n=rng.random((h//4+1,w//4+1)).repeat(4,0).repeat(4,1)[:h,:w,None]
    Y,X=np.mgrid[0:h,0:w]
    if kind=='sram': g=((X%10<7)&(Y%16<13))[...,None]*.5+.62
    elif kind=='logic': g=.68+.6*n
    else: g=((Y%8<5))[...,None]*.45+.65
    im[y0:y1,x0:x1]=base*g*(.86+.28*n)
g=14
cols=8;rows=6
for c in range(cols):
    for q in range(rows):
        x0=70+c*((N-140)//cols)+(18 if c>=cols//2 else 0); y0=210+q*((N-420)//rows)
        w=(N-140)//cols-g-6; h=(N-420)//rows-g
        hue=[(74,96,150),(92,78,140),(64,112,138)][(c+q)%3]
        block(x0,y0,x0+w,y0+int(h*.30),hue,'sram')
        for s in range(4):
            xs=x0+s*(w//4); block(xs,y0+int(h*.32),xs+w//4-4,y0+int(h*.74),[(122,92,86),(110,104,96)][s%2],'logic')
        block(x0,y0+int(h*.76),x0+w,y0+h,(60,86,120),'bus')
for (y0,y1) in ((60,190),(N-190,N-60)):
    for k in range(20): block(70+k*96,y0,70+k*96+86,y1,(132,108,70),'bus')
for x0 in (24,N-58):
    for k in range(26): block(x0,70+k*74,x0+34,70+k*74+62,(120,110,84),'sram')
Image.fromarray(np.clip(im*1.45,0,255).astype('uint8')).save('die.png')
# --- memory top and lid mark
t=Image.new('RGB',(600,520),(20,21,24)); d=ImageDraw.Draw(t)
f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',52); f3=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',30)
d.text((50,60),'HBM',fill=(120,124,130),font=f2); d.text((50,130),'STACKED DRAM',fill=(80,84,90),font=f3)
for i in range(24):
    for j in range(24):
        if rng.random()<.5: d.rectangle([420+i*5,360+j*5,424+i*5,364+j*5],fill=(90,94,100))
t.save('hbm.png')
