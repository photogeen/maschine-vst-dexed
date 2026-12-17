"""DEXED front panel in Maschine+ coordinates. Render at 3x for dial ticks and legends."""
from params import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import sin,cos,radians
import random,subprocess
from functools import lru_cache
S=3
D=Path('panel/Dexed');D.mkdir(exist_ok=True,parents=True)
screens=Path('screens');screens.mkdir(exist_ok=True)
ink='#19191c'
silver='#c5c6c8'
def xy(*v):return tuple(round(i*S) for i in v)
def rect(d,x,y,w,h,c,r=0):d.rounded_rectangle(xy(x,y,x+w,y+h),round(S*r),fill=c)
def line(d,x,y,u,v,c,w=1):d.line(xy(x,y,u,v),fill=c,width=round(S*w))
def disk(d,x,y,r,c):d.ellipse(xy(x-r,y-r,x+r,y+r),fill=c)
def grey(n):return (n,n,n+2)
@lru_cache(None)
def font(n):return ImageFont.truetype('artwork/Jost-600-Semi.ttf',int(n*S))
def text(d,x,y,t,n=15,c=ink,w=110,anchor='mm'):
 while font(n).getlength(t)>w*S:n-=.25
 d.text(xy(x,y),t,font=font(n),anchor=anchor,fill=c)
def led(d,x,y,on):
 disk(d,x,y,6,'#717171');disk(d,x,y-.5,5.5,'#161417')
 disk(d,x,y,4.6,'#ac1000' if on else '#421a19')
 disk(d,x,y,3.8,'#ff330e' if on else '#65191a')
 disk(d,x,y,2.4,'#ffad79' if on else '#551718')
 disk(d,x-1,y-1,1.3,'#fff6df' if on else '#ac6254')
def screw(d,x,y):
 disk(d,x,y,5,'#57565a');disk(d,x,y-.5,4,'#202124')
 line(d,x-2,y+2,x+2,y-2,'#848284',1.2)
cream='#fff9f3'
import xml.etree.ElementTree as ET
mint='#35e2bf';lilac='#c6b8ff';black='#151517';lcd='#b5db69'
def key(row):
 if row[0]=='algo':return 'algo'
 if row[4]:return 'switch'+str(len(row[4]))
 return 'wheel' if row[0] in ['preset','bank'] else 'slider'
def frame(kind,k):
 im=Image.new('RGBA',xy(110,124));d=ImageDraw.Draw(im);v=k/63
 if kind=='algo':
  root=ET.parse('upstream/images/algo_%02d.svg'%(round(v*31)+1))
  rect(d,2,12,106,98,black,4)
  coords=[(float(el.attrib["x"]),float(el.attrib["y"])) for el in root.iter() if el.tag.endswith("text")]
  mx,my=[(min(v)+max(v))/2 for v in zip(*coords)]
  def pos(x,y):return 55+(float(x)-mx)*.66,64+(float(y)-my)*.88
  for el in root.iter():
   a=el.attrib
   if el.tag.endswith('line'):line(d,*pos(a['x1'],a['y1']),*pos(a['x2'],a['y2']),mint,1)
   if el.tag.endswith('rect'):
    x,y=pos(a['x'],a['y']);rect(d,x-1,y-1,13,13,mint,1.3)
   if el.tag.endswith('text'):
    x,y=pos(a['x'],a['y']);text(d,x,y-2,el.text,11,black)
 elif kind.startswith('switch'):
  n=int(kind[6:]);active=round(v*(n-1))
  for j in range(n):
   x=55+(j-(n-1)/2)*min(27,81/(n-1))
   disk(d,x,32,5,black);disk(d,x,32,3.8,'#ff4534' if j==active else '#501e1f')
   disk(d,x-1,31,1.6,'#ffeeb9' if j==active else '#913730')
  rect(d,15,51,80,48,'#141214',4);rect(d,17,52,76,44,'#595462',3)
  y=56 if active else 53
  rect(d,17,y,76,37,mint if active else lilac,3)
  line(d,21,y+1,89,y+1,'#e1fff5')
  text(d,55,y+18,'SELECT' if n>2 else ('ON' if active else 'OFF'),13,black)
 elif kind=='wheel':
  for j in range(25):
   a=radians(-145+j*290/24)
   def mark(r):return 55+sin(a)*r,60-cos(a)*r
   line(d,*mark(42),*mark(49 if j%3==0 else 46),mint if j<=v*24 else '#b3aaa4',1.6)
  disk(d,55,64,39,'#100e0e');disk(d,55,60,37,'#777372');disk(d,55,61,36,black)
  for j in range(45):
   a=radians(j*8);line(d,*mark(31),*mark(35),'#5a5554',1.7)
  disk(d,55,60,30,'#424143');disk(d,55,61,29,'#272628')
  a=radians(-145+290*v);line(d,*mark(15),*mark(31),cream,3.2)
 else:
  rect(d,49,10,12,102,'#625955',3);rect(d,50,10,10,101,'#100e10',3)
  for j in range(11):
   for sign in (-1,1):line(d,55+sign*13,15+9*j,55+sign*(25 if j%5==0 else 19),15+9*j,'#c7c3ba')
  y=105-90*v
  rect(d,28,y-11,54,30,'#191516',3);rect(d,29,y-13,52,28,'#090a0b',2)
  for j,c in enumerate([99,78,65,57,51,40,36,28,30,36,47,55,38]):
   line(d,31,y-12+j*2,79,y-12+j*2,grey(c),2)
  line(d,31,y,79,y,cream,2.4)
 return im.resize((110,124),Image.Resampling.LANCZOS)
