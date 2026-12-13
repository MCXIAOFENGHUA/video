"""Procedural matte & water. Coordinates are in units of frame width."""
import numpy as np
from PIL import Image, ImageDraw
from math import sin, cos

def ramp(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)

def mix(a,b,x):return a+(b-a)*x

def mult(x,c):return x[...,None]*np.asarray(c,np.float32)

rng=np.random.default_rng(811)
tex=rng.random((512,512),dtype=np.float32)

def noise(x,y):
    x=x+512.;y=y+512.;i=x.astype(np.int32);j=y.astype(np.int32)
    u=x-i.astype('f');v=y-j.astype('f');u=u*u*(3-2*u);v=v*v*(3-2*v)
    return mix(mix(tex[j%512,i%512],tex[j%512,(i+1)%512],u),mix(tex[(j+1)%512,i%512],tex[(j+1)%512,(i+1)%512],u),v)

def palette(y,stops,cols):
    return np.stack([np.interp(y,stops,k).astype('f') for k in zip(*cols)],-1)

def sea(t,w,h,quality=1):
    now=t-19.2; s=ramp(now/7.2);day=ramp((now+.2)/4.8);late=ramp((now-6)/4)
    W=round(w*quality);H=round(h*quality);hz=round(H*(.556+.025*s))
    xx=np.arange(W,dtype='f')[None,:]/W-.5;yy=(np.arange(hz,dtype='f')[:,None]-hz)/W
    x0=.0+.105*ramp((now-2)/5.2);x=xx-x0
    r=.056+.016*s;cy=.038-.137*ramp((now+.45)/6.2)
    distance=np.hypot(x,yy-cy)
    vals=[-.4,-.23,-.125,-.062,-.018,0]
    night=palette(yy,vals,[(2,4,17),(9,16,46),(47,44,94),(144,76,115),(253,124,83),(255,185,123)])
    dawn=palette(yy,vals,[(6,27,63),(20,61,110),(125,122,160),(244,151,127),(255,189,122),(250,163,104)])
    sky=mix(night,dawn,day)+mult(np.exp(-distance*5.9),[124,63,19])
    # High cirrus, feathered at the edges
    q=xx+now*.003;v=yy+.042*xx**2
    f=noise(q*5,v*37)+.56*noise(q*10,v*84)+.22*noise(q*23,v*195)+.13*noise(q*82,v*447)
    c=ramp((f-.99)*3.2)*ramp(-yy*30)*ramp((distance-.06)*14)
    sky+=mult(c,[52,22,14])+mult(c*noise(q*10,v*80),[50,35,32])
    sky+=mult(np.exp(-distance*13),[120,109,50])+mult(np.exp(-abs(distance-r)*95),[26,32,13])
    sun=ramp((r-distance)*W/1.6+.5)
    disk=mult(np.ones_like(yy),[255,255,227])-mult(np.exp(yy*30),[0,41,100])
    sky=mix(sky,disk,sun[...,None])
    # Headlands, rising out of atmospheric perspective
    for i in range(4):
        hill=noise(xx*14+i*31,np.array([22.1+i],'f'))*.54+noise(xx*56+i*53,np.array([23.3],'f'))*.23+noise(xx*181+i*22,np.array([20.3],'f'))*.08
        height=(.022+.11*hill)*ramp((abs(xx+.038)-.055-i*.069)*3.7)-.002*i
        alpha=ramp((height+yy)*W+.5)*(.43+i*.158)
        shade=mult(np.ones_like(xx),[[151,83,120],[103,69,109],[56,50,91],[29,35,68]][i])+mult(np.exp(-abs(x)*6),[115,60,24])
        sky=mix(sky,shade,alpha[...,None])
    # Ray footprint on a moving, foreshortened wave field
    d=(np.arange(H-hz,dtype='f')[:,None]+.5)/W;z=1/(d+.024);u=xx*z
    a=noise(1.7*u,z*2.1+now*1.15);b=noise(u*4.2+a*2,z*5.3+now*2.1)
    c=noise(u*10+b,z*11+now*3.8);e=noise(u*24,z*26+now*5.6)
    phase=z*4.6+now*3.05+a*4+b*2+np.sin(u*2+now)*.36
    chop=.24*np.sin(phase)+.33*(a-.5)+.54*(b-.5)+.26*(c-.5)+.15*(e-.5)
    norm=d+chop*(d+.021)*.69
    water=palette(norm,[0,.01,.035,.08,.155,.255,.39],[(239,137,115),(172,92,119),(97,68,114),(45,49,92),(19,34,66),(6,18,44),(3,9,26)])
    water+=mult(ramp((chop+.14)*2.7),[21,24,33])+mult(ramp((chop-.25)*5.5),[19,34,42])
    reflection=x+(b-.5)*(.034+.37*d)+(c-.5)*(.02+.3*d)
    ray=np.exp(-np.square(reflection/(.046+d*.39)))
    water+=mult(ray*np.exp(-5*d),[97,41,8])
    glints=ramp((chop+.23*(e-.5)+.21*ray-.24)*9)*ray
    water+=mult(glints*(.62+.55*day),[417,275,118])+mult(glints**3,[60,75,142])
    water+=mult(np.exp(-d*400),[61,47,25])
    pic=np.vstack((sky,water)); y=np.arange(H,dtype='f')[:,None]/H-.5
    pic*=1-.47*(xx**2+y**2)[...,None]
    pic+=rng.normal(0,1.22,(H,W,1)).astype('f')
    im=Image.fromarray(np.uint8(np.clip(pic,0,255))).resize((w,h),Image.Resampling.BICUBIC)
    dr=ImageDraw.Draw(im)
    for i in range(9):
        p=(.94-.058*now+.044*i+.023*sin(i*3))*w
        y=(.37+.026*sin(now*.78+i*1.3)-.017*i+.019*cos(i*5))*h
        size=w*(.005+.004*(i%3));flap=.46*sin(now*6.5+i*2)+.14
        pts=[(p+size*k,y+size*(-flap*abs(k)-.19*sin(abs(k)*3.14))) for k in np.linspace(-1,1,13)]
        dr.line(pts,(38,32,55),max(1,round(w*.00135)))
    return im
