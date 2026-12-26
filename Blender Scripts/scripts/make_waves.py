"""Water pictures that repeat without seams: waves from a wind spectrum (sea and river), small ripples (pool) and the light lines on a pool floor (light bent through the ripples).  python make_waves.py <pylib> <out folder>
T_WB_Waves: 16 m wide, T_WB_Ripples: 2.5 m wide. R,G = slope (0.5 = flat, full range +-S), B = where the crest folds (foam), A = height. T_WB_Caustics: 2.5 m wide, grey"""
import sys,math; sys.path.insert(0,sys.argv[1]); import numpy as np; from PIL import Image
OUT=sys.argv[2]+'/'
def field(N,L,seed,spec):
    rg=np.random.default_rng(seed); k=2*np.pi*np.fft.fftfreq(N,L/N); kx,ky=np.meshgrid(k,k); K=np.hypot(kx,ky); K[0,0]=1; P=spec(kx,ky,K); P[0,0]=0; H=(rg.normal(size=(N,N))+1j*rg.normal(size=(N,N)))*np.sqrt(P/2); h=np.fft.ifft2(H).real; s=np.fft.ifft2(1j*kx*np.fft.fft2(h)).real,np.fft.ifft2(1j*ky*np.fft.fft2(h)).real; f=np.fft.fft2(h); dx=np.fft.ifft2(1j*kx/K*f); dy=np.fft.ifft2(1j*ky/K*f); jxx=np.fft.ifft2(-kx*kx/K*f).real; jyy=np.fft.ifft2(-ky*ky/K*f).real; jxy=np.fft.ifft2(-kx*ky/K*f).real; return h,s[0],s[1],(jxx,jyy,jxy)
def save(name,h,sx,sy,J,S,rms,lam):
    q=rms/np.sqrt((sx**2+sy**2).mean()); sx,sy,h=sx*q,sy*q,h*q; jx,jy,jz=[j*q*lam for j in J]; D=(1+jx)*(1+jy)-jz*jz; foam=np.clip((.62-D)/.45,0,1); a=np.dstack((sx/S*.5+.5,sy/S*.5+.5,foam,(h-h.min())/np.ptp(h))); Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'),'RGBA').save(OUT+name+'.png'); print(name,'height',round(float(np.ptp(h)),3),'m, slope',round(float(np.sqrt((sx**2+sy**2).mean())),3),'foam %.1f%%'%(100*(foam>.3).mean())); return h,sx,sy
g=9.81; V=5.5; Lw=V*V/g; w=(math.cos(.35),math.sin(.35))
def sea(kx,ky,K): c=(kx*w[0]+ky*w[1])/K; return np.exp(-1/(K*Lw)**2)/K**4*(np.abs(c)**2.2*(c>0)+.12*np.abs(c)**2+.03)*np.exp(-(K*.012)**2)
save('T_WB_Waves',*field(2048,16.,3,sea),S=.9,rms=.155,lam=1.15)
def pool(kx,ky,K): lam=2*np.pi/K; return np.exp(-((np.log(lam/.34))/.62)**2)/K**2.2+.02*np.exp(-((np.log(lam/.09))/.5)**2)/K**2.2
N=2048; L=2.5; h,sx,sy=save('T_WB_Ripples',*field(N,L,11,pool),S=.35,rms=.060,lam=.0)
# light lines: many sun rays through the ripples, bent (1 : 1.33), counted where they meet the floor 1.25 m below
C=np.zeros((1024,1024)); d=1.25; rg=np.random.default_rng(5)
for i in range(14):
    x,y=np.meshgrid((np.arange(N)+rg.random())/N*L,(np.arange(N)+rg.random())/N*L); b=(1-1/1.33); ix=((x-sx*b*d*1.7)/L*1024).astype(int)%1024; iy=((y-sy*b*d*1.7)/L*1024).astype(int)%1024; np.add.at(C,(iy,ix),1.) if i<0 else None; C+=np.bincount((iy*1024+ix).ravel(),minlength=1024*1024).reshape(1024,1024)
C/=C.mean(); f=np.fft.rfft2(C); k=np.fft.fftfreq(1024)[:,None]**2+np.fft.rfftfreq(1024)[None,:]**2; C=np.fft.irfft2(f*np.exp(-2*(math.pi*.9)**2*k),s=C.shape); C=np.clip(C/5.,0,1)**.8; Image.fromarray((C*255).astype('uint8')).save(OUT+'T_WB_Caustics.png'); print('light lines, middle',round(float(C.mean()),3))