strips={}
for kind in sorted(set(map(key,rows))):
 a=Image.new('RGBA',(110,124*64))
 for k in range(64):a.paste(frame(kind,k),(0,k*124))
 a.save(D/(kind+'.png'));strips[kind]=a
titles=['PLAY','LFO','PITCH EG','SWITCHES']+[f'OP {i}  /  {p}' for i in range(1,7) for p in ['OSC','EG']]
def paint():
 im=Image.new('RGB',xy(480,237))
 d=ImageDraw.Draw(im)
 for y in range(237):line(d,0,y,480,y,(65-y//19,58-y//19,57-y//19),2)
 for x in (11,469):screw(d,x,16)
 return im,d
for pg,title in enumerate(titles):
 preview=Image.new('RGB',(960,237))
 for side in range(2):
  im,d=paint()
  text(d,27,17,'DEXED' if not side else 'CREATIVECAVE',21 if not side else 14,cream,166,'lm')
  text(d,240,17,title,16,mint,185)
  text(d,453,17,f'{pg+1:02}  /  16',14,cream,120,'rm')
  line(d,10,33,470,33,black,2)
  for i in range(4):
   x=60+i*120;r=rows[pg*8+side*4+i]
   rect(d,x-52,42,104,26,black,3);rect(d,x-51,42,102,24,mint if side==0 else lilac,2)
   text(d,x,54,r[1].upper(),13,black,96)
   rect(d,x-52,198,104,32,'#69635f',3);rect(d,x-52,197,104,32,black,3)
   rect(d,x-49,200,98,26,lcd,1)
  img=im.resize((480,237),Image.Resampling.LANCZOS)
  img.save(D/f'dexedp{pg+1}-{"right" if side else "left"}.png')
  if pg==0:
   for i in range(4):
    j=side*4+i;r=rows[j];k=[0,0,41,0,63,63,63,32][j]
    a=strips[key(r)].crop((0,124*k,110,124*(k+1)))
    img.paste(a,(5+120*i,73),a)
    t=Image.new('RGBA',xy(100,26));text(ImageDraw.Draw(t),50,13,['Dexed 01','Say Again.','65','Off','32','7','On','+0'][j],16,black,96)
    t=t.resize((100,26));img.paste(t,(10+i*120,201),t)
   preview.paste(img,(480*side,0))
 if pg==0:preview.save(screens/'preview-1.png')
im,d=paint()
text(d,68,17,'DEXED',19,cream,95)
rect(d,9,37,462,193,black,4);rect(d,14,122,452,27,mint,2)
im.resize((480,237)).save(D/'picker.png')
for view,items in [('bank',[p.stem.replace('_',' ') for p in sorted(Path('upstream/carts').glob('*.syx'))]),('preset',[Path('upstream/carts/Dexed_01.syx').read_bytes()[124+i*128:134+i*128].decode().strip() for i in range(32)])]:
 ui=im.copy();d=ImageDraw.Draw(ui)
 text(d,307,20,('BANK' if view=='bank' else 'Dexed 01')+f'    /    4 OF {len(items)}',17,cream,327)
 for i,label in enumerate(items[:7]):text(d,240,58+26*i,f'{i+1:02}   {label}',19 if i==3 else 17,black if i==3 else cream,430)
 ui.resize((480,237)).save(screens/f'{view}-list.png')
def mag(*args):subprocess.run(['magick',*args],check=True)
wide=D/'MST_wide_v3.png'
mag('artwork/DEXED.png','-fuzz','12%','-fill','#282828','-draw','color 0,0 floodfill','-resize','352x112','-gravity','center','-background','#282828','-extent','480x172+0-8','-strip','PNG24:'+str(wide))
mag(wide,'-resize','240x','-background','#282828','-gravity','center','-extent','240x196','-strip',D/'MST_logo.png')
for keyname,dims in [('plugin','127x70'),('artwork','134x66')]:
 mag(screens/'preview-1.png','-crop','480x237+0+0','+repage','-resize',dims,'-gravity','center','-background','#202124','-extent',dims,'-strip',D/('MST_'+keyname+'_v2.png'))
mag(D/'MST_plugin_v2.png','-gravity','center','-background','#161719','-extent','151x172',wide,'+append',screens/'overview.png')
