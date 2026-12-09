# numpy float32 model of SpectraVoice recalc_samples() (source order) for debugging the JSFX table
import os, numpy as np, math, re, sys
f32=np.float32
R=os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
src=open(os.path.join(R, 'sunvox_lib/sunvox_lib/lib_sunvox/psynth/psynths_spectravoice.cpp')).read()
def tab(n):
    m=re.search(r'g_fft_%s\[ 128 \] = \{(.*?)\};'%n,src,re.S); return [int(x) for x in m.group(1).replace('\n',' ').split(',') if x.strip()]
RS,RC=tab('rsin'),tab('rcos')
def hsin():
    return [int(round(math.sin(i/256*math.pi)*255)) for i in range(256)]
def lcg(s): s=(s*1103515245+12345)&0xffffffff; return s,(s>>16)&32767
def table(freq=[1098]+[0]*15, vol=[255]+[0]*15, band=[3]+[0]*15, typ=[0]*16, res=1, correct=False, HS=None):
    ss=4096<<res; half=ss//2
    hr=np.zeros(ss,f32); hi=np.zeros(ss,f32); rseed=0
    for n in range(16):
        hv=vol[n]
        if hv==0: continue
        bw=band[n]; t=typ[n]
        assert t in (0,)
        dist=HS
        clones=1
        for cc in range(clones):
            ptr=(freq[n]*ss)//22050
            if ptr>=ss: ptr=ss-1
            ptr//=2
            b=((bw+1)*(ss//16))//256; b//=2
            if b<=0: b=1
            p1=max(0,ptr-b); p2=min(half-1,ptr+b)
            for i in range(p1,p2+1):
                d=((i-ptr)*((128<<14)//b))>>14
                if -128<=d<128:
                    amp=(hv*dist[128+d])//256
                    rseed,ph=lcg(rseed); ph&=127
                    a=int(RS[ph]*amp/256); bb=int(RC[ph]*amp/256)
                    hi[i]=f32(hi[i]+f32(f32(a)/f32(32767))); hr[i]=f32(hr[i]+f32(f32(bb)/f32(32767)))
    for i in range(half):
        hr[ss-1-i]=-hr[i]; hi[ss-1-i]=-hi[i]
    hi[0]=0; hr[0]=0
    fi,fr=hi,hr
    size=ss; size2=ss//2; j=size2
    for i in range(1,size-1):
        if i<j: fr[i],fr[j]=fr[j],fr[i]; fi[i],fi[j]=fi[j],fi[i]
        k=size2
        while k<=j: j-=k; k>>=1
        j+=k
    mmax=1
    while mmax<size:
        istep=mmax*2; theta=f32(-math.pi/mmax); wtemp=f32(math.sin(0.5*float(theta))); wpr=f32(-2.0*float(wtemp)*float(wtemp)); wpi=f32(math.sin(float(theta)))
        wr=f32(1); wi=f32(0)
        for m in range(mmax):
            i=np.arange(m,size,istep); jj=i+mmax
            tr=wr*fr[jj]-wi*fi[jj]; ti=wr*fi[jj]+wi*fr[jj]
            fr[jj]=fr[i]-tr; fi[jj]=fi[i]-ti; fr[i]=fr[i]+tr; fi[i]=fi[i]+ti
            wt=wr; wr=f32(wr+f32(f32(wt*wpr)-f32(wi*wpi))); wi=f32(wi+f32(f32(wt*wpi)+f32(wi*wpr)))
        mmax=istep
    mx=np.abs(fr).max(); coef=f32(f32(1)/mx); fr=(fr*coef).astype(f32)
    r=np.trunc(fr.astype(np.float64)*32768); r=np.clip(r,-32767,32767)
    return r
