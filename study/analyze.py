import sys,json,subprocess,os,re,numpy as np,librosa,pyloudnorm as pyln,soundfile as sf,cv2
from scenedetect import detect,AdaptiveDetector,ContentDetector
from PIL import Image,ImageDraw
vid=sys.argv[1]; src=os.environ.get('REFS','refs')+f'/{vid}.mp4'; out=os.environ.get('AN','analysis')+f'/{vid}'; os.makedirs(out+'/f',exist_ok=True)
cap=cv2.VideoCapture(src); fps=cap.get(5); 
# small grayscale + color stream for motion metrics
diffs=[];prev=None;i=0;frames_small=[];luma=[]
while True:
    ok,fr=cap.read()
    if not ok:break
    s=cv2.resize(fr,(108,192)); g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY).astype(np.float32)
    luma.append(float(g.mean()))
    diffs.append(0.0 if prev is None else float(np.abs(g-prev).mean())); prev=g
    frames_small.append(g); i+=1
n=i;dur=n/fps
sc=detect(src,AdaptiveDetector(adaptive_threshold=2.5,min_content_val=14,min_scene_len=15))
cuts=sorted(set([round(a.seconds,3) for a,b in sc][1:]))
# big single-frame jumps
d=np.array(diffs)
spikes=[round(k/fps,3) for k in range(1,n-1) if d[k]>18 and d[k]>3*np.median(d[max(0,k-20):k+20])+2]
flashes=[round(k/fps,2) for k in range(1,n-1) if luma[k]>np.median(luma[max(0,k-30):k+30])+45]
# audio
subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-ac','2','-ar','44100',out+'/a.wav'],check=True)
y2,sr=sf.read(out+'/a.wav'); meter=pyln.Meter(sr); lufs=meter.integrated_loudness(y2)
eb=subprocess.run(['ffmpeg','-nostats','-i',src,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
lra=re.findall(r'LRA:\s+([\d.]+)',eb); tp=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',eb)
y=y2.mean(1).astype(np.float32)
tempo,beats=librosa.beat.beat_track(y=y,sr=sr,units='time'); tempo=float(np.atleast_1d(tempo)[0])
onenv=librosa.onset.onset_strength(y=y,sr=sr,hop_length=512)
ons=librosa.onset.onset_detect(onset_envelope=onenv,sr=sr,hop_length=512,units='time',delta=0.25,wait=8)
strength=onenv[librosa.time_to_frames(ons,sr=sr,hop_length=512)]
strong=[round(float(t),2) for t,s in zip(ons,strength) if s>np.percentile(onenv,97)]
rms=librosa.feature.rms(y=y,frame_length=sr//2,hop_length=sr//2)[0]; db=20*np.log10(rms+1e-9)
silences=[];st=None
r2=librosa.feature.rms(y=y,frame_length=2048,hop_length=512)[0];db2=20*np.log10(r2+1e-9)
for k,v in enumerate(db2):
    t=k*512/sr
    if v<-45 and st is None:st=t
    elif v>=-45 and st is not None:
        if t-st>0.2:silences.append((round(st,2),round(t,2)))
        st=None
# bass energy (kick/808) per half second
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512));f=librosa.fft_frequencies(sr=sr,n_fft=2048)
def band(lo,hi):
    e=S[(f>=lo)&(f<hi)].sum(0);h=int(sr/2/512);return [float(e[k:k+h].mean()) for k in range(0,len(e),h)]
bass=band(20,150);mid=band(300,3000);high=band(6000,16000)
cent=float(np.median(librosa.feature.spectral_centroid(y=y,sr=sr)))
ct=[c for c in cuts]
def near(t,arr):return min([abs(t-a) for a in arr],default=9)
onbeat=sum(near(c,beats)<=0.08 for c in ct)/max(1,len(ct)); ononset=sum(near(c,ons)<=0.08 for c in ct)/max(1,len(ct))
# contact sheet at 2 fps + cuts
times=sorted(set([round(x,2) for x in np.arange(0,dur,0.5)]+[round(c+0.02,2) for c in cuts]))
tiles=[]
for t in times:
    cap.set(1,min(n-1,int(round(t*fps))));ok,fr=cap.read()
    if not ok:continue
    im=Image.fromarray(cv2.cvtColor(cv2.resize(fr,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB))
    d_=ImageDraw.Draw(im);iscut=any(abs(t-c-0.02)<0.011 for c in cuts)
    d_.rectangle([0,0,110,22],fill=(200,0,0) if iscut else (0,0,0));d_.text((4,5),f'{t:.2f}'+(' CUT' if iscut else ''),fill=(255,255,255))
    tiles.append(im)
for p in range(0,len(tiles),24):
    sh=Image.new('RGB',(270*8,480*3),(40,40,40))
    for k,im in enumerate(tiles[p:p+24]):sh.paste(im,((k%8)*271,(k//8)*481))
    sh.save(f'{out}/sheet{p//24}.jpg',quality=82)
json.dump(dict(fps=fps,duration=dur,cuts=cuts,spikes=spikes,flashes=flashes,lufs=lufs,lra=lra[-1] if lra else None,true_peak=max(map(float,tp)) if tp else None,
 tempo=tempo,beats=[round(float(b),2) for b in beats],onsets=[round(float(o),2) for o in ons],strong_onsets=strong,silences=silences,
 db_half=[round(float(v),1) for v in db],bass=bass,mid=mid,high=high,centroid=cent,cuts_on_beat=onbeat,cuts_on_onset=ononset,diffs=[round(x,2) for x in diffs],luma=[round(x,1) for x in luma]),open(out+'/m.json','w'))
L=np.diff([0]+cuts+[dur])
print(vid,f'dur {dur:.2f} cuts {len(cuts)} mean shot {L.mean():.2f} median {np.median(L):.2f} min {L.min():.2f} max {L.max():.2f} lufs {lufs:.1f} TP {max(map(float,tp)):.1f} LRA {lra[-1]} tempo {tempo:.1f} onbeat {onbeat:.2f} ononset {ononset:.2f} sheets {(len(tiles)+23)//24}')
print(' cuts',cuts);print(' spikes',len(spikes),spikes[:60]);print(' flashes',flashes[:60]);print(' silences',silences)
print(' motion mean diff',round(float(d.mean()),2),'frac frames moving',round(float((d>0.6).mean()),2))
