from pathlib import Path
import json
rows=[]
def add(key,name,field,hi=99,opts=(),lo=0,default=0):
 rows.append((key,name,field,hi,opts,lo,default))
sw=['Off','On']
add('bank','Bank',-1,8191)
add('preset','Preset',-1,31)
add('gain','Master',-1,100,default=65)
add('random','Random',-1,1,['Off','Roll'])
add('algo','Algorithm',134,31)
add('feedback','Feedback',135,7)
add('sync','Key Sync',136,1,sw)
add('transpose','Transpose',144,48)
for n,i in zip(['Speed','Delay','Pitch Mod','Amp Mod'],range(137,141)):add('lfo'+str(i),n,i)
add('wave','Wave',142,5,['Triangle','Saw Down','Saw Up','Square','Sine','S & H'])
add('lfosync','LFO Sync',141,1,sw)
add('pms','Pitch Sens',143,7)
add('mod','Mod Wheel',-1,127)
def eg(prefix,base):
 for j in range(8):add(prefix+str(j),('Rate ' if j<4 else 'Level ')+str(j%4+1),base+j)
eg('pitchEG',126)
for i in range(6):add('on'+str(i),'OP '+str(i+1),145+i,1,sw,default=1)
add('pedal','Sustain',-1,1,sw)
add('pitch','Pitch Bend',-1,8191,lo=-8192)
for i in range(6):
 base=(5-i)*21
 for j,name,hi in [(16,'Output',99),(17,'Mode',1),(18,'Coarse',31),(19,'Fine',99),(20,'Detune',14),(13,'Rate Scale',7),(14,'Amp Sens',3),(15,'Velocity',7)]:
  add('op%d_%d'%(i,j),name,base+j,hi,['Ratio','Fixed'] if j==17 else [])
 eg('env%d_'%i,base)
assert len(rows)==128
if __name__=='__main__':
 with open('src/bank.rs','w') as f:
  print('const N:usize=128; static SPECS:[Spec;N]=[',file=f)
  for k,n,b,h,o,l,d in rows:
   print('Spec{key:"%s",name:"%s",lo:%d.,hi:%d.,options:&%s},'%(k,n.upper(),l,h,json.dumps(o)),file=f)
  print('];static FIELDS:[i32;N]=',[r[2] for r in rows],';static DEFAULTS:[f64;N]=',[(d-l)/(h-l) for k,n,b,h,o,l,d in rows],';',file=f)
