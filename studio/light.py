"""The geometry before the picture. All coordinates use a 1920 x 1080 artboard."""
import numpy as np
from math import sin,cos,pi,exp
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops
from functools import lru_cache
from sea import ramp, mix, mult, sea

ivory=(255,247,232);gold=(255,182,103);ice=(139,242,244);ink=(3,7,15)
@lru_cache(None)
def font(size,face):
    path={'zh':'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','bold':'/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','code':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','en':'/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'}
    return ImageFont.truetype(path[face],size,index=2 if face in ('zh','bold') else 0)

def rgb(c,a):return tuple(int(min(255,max(0,v*a))) for v in c)
def ease(x):return 1-(1-max(0,min(1,x)))**3
def gate(t,a,b,s=.35):return float(ramp((t-a)/s)*ramp((b-t)/s))
stars=np.random.default_rng(72).random((770,5))

class Stage:
    def __init__(self,w):
        self.w=w;self.h=w*9//16;self.k=w/1920
    def disp(self,im):
        self.im=im;self.d=ImageDraw.Draw(im,'RGBA')
    def text(self,x,y,words,size,col=ivory,a=1,face='zh',align='mm',spacing=0):
        if a<=0 or not words:return
        f=font(round(size*self.k),face);color=(*col,round(255*min(1,a)))
        if spacing:
            dx=(size+spacing)*self.k
            x=x*self.k-(len(words)-1)*dx/2
            for i,c in enumerate(words):self.d.text((x+i*dx,y*self.k),c,color,font=f,anchor='mm')
        else:self.d.text((x*self.k,y*self.k),words,color,font=f,anchor=align)
    def stroke(self,x,y,col,width=2):
        p=np.column_stack((x,y))*self.k
        self.d.line(list(map(tuple,p)),fill=col,width=max(1,round(width*self.k)))
    def circle(self,x,y,r,c,fill=False,sw=2):
        if r<=0:return
        self.d.ellipse(tuple(q*self.k for q in (x-r,y-r,x+r,y+r)),fill=c if fill else None,outline=c,width=max(1,round(sw*self.k)))
    def typing(self,t,txt,y=523,size=98,step=.108,fade=1):
        n=min(len(txt),max(0,int((t-.11)/step)+1 if t>=.11 else 0))
        x=960-len(txt)*size/2
        if n:self.text(x,y,txt[:n],size,ivory,fade,'bold','lm')
        c=x+n*size+14
        self.stroke([c,c],[y-.47*size,y+.52*size],(*gold,round(255*fade*(.45+.55*cos(5*t)**2))),6)
    def background(self,t):
        x=np.linspace(-1,1,480,dtype='f')[None,:];y=np.linspace(-1,1,270,dtype='f')[:,None]
        m=float(ramp((t-10)/6));g=float(ramp((t-4)/2))
        v=.16+g*.69
        band=np.exp(-2*x*x-8*(y-.24-.08*np.sin(5*x+t))**2)
        color=mult(band*v,[9+92*m,48-17*m,73-49*m])+mult(np.exp(-2*x*x-2*y*y),[4,10,17])+ink
        self.disp(Image.fromarray(np.uint8(color)).resize((self.w,self.h),Image.Resampling.BICUBIC))
        for x,y,s,b,j in stars:
            z=1+(t%40)*.022*s
            u=(x-.5)*1920*z+960;v=(y-.5)*1080*z+540-18*sin(j*6+t*.5)
            val=(.24+.76*b)*(.67+.33*sin(j*27+t*1.7))*(.39+.61*g)
            self.circle(u,v,.5+s**4*1.6,rgb(ice if j>.45 else gold,val),True)
    def mesh(self,t):
        appear=ease((t-5.85)/1.64); warm=float(ramp((t-10.3)/5));settle=float(ramp((t-14)/4))
        x=np.linspace(-1040,1040,510);p=x/960;v=t-5.9
        pulse=(t-9.6)%1.2; beat=(exp(-pulse*8)+.5*exp(-abs(pulse-.2)*12))*gate(t,9.2,17.7)
        shape=ramp((t-8.7)/1.2);plain=ramp((t-12)/2.4)
        base=654+57*shape-110*settle
        for i in range(86):
            k=i/85;z=1/(1.12-.83*k);ph=z*6-t*2.1
            amp=(45+77*k)*(1-.5*plain)*(1-.62*settle)
            h=np.sin(5*x/960+v*2+z*1.9)+.54*np.sin(8*p-v*1.7+z*2.1)+.28*np.sin(17*p+v*1.9+z)
            a=(.5+.5*np.cos(ph))**3
            surface=base+((z-.9)*150-24)*appear+h*amp*appear
            surface+=appear*beat*76*np.cos(p*17+z*3)*np.exp(-p*p*2)
            y=mix(np.full_like(x,552),surface,appear)
            br=(.18+.59*a+.22*k)*(.64+.36*cos((k-.5)*3))
            if i%17==0:br+=.22
            c=mix(np.array([68,205,247]),np.array([255,134,73]),.11+.81*warm+.08*sin(ph))
            cut=abs(p)<(.03+1.23*appear-.145*k)
            if cut.sum()>1:self.stroke(960+x[cut],y[cut],rgb(c,br*appear),1.5 if i%8 else 2.3)
            if i%3==0:
                for j in range((i*7)%19,len(x),19):
                    if cut[j]:self.circle(960+x[j],y[j],(1.4+2.2*a)*appear,rgb(ivory,.52+.45*a),True)
        if 9.3<t<13.6:
            f=gate(t,9.3,13.6);q=(p+.23-(t-9.6)%1.2*.52)
            y=554-110*np.sin(q*58)*np.exp(-q*q*125)*f-9*np.sin(x*.04-t*6)*f
            self.stroke(x+960,y,rgb(ivory,.88*f),3)
        if t>13.1:
            s=ease((t-13.1)/2.8);q=ramp((t-15.75)/3.3)
            r=(193+10*beat)*s-85*q;cy=603-154*s+220*q
            for i in range(29):
                theta=np.linspace(-pi,pi,260);a=i*pi/29+t*.34
                u=np.cos(theta)*r;v=np.sin(theta)*r*(.16+.84*q)
                x=960+u*cos(a)-v*sin(a);y=cy+v*cos(a)+u*sin(a)
                ok=y<602
                for j in np.split(np.arange(len(x)),np.where(np.diff(ok))[0]+1):
                    if len(j)>1 and ok[j[0]]:self.stroke(x[j],y[j],rgb((255,170+2*i,102),(.45+.48*sin(i*.35+t)**2)*s),1.65)
            for i in range(3):self.circle(960,cy,r*(1.09+i*.14),rgb(gold,(.39-i*.12)*s))
            if t>16.4:
                f=ramp((t-16.4)/2.7)
                for i in range(0,int(r*f),2):
                    a=(r*r-i*i)**.5
                    if cy-i<602:self.stroke([960-a,960+a],[cy-i]*2,rgb(ivory,f),3)
    def glow(self):
        tiny=self.im.resize((480,270),Image.Resampling.BILINEAR)
        bloom=ImageChops.add(tiny.filter(ImageFilter.GaussianBlur(2)),tiny.filter(ImageFilter.GaussianBlur(13)),scale=1.8)
        self.disp(ImageChops.add(self.im,bloom.resize(self.im.size,Image.Resampling.BILINEAR),offset=-5))
    def opening(self,t):
        self.background(t)
        if t<4.8:
            b=t>=2.4;u=t%2.4;f=1-ramp((u-2.01)/.39)
            for j in range(6):
                a=j*pi/3+t*.32;r=21+3*sin(3*t)
                self.circle(960+cos(a)*r,335+sin(a)*r,15,rgb(ice if b else gold,.72),False,2.4)
            self.glow()
            self.typing(u,'给我一场日出。' if b else '听说你升级了？',522+12*(1-ease(u/.48)),104,.108,f)
            self.text(960,705,'GIVE ME A SUNRISE.' if b else 'I HEARD YOU GOT AN UPGRADE.',29,(159,192,202),gate(u,.67,2.38),'code')
        else:
            if t>=5.85:self.mesh(t)
            self.glow()
            if t<9.6:
                line='y = sin(x + time)'; n=min(len(line),int((t-4.8)/.064)+1);v=ease((t-5.85)/1.28)
                f=gate(t,4.76,9.56,.3);y=526-197*v
                self.text(960-17*21,y,line[:n],70,ice,f,'code','lm')
                if n<17:self.text(960-17*21+42*n,y,'|',73,gold,f,'code','lm')
                self.text(960,206+18*(1-v),'我用一行代码，写出海浪。',61,ivory,gate(t,6,9.56,.42),'bold')
            elif t<12:
                f=gate(t,9.57,12,.27)
                self.text(960,246+25*(1-ease((t-9.6)/.5)),'把心跳，写进配乐。',79,ivory,f,'bold')
                self.text(960,362,'100   /   BPM',32,gold,f,'code')
            elif t<14.4:self.typing(t-12,'还差一点什么？',284,83,.108,gate(t,11.98,14.4,.25))
            else:
                self.text(960,150,'天亮前，那一秒的安静。',60,ivory,gate(t,14.42,17.97,.6),'zh',spacing=7)
            if t>17.85:self.disp(Image.blend(self.im,Image.new('RGB',self.im.size,ink),float(ramp((t-17.85)/.45))))
    def draw(self,t):
        if t<19.2:self.opening(t)
        elif t<29:
            self.disp(sea(t,self.w,self.h))
            f=gate(t,23.95,28.68,.7);a=gate(t,24.68,28.68,.7)
            self.text(960,782+24*(1-f),'这场日出，',67,ivory,f,'bold',spacing=5)
            self.text(960,884+26*(1-a),'从你那句话开始。',67,ivory,a,'bold',spacing=5)
            if t>28.4:self.disp(Image.blend(self.im,Image.new('RGB',self.im.size,ink),float(ramp((t-28.4)/.6))))
        else:
            self.disp(Image.new('RGB',(self.w,self.h),ink));u=t-29
            a=ease(u/.75);f=gate(t,28.98,33.58,.52)
            for i in range(6):
                theta=i*pi/3+(1-a)*1.6
                self.circle(960+43*a*cos(theta),352+43*a*sin(theta),34*a,rgb(gold,f),False,4)
            self.glow()
            self.text(960,541+22*(1-a),'ChatGPT',140,ivory,f,'en')
            self.text(960,724,'说出想法。一起做出来。',45,(192,219,222),gate(t,29.84,33.54,.52),'zh',spacing=9)
        return self.im
