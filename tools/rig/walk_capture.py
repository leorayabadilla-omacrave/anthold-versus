"""Reads the walk in versus.html (GAIT_X, GAIT_Y, GAIT_B, GAIT_H) off a captured human walk and prints it as 16 samples from heel strike.
usage: python tools/rig/walk_capture.py <ozz-animation>/media/collada/pab/walk.dae
Source: https://github.com/guillaumeblanc/ozz-animation, MIT licence, Copyright (c) 2020 Guillaume Blanc; motion by ProAnimationBank, shared under the same licence.
The loop is 40 frames at 30 a second; 142.46 is the ground one cycle covers."""
import sys,json,math,numpy as np,xml.etree.ElementTree as ET
t=ET.parse(sys.argv[1]).getroot();Q='{'+t.tag[1:t.tag.index('}')]+'}';src={}
for s in t.iter(Q+'source'):
    a=s.find(Q+'float_array')
    if a is not None:src[s.get('id')]=np.array(a.text.split(),float)
ch={}
for an in t.iter(Q+'animation'):
    sm={s.get('id'):{i.get('semantic'):i.get('source')[1:] for i in s.findall(Q+'input')} for s in an.findall(Q+'sampler')}
    for c in an.findall(Q+'channel'):
        i=sm[c.get('source')[1:]];ch[c.get('target').split('/')[0]]=(src[i['INPUT']],src[i['OUTPUT']].reshape(-1,4,4))
vs=list(t.iter(Q+'visual_scene'))[0];T=sorted({round(x,4) for v in ch.values() for x in v[0]});T=np.arange(T[0],T[-1],1/30)
def world(n,M,tm,out):
    m=n.find(Q+'matrix');i=n.get('id')
    L=np.eye(4) if m is None else np.array(m.text.split(),float).reshape(4,4)
    if i in ch:
        a,b=ch[i];j=min(len(a)-1,max(0,np.searchsorted(a,tm)));j0=max(0,j-1);k=0 if j==j0 else min(1,max(0,(tm-a[j0])/(a[j]-a[j0])));L=b[j0]*(1-k)+b[j]*k
    W=M@L;out[n.get('name')]=W[:3,3]
    for c in n.findall(Q+'node'):world(c,W,tm,out)
P=[]
for tm in T:
    o={}
    for n in vs.findall(Q+'node'):world(n,np.eye(4),tm,o)
    P.append(o)
g=lambda n:np.array([p[n] for p in P])
D={n:g(n) for n in P[0] if n}
n=40;C=142.46
up=lambda a:a[:n];ph=np.arange(n)/n
L=np.mean([np.linalg.norm(D[s+'UpLeg']-D[s+'Leg'],axis=1)[0]+np.linalg.norm(D[s+'Leg']-D[s+'Foot'],axis=1)[0] for s in('Left','Right')]);print('L',L,'cycle/L',C/L)
def per(v,drift):  # periodic, sampled 16, phase 0 = heel strike
    return v
out={}
def samp(a,p):  # periodic linear interp
    x=(p%1)*n;i=np.floor(x).astype(int)%n;k=x-np.floor(x);return a[i]*(1-k)+a[(i+1)%n]*k
legs=[]
for s in('Left','Right'):
    f=D[s+'Foot'][:n];to=D[s+'FootThumb1'][:n];hp=D['Hips'][:n]
    x=f[:,2]-C*ph;gy=f[:,1].min();y=f[:,1]-f[:,1][(np.abs(np.gradient(f[:,2]))<.15)].mean()
    d=to-f;pit=np.arctan2(d[:,1],d[:,2]);flat=np.median(pit[np.abs(np.gradient(f[:,2]))<.15]);b=-(pit-flat)
    hs=int(np.argmax(x));legs.append((x,y,b,hs));print(s,'strike',hs/n,'x',x.max().round(1),x.min().round(1),'lift',y.max().round(1),'pitch',b.min().round(2),b.max().round(2))
p=np.arange(16)/16;A=[[samp(v,p+l[3]/n) for v in l[:3]] for l in legs];m=np.mean(A,0)
mid=D['Hips'][:n,2]-C*ph;cx=mid.mean()
off=legs[0][3]/n;hy=D['Hips'][:n,1];lo=np.mean([D[s+'Foot'][:n,1].min() for s in('Left','Right')])
H=(samp(hy,p+off)+samp(hy,p+off+.5))/2;Hx=(samp(mid,p+off)+samp(mid,p+off+.5))/2-cx
hipj=np.mean([D[s+'UpLeg'][0,1]-D['Hips'][0,1] for s in('Left','Right')])
print('x',((m[0]-cx)/C).round(4).tolist());print('y',(m[1]/L).round(4).tolist());print('b',m[2].round(3).tolist())
print('hipH',((H+hipj-D['LeftFoot'][:n,1].min())/L).round(4).tolist());print('surge',(Hx/L).round(4).tolist())
for a,b in(('Arm','ForeArm'),('ForeArm','Hand')):
    for s in('Left','Right'):
        e=D[s+b] if s+b in D else D['Lefthand'];d=(e-D[s+a])[:n];print(s,a,np.degrees(samp(np.arctan2(d[:,2],-d[:,1]),p+off)).round(0).tolist())
d=(D['Neck']-D['Hips'])[:n];print('lean',np.degrees(samp(np.arctan2(d[:,2],d[:,1]),p+off)).round(1).tolist())
