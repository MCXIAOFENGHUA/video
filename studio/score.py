"""A sea in D major • 100 BPM. All instruments and foley synthesized here."""
import numpy as np, wave

S=48000
D=33.6
pi=np.pi

def compose(path):
    rng=np.random.default_rng(1123)
    out=np.zeros((int(S*D),2))
    def event(at,length,gain,pan,sound):
        i=round(at*S); n=min(len(out)-i,round(S*length))
        if n<2: return
        t=np.arange(n)/S
        a=sound(t)*gain*np.minimum(1,(n-np.arange(n))/400)
        out[i:i+n]+=a[:,None]*np.sqrt([1-pan,1+pan])
    def air(t,rate):
        return np.interp(t*rate,np.arange(int(t[-1]*rate)+2),rng.normal(size=int(t[-1]*rate)+2))
    def note(at,key,vol=.2,pan=0,life=3,soft=False):
        def tone(t):
            f=440*2**((key-69)/12); p=2*pi*f*t
            if soft:
                return sum(np.sin(p*r+v+.13*np.sin(w*t)) for r,v,w in [(1,0,3),(.997,1,5),(1.003,2,2),(2.002,0,4)])/3*np.sin(pi*t/life)**1.5
            base=.56*np.sin(p)+.28*np.sin(p*1.002)+.27*np.sin(2.001*p)*np.exp(-2*t)+.14*np.sin(3.006*p)*np.exp(-3*t)+.1*np.sin(5.014*p)*np.exp(-6*t)
            return (base+.035*air(t,3200)*np.exp(-35*t))*(1-np.exp(-200*t))*np.exp(-4*t/life)
        event(at,life,vol,pan,tone)
    def beat(at,v):
        event(at,.82,v,0,lambda t:np.sin(2*pi*(49*t+1.45*(1-np.exp(-46*t))))*(1-np.exp(-500*t))*np.exp(-7*t))
    def rush(at,length,vol,peak=.65):
        for pan in [-.72,.72]:
            def sound(t):
                x=t/length; env=np.maximum(0,np.minimum(x/peak,(1-x)/(1-peak)))
                return (air(t,370)+.46*air(t,1800)+.17*air(t,12200))*env**1.7
            event(at,length,vol,pan,sound)
    chords=[[38,57,61,64,66],[35,54,57,62,64],[31,50,57,59,66],[33,52,57,62,64],[35,54,57,62,66],[31,50,54,59,64],[33,52,57,59,64],[33,52,56,59,64],[26,50,57,61,66],[33,52,57,61,64],[35,54,57,62,66],[31,50,57,59,66],[33,52,57,62,64],[38,54,57,62,64]]
    for b,ch in enumerate(chords):
        at=b*2.4; v=.53 if b<2 or b==7 else 1 if b<7 else 1.3 if b<12 else .72
        for j,k in enumerate(ch):
            note(at+j*.045,k,(.15 if not j else .063)*v,[0,-.67,.54,-.35,.77][j],4.25,True)
        note(at,ch[0]+12,.16*v,0,3.6)
        if b in [2,3,4,5,8,9,10,11]:
            for j,k in enumerate([1,2,4,3,2,3,4,2]):
                note(at+j*.3,ch[k]+(12 if j%3 else 0),(.072 if j%2 else .102)*v,.53*np.sin(j*1.7),1.45)
        if 8<=b<=11:
            for j in [0,1.5,2.5]: beat(at+j*.6,.22)
            for j in range(8):
                event(at+.15+j*.3,.14,.027 if j%2 else .015,.42*(-1)**j,lambda t:np.diff(rng.normal(size=len(t)+1))*np.exp(-38*t))
            for j in [1,3]: rush(at+.6*j-.02,.25,.056,.12)
    for at,k in [(0,74),(.9,76),(1.5,81),(2.4,78),(3.9,73),(4.8,74),(6.3,69),(7.2,81),(8.1,78),(9.6,86),(10.5,85),(11.1,81),(12,78),(13.5,76),(16.8,73),(19.2,86),(20.1,88),(20.7,93),(21.6,88),(22.5,85),(23.1,81),(24,83),(24.9,81),(25.5,78),(26.4,76),(27.6,74),(28.8,69),(30.3,73),(31.2,74)]:
        note(at,k,.22 if at<19 else .29,.25*np.sin(at+1),3.6)
        if 19<=at<28: note(at+.025,k-12,.17,-.35,3.5)
    for start,n in [(0,7),(2.4,7),(4.8,19),(12,9)]:
        for i in range(n):
            event(start+.11+i*(.06 if start==4.8 else .108),.06,.062,rng.uniform(-.4,.4),lambda t:(air(t,4300)+np.sin(t*rng.uniform(2200,4200)))*np.exp(-110*t))
    for at in (9.6,10.8,14.4,15.6,16.8,18,19.2,28.8,31.2):
        beat(at,.42); beat(at+.205,.25)
        note(at,50,.115,0,.7)
    for a,l,v in [(2.7,3,.033),(6.6,4,.057),(11,4,.03),(16,4.8,.125),(19.2,6,.043),(23,6,.045),(27.5,2,.058),(29,4,.017)]: rush(a,l,v,.67 if a!=16 else .66)
    dry=out.copy()
    for j in range(40):
        lag=int((.042+j*.064+rng.random()*.027)*S)
        out[lag:]+=dry[:-lag,::(-1 if j%2 else 1)]*(.084*np.exp(-j/13))
    for sec,level in [(.3,.135),(.6,.07)]:
        lag=round(sec*S); out[lag:]+=dry[:-lag,::-1]*level
    t=np.arange(len(out))/S
    env=np.clip((D-t)/1.57,0,1)**1.5*np.clip(t/.02,0,1)
    out=np.tanh(out*1.56)*env[:,None]
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,S,0,'NONE','NONE'));w.writeframes((out*(28800/abs(out).max())).astype('<i2').tobytes())
