import subprocess, sys, numpy as np
sys.path.insert(0,'/home/claude/build_c2')
from cfg_c2 import V, TOTAL, OFF
import ov_c2 as O
SR=44100; OUT='/home/claude/work/outc2'; SF='/home/claude/work/ref/sfx/'
def load(p,af=None):
    cmd=['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
N=int(TOTAL*SR); mix=np.zeros((N,2),np.float32)
nar=load(OUT+'/nar.wav','loudnorm=I=-16:TP=-1.5:LRA=11'); o=int(OFF*SR); mix[o:o+len(nar)]+=nar[:N-o]
bus=np.zeros_like(mix); g=10**(-14/20)
def put(n,t,gn=1.0):
    s=load(SF+n+'.wav')*g*gn; i=int(t*SR)
    if i<0 or i>=N: return
    e=min(N,i+len(s)); bus[i:e]+=s[:e-i]
def count(c0,land,n=9,gn=0.6):
    out=[('tick',c0+(land-c0)*(k/n)**0.8,gn) for k in range(n)]; out.append(('impact',land,0.55)); return out
st=lambda a,g=0.9:('stamp',V(a),g)
tk=lambda a,g=0.8:('tick',V(a),g)
ev=[('riser_short',0.55,0.8)]
ev+=[st(0.2),st(7.3),st(13.6),st(38.65),st(66.35),st(99.9),st(116.2),st(125.95,0.8),st(127.6,0.7)]
ev+=[tk(a) for a in (2.6,3.1,3.6,18.48,21.82,24.12,27.3,41.98,43.0,47.28,51.14,57.3,58.9,59.9,69.5,72.8,76.6,88.46,88.98,89.86,90.86,93.0,93.6,96.5,97.7,103.3,119.78,121.4,123.5,128.5,129.22,129.98,132.28)]
ev+=[('impact',V(6.3),0.55),('impact',V(30.5),0.5),('impact',V(36.0),0.55),('impact',V(46.0),0.5),('impact',V(49.9),0.5),('impact',V(58.5),0.55),('impact',V(65.6),0.55),('impact',V(80.1),0.5),('impact',V(84.3),0.5),('impact',V(96.5),0.5),('impact',V(110.8),0.55),('impact',V(113.2),0.55)]
ev+=[('whoosh_up',V(a),0.6) for a in (7.0,27.0,38.5,59.6,76.4,85.6,92.7,125.8)]
for c0,l in ((4.98,6.3),(29.0,30.5),(34.6,36.0),(44.3,46.0),(48.3,49.9),(55.34,56.3),(57.52,58.5),(64.5,65.6),(78.86,80.1),(83.1,84.3),(108.96,110.8),(112.0,113.2)): ev+=count(V(c0),V(l),n=8,gn=0.5)
for n,t,gn in ev: put(n,t,gn)
mix+=bus
dr=load(SF+'drone_bed_30s.wav')*10**(-34/20)
bed=np.tile(dr,(int(TOTAL*SR/len(dr))+1,1))[:N]
env=np.ones(N,np.float32); fi,fo=int(1.5*SR),int(2.0*SR)
env[:fi]=np.linspace(0,1,fi); env[-fo:]=np.linspace(1,0,fo)
mix+=bed*env[:,None]
t0=int((TOTAL-1.1)*SR); mix[t0:]*=np.linspace(1,0,N-t0)[:,None]
mix=np.clip(mix,-0.98,0.98); mix.tofile(f'{OUT}/mix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',f'{OUT}/mix.f32',f'{OUT}/mix.wav'],check=True)
print('audio done',len(ev))
