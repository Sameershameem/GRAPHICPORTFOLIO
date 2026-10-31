import numpy as np, soundfile as sf
sr=48000; T=20.0; n=int(sr*T); t=np.arange(n)/sr
rng=np.random.default_rng(3)
def env(a,b,att,rel):
    e=np.zeros(n); i0,i1=int(a*sr),min(n,int(b*sr)); x=t[i0:i1]-a; L=b-a
    e[i0:i1]=np.minimum(1,x/att)*np.minimum(1,np.maximum(0,(L-x)/rel)); return e
def pad(freqs,a,b):
    out=np.zeros(n)
    for f in freqs:
        for det in (-0.12,0,0.11):
            ph=rng.uniform(0,6.28); ff=f*2**(det/12)
            out+= (np.sin(2*np.pi*ff*t+ph)+0.25*np.sin(4*np.pi*ff*t+ph)+0.08*np.sin(6*np.pi*ff*t))
    return out*env(a,b,1.2,1.4)/len(freqs)
hz=lambda m:440*2**((m-69)/12)
# D major luxury progression: Dmaj9 - Bm11 - Gmaj7 - Asus4->A - Dmaj9
prog=[(0,4.9,[50,62,66,69,73,76]),(4.4,9.3,[47,59,62,66,69,74]),(8.8,13.1,[43,55,62,66,71,74]),(12.6,16.6,[45,57,62,64,69,76]),(16.1,20,[50,62,66,69,73,78])]
mus=sum(pad([hz(m) for m in ms],a,b) for a,b,ms in prog)
# gentle tremolo + lowpass-ish smoothing
mus*=0.85+0.15*np.sin(2*np.pi*0.25*t)
k=np.ones(24)/24; mus=np.convolve(mus,k,'same')
# chimes / bells (FM) — arpeggio sparkles at cuts and through end card
def bell(at,f,amp=0.35,dec=2.2):
    out=np.zeros(n); i=int(at*sr); x=t[i:]-at
    out[i:]=amp*np.exp(-x/dec*3)*np.sin(2*np.pi*f*x+1.6*np.exp(-x*3)*np.sin(2*np.pi*f*3.5*x)); return out
ch=np.zeros(n)
for c,notes in [(0.15,[78,81,85,88]),(4.6,[74,78,81,86]),(9.0,[79,83,86,90]),(12.8,[76,81,83,88]),(16.3,[81,85,88,90,93])]:
    for j,m in enumerate(notes): ch+=bell(c+j*0.11,hz(m),0.22/(1+j*0.15))
# shimmer noise swells (filtered) into cuts
noise=rng.normal(0,1,n); hp=noise-np.convolve(noise,np.ones(8)/8,'same')
sh=np.zeros(n)
for c in (4.6,9.0,12.8,16.3):
    e=np.exp(-((t-c+0.15)/0.35)**2); sh+=hp*e*0.05
# soft sub swell under end card
sub=np.sin(2*np.pi*hz(38)*t)*env(15.8,20,1.0,1.5)*0.25
L=mus*0.22+ch+sh+sub; R=mus*0.22+np.roll(ch,int(0.013*sr))+np.roll(sh,90)+sub
# simple reverb: multitap feedback
def verb(x):
    y=x.copy()
    for d,g in [(0.031,.45),(0.047,.38),(0.071,.33),(0.113,.27),(0.167,.2),(0.241,.15),(0.353,.1)]:
        y[int(d*sr):]+=g*x[:-int(d*sr)]
    return y
st=np.stack([verb(L),verb(R)],1)
fade=np.minimum(1,t/0.4)*np.minimum(1,(T-t)/1.2); st*=fade[:,None]
st/=np.abs(st).max()/0.7
sf.write('build/music.wav',st,sr)
print('ok')
