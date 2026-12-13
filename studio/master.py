"""Finishing pass, art for the release, and audio automation."""
import os,subprocess,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image,ImageDraw
from light import Stage,ivory,ink,gold,gate,ramp,ease
from sea import sea
import score

class Film(Stage):
    def sunset_type(self,t):
        f=gate(t,23.89,28.72,.65);g=gate(t,24.55,28.72,.7)
        self.text(157,785+20*(1-f),'这场日出，',68,ivory,f,'bold','lm')
        self.text(157,889+22*(1-g),'从你那句话开始。',68,ivory,g,'bold','lm')
    def draw(self,t):
        if 19.2<=t<29:
            self.disp(sea(t,self.w,self.h));self.sunset_type(t)
            if t>28.4:self.disp(Image.blend(self.im,Image.new('RGB',self.im.size,ink),float(ramp((t-28.4)/.6))))
        else:
            super().draw(t)
            if 16.42<t<18.3:
                q=ramp((t-15.75)/3.3);k=self.k; r=(193-85*q)*k;cy=(449+220*q)*k
                mask=Image.new('L',self.im.size,0);d=ImageDraw.Draw(mask)
                d.ellipse((960*k-r,cy-r,960*k+r,cy+r),fill=round(255*ramp((t-16.42)/.68)))
                d.rectangle((0,602*k,self.w,self.h),fill=0)
                self.im.paste(tuple(int(c*(1-ramp((t-17.85)/.45))) for c in (255,227,161)),(0,0,self.w,self.h),mask)
        return self.im
    def poster(self):
        self.disp(sea(26.5,self.w,self.h))
        self.text(130,759,'给我一场日出',104,ivory,1,'bold','lm')
        self.text(141,891,'ChatGPT   /   A MOTION STUDY',34,(255,217,168),1,'code','lm')
        return self.im

def frame(job):
    i,w,fps=job
    return Film(w).draw(i/fps).tobytes()

def main(w=1920,fps=30):
    out=Path('out');out.mkdir(exist_ok=True)
    Film(w).poster().save(out/'Poster.jpg',quality=96,subsampling=0)
    score.compose('music.wav')
    count=round(score.D*fps)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w*9//16}','-r',str(fps),'-i','pipe:0','-i','music.wav','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-threads','3','-preset','fast','-crf','16','-g',str(fps*2),'-c:a','aac','-b:a','256k','-af',"volume='0.81*(1-clip((t-18.04)/0.24,0,1)+clip((t-19.175)/0.025,0,1))':eval=frame",'-metadata','title=给我一场日出 | ChatGPT','-movflags','+faststart',str(out/'Sunrise.mp4')]
    # Bounded in-flight frame queue, even when a later scene is faster.
    with ProcessPoolExecutor(max_workers=min(4,os.cpu_count() or 2)) as pool,subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        queue={}
        for i in range(count+8):
            if i<count:queue[i]=pool.submit(frame,(i,w,fps))
            if i>=8:enc.stdin.write(queue.pop(i-8).result())
            if i%60==0:print(f'{min(i,count)}/{count}',flush=True)
        enc.stdin.close()
        if enc.wait():raise RuntimeError('FFmpeg failed')
    print('Sunrise complete',flush=True)

if __name__=='__main__':main()
