"""Compose and synthesize short original PCM loops, stingers and effects."""
import wave
import numpy as np
sr=22050
rng=np.random.default_rng(17)
def save(name,w):
    with wave.open("assets/"+name+".wav","wb") as f:
        f.setparams((1,2,sr,0,"NONE","NONE"))
        f.writeframes((np.tanh(w)*25000).astype("<i2").tobytes())
def voice(hz,dur=.25,fall=0,noise=0,release=5):
    t=np.arange(round(dur*sr))/sr
    phase=2*np.pi*(hz*t+fall*(1-np.exp(-24*t))/24)
    return (np.sin(phase)+.22*np.sin(phase*2.01)+noise*rng.normal(size=len(t)))*np.minimum(1,t*280)*np.exp(-release*t/dur)*np.minimum(1,(dur-t)*70)
for i in range(6):save("shot"+str(i),voice([90,54,180,320,75,230][i],[.32,.51,.18,.32,.45,.34][i],[300,190,400,1200,670,800][i],.22)*.6)
for name,hz,d,f,n in [("hit",96,.22,110,.7),("boom",43,.85,140,1),("spark",430,.1,300,.6),("bank",730,.18,1400,.1),("tap",710,.09,-320,0),("arm",330,.24,-130,0),("beep",596,.25,0,0),("break",72,.45,200,.9),("ability",610,.65,-570,.1),("intro",83,1.6,430,.04)]:
    save(name,.47*voice(hz,d,f,n))
for name,notes in [("pickup",[740,988,1480]),("win",[293,440,587,739,880]),("loss",[330,293,220,147])]:
    save(name,np.concatenate([voice(n,.085 if name=="pickup" else .19,0,0,2)*.46 for n in notes]))
t=np.arange(sr)/sr
save("drive",.15*np.sin(2*np.pi*57*t+np.sin(2*np.pi*8*t))+.035*rng.normal(size=sr))
for mode in ("battle","menu"):
    beat=.5 if mode=="battle" else .625
    size=round(32*beat*sr)
    music=np.zeros(size)
    def add(i,w,level):
        start=round(i*beat*sr)
        np.add.at(music,(np.arange(len(w))+start)%size,w*level)
    for i in range(32):
        root=(73.416,58.27,87.31,65.41)[i//8]
        if i%8==0:
            for r in (2,3,4,4.75):add(i,voice(root*r,beat*9,0,0,1.6),.082)
        add(i,voice(root,beat*.85,24,0,2),.25)
        if mode=="battle" or i%2==0:add(i,voice(48,.32,145),.44)
        if i%4==2:add(i,voice(185,.17,50,.96),.12)
        add(i+.5,voice(6000,.045,0,2),.038)
        for j in (0,.5):
            ratio=(4,6,8,9,12,9,8,6)[int((i+j)*2)%8]
            add(i+j,voice(root*ratio,.43,0,0,4),.13 if mode=="battle" else .078)
            add(i+j+.75,voice(root*ratio,.6),.045)
    save(mode,music)

